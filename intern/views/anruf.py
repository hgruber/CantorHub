"""Videoanrufe: Klingeln, Annehmen, Verlassen und der LiveKit-Zugang.

CantorHub trägt nur den Zustand (wer ruft, wer nimmt an, wann endet es); die
Medien laufen über einen externen LiveKit-Dienst. „Eingeloggt" heißt hier
„ein Portal-Tab pollt gerade" — eine eigene Präsenztabelle gibt es nicht.
"""

import time
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Count, Max, Q
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .. import anruf as anruf_logik
from ..app_settings import get_video_turn_zugang, get_video_zugang
from ..livekit import zugangstoken
from ..models import Anruf, AnrufTeilnehmer

__all__ = [
    "anruf_seite",
    "anruf_start",
    "anruf_status",
    "anruf_annehmen",
    "anruf_ablehnen",
    "anruf_verlassen",
    "anruf_beenden",
    "anruf_ping",
]

ANGENOMMEN = AnrufTeilnehmer.Status.ANGENOMMEN

# Höchstens stündlich sucht ein Poll nach abgelaufenen Anrufen. Der Zähler lebt
# im Prozess: drei gunicorn-Worker räumen so höchstens dreimal je Stunde auf,
# ohne dass jeder 5-s-Poll die Tabelle abfragt. Damit gilt die Sieben-Tage-Frist
# auch dann, wenn nie wieder ein Anruf gestartet wird.
_letzte_aufraeumung = 0.0
_AUFRAEUM_INTERVALL = 60 * 60


def _aufraeumen(jetzt):
    global _letzte_aufraeumung
    if time.time() - _letzte_aufraeumung < _AUFRAEUM_INTERVALL:
        return
    _letzte_aufraeumung = time.time()
    Anruf.objects.filter(
        beendet_am__lt=jetzt - timedelta(days=anruf_logik.AUFBEWAHRUNG_TAGE)
    ).delete()


def _zugang_oder_404():
    zugang = get_video_zugang()
    if zugang is None:
        raise Http404
    return zugang


def _aktiven_anruf(jetzt):
    """Der laufende Anruf samt Kennzahlen, oder ``None``.

    Räumt dabei einen verwaisten Anruf auf: ohne angenommene Teilnehmer nach der
    Klingelzeit, ohne frischen Ping nach der Stillezeit oder nach der
    Höchstlaufzeit wird er beendet. Das ersetzt einen eigenen Hintergrundjob.
    """
    _aufraeumen(jetzt)
    anruf = (
        Anruf.objects.filter(aktiv=1)
        .select_related("gestartet_von")
        .annotate(
            angenommen=Count(
                "teilnehmer",
                filter=Q(teilnehmer__status=ANGENOMMEN),
            ),
            juengstes_gesehen=Max(
                "teilnehmer__zuletzt_gesehen",
                filter=Q(teilnehmer__status=ANGENOMMEN),
            ),
        )
        .first()
    )
    if anruf is None:
        return None
    if anruf_logik.anruf_abgelaufen(
        gestartet_am=anruf.gestartet_am,
        jetzt=jetzt,
        angenommen=anruf.angenommen,
        juengstes_gesehen=anruf.juengstes_gesehen,
    ):
        _beende(anruf, jetzt)
        return None
    return anruf


def _beende(anruf, jetzt):
    """Idempotent beenden: ``aktiv`` freigeben, damit der nächste Anruf darf."""
    Anruf.objects.filter(pk=anruf.pk, aktiv=1).update(beendet_am=jetzt, aktiv=None)


def _eigener_status(anruf, user):
    if anruf is None:
        return None
    return (
        AnrufTeilnehmer.objects.filter(anruf=anruf, user=user)
        .values_list("status", flat=True)
        .first()
    )


def _starter_name(anruf):
    return str(anruf.gestartet_von) if anruf.gestartet_von_id else "Unbekannt"


def _status_daten(anruf, ich):
    if anruf is None:
        return {"aktiv": False}
    return {
        "aktiv": True,
        "anruf": {
            "id": anruf.pk,
            "starter": _starter_name(anruf),
            "teilnehmer": getattr(anruf, "angenommen", 0),
        },
        "ich": ich,
    }


def _id_aus_post(request):
    try:
        return int(request.POST.get("anruf", ""))
    except (TypeError, ValueError):
        return None


def _aktiven_mit_id(request, jetzt):
    """``(anruf, None)`` oder ``(None, fehlerantwort)``.

    Jede Aktion nennt die Anruf-ID aus ihrem eigenen Seitenaufbau. Stimmt sie
    nicht mit dem laufenden Anruf überein, ist der Anruf vorbei — eine fremde
    oder geratene ID kann nie einen anderen Anruf adressieren.
    """
    anruf_id = _id_aus_post(request)
    if anruf_id is None:
        return None, JsonResponse({"ok": False, "grund": "ungueltig"}, status=400)
    anruf = _aktiven_anruf(jetzt)
    if anruf is None or anruf.pk != anruf_id:
        return None, JsonResponse({"ok": False, "grund": "beendet"}, status=410)
    return anruf, None


def _annehmen(anruf, user, jetzt):
    AnrufTeilnehmer.objects.update_or_create(
        anruf=anruf,
        user=user,
        defaults={"status": ANGENOMMEN, "zuletzt_gesehen": jetzt},
    )


def _starte_oder_beitreten(user, jetzt):
    """Den laufenden Anruf nehmen oder den einzigen neuen anlegen."""
    with transaction.atomic():
        try:
            anruf, _ = Anruf.objects.select_for_update().get_or_create(
                aktiv=1,
                defaults={"gestartet_von": user, "gestartet_am": jetzt},
            )
        except IntegrityError:
            # Zwei gleichzeitige Starts: der andere Datensatz hat gewonnen.
            anruf = Anruf.objects.get(aktiv=1)
        _annehmen(anruf, user, jetzt)
    return anruf


def _verlasse(anruf, user, jetzt):
    AnrufTeilnehmer.objects.filter(anruf=anruf, user=user).update(
        status=AnrufTeilnehmer.Status.VERLASSEN, zuletzt_gesehen=jetzt
    )
    if not AnrufTeilnehmer.objects.filter(anruf=anruf, status=ANGENOMMEN).exists():
        _beende(anruf, jetzt)


@login_required
@never_cache
def anruf_seite(request):
    zugang = _zugang_oder_404()
    jetzt = timezone.now()
    anruf = _aktiven_anruf(jetzt)
    ich = _eigener_status(anruf, request.user)

    kontext = {
        "anruf": anruf,
        "ich": ich,
        "anruf_client_daten": None,
        "ist_starter": bool(anruf and anruf.gestartet_von_id == request.user.pk),
    }
    if anruf is not None and ich == ANGENOMMEN:
        url, api_key, api_secret = zugang
        jetzt_unix = int(time.time())
        token = zugangstoken(
            api_key=api_key,
            api_secret=api_secret,
            raum=anruf_logik.raumname(anruf.raum),
            identitaet=f"u{request.user.pk}",
            name=str(request.user),
            jetzt=jetzt_unix,
        )
        kontext["anruf_client_daten"] = {
            "url": url,
            "token": token,
            "anruf": anruf.pk,
            "ist_starter": kontext["ist_starter"],
            "ice_servers": get_video_turn_zugang(request.user.pk, jetzt_unix),
            "ping_url": reverse("anruf_ping"),
            "verlassen_url": reverse("anruf_verlassen"),
            "beenden_url": reverse("anruf_beenden"),
            "status_url": reverse("anruf_status"),
            "seite_url": reverse("anruf_seite"),
        }
    return render(request, "anruf.html", kontext)


@login_required
@require_POST
@never_cache
def anruf_start(request):
    _zugang_oder_404()
    jetzt = timezone.now()
    # Einen verwaisten Anruf zuerst aufräumen, sonst träte der Start einem
    # Anruf bei, den niemand mehr pfeift und dessen Raum längst leer ist.
    _aktiven_anruf(jetzt)
    _starte_oder_beitreten(request.user, jetzt)
    return redirect("anruf_seite")


@login_required
@require_GET
@never_cache
def anruf_status(request):
    _zugang_oder_404()
    anruf = _aktiven_anruf(timezone.now())
    return JsonResponse(_status_daten(anruf, _eigener_status(anruf, request.user)))


@login_required
@require_POST
@never_cache
def anruf_annehmen(request):
    _zugang_oder_404()
    jetzt = timezone.now()
    anruf, fehler = _aktiven_mit_id(request, jetzt)
    if fehler is not None:
        # Das reine Formular (ohne JavaScript) soll keine JSON-Fehlermeldung
        # anzeigen; es landet wieder auf der Anrufseite.
        if request.headers.get("X-Requested-With") != "fetch":
            return redirect("anruf_seite")
        return fehler
    _annehmen(anruf, request.user, jetzt)
    if request.headers.get("X-Requested-With") == "fetch":
        return JsonResponse({"ok": True, "weiter": reverse("anruf_seite")})
    return redirect("anruf_seite")


@login_required
@require_POST
@never_cache
def anruf_ablehnen(request):
    _zugang_oder_404()
    jetzt = timezone.now()
    anruf, fehler = _aktiven_mit_id(request, jetzt)
    if fehler is not None:
        return fehler
    AnrufTeilnehmer.objects.update_or_create(
        anruf=anruf,
        user=request.user,
        defaults={
            "status": AnrufTeilnehmer.Status.ABGELEHNT,
            "zuletzt_gesehen": jetzt,
        },
    )
    return JsonResponse({"ok": True})


@login_required
@require_POST
@never_cache
def anruf_verlassen(request):
    _zugang_oder_404()
    jetzt = timezone.now()
    anruf, fehler = _aktiven_mit_id(request, jetzt)
    if fehler is not None:
        return fehler
    _verlasse(anruf, request.user, jetzt)
    return JsonResponse({"ok": True})


@login_required
@require_POST
@never_cache
def anruf_beenden(request):
    _zugang_oder_404()
    jetzt = timezone.now()
    anruf, fehler = _aktiven_mit_id(request, jetzt)
    if fehler is not None:
        return fehler
    if not anruf_logik.darf_beenden(
        user_id=request.user.pk,
        starter_id=anruf.gestartet_von_id,
        ist_superuser=request.user.is_superuser,
    ):
        return JsonResponse({"ok": False, "grund": "verboten"}, status=403)
    _beende(anruf, jetzt)
    return JsonResponse({"ok": True})


@login_required
@require_POST
@never_cache
def anruf_ping(request):
    _zugang_oder_404()
    jetzt = timezone.now()
    anruf, fehler = _aktiven_mit_id(request, jetzt)
    if fehler is not None:
        return fehler
    status = _eigener_status(anruf, request.user)
    if status != ANGENOMMEN:
        return JsonResponse({"ok": False, "grund": "nicht_teilnehmer"}, status=409)
    AnrufTeilnehmer.objects.filter(anruf=anruf, user=request.user).update(
        zuletzt_gesehen=jetzt
    )
    return JsonResponse({"ok": True})
