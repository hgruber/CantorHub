"""Konferenzen in Foren: Beitritt über den Foren-Button, Raum und Heartbeat.

Der Zugang folgt den Leserechten des Forums (``_forum_access``). Es gibt
keinen globalen Anruf und kein Klingeln: Wer im Forum den Button „Konferenz“
drückt, tritt bei und landet im Raum; ein direkter Aufruf der Raumadresse ohne
vorherigen Beitritt leitet zurück ins Forum.
"""

import time
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .. import konferenz as konferenz_logik
from ..app_settings import get_video_turn_zugang, get_video_zugang
from ..livekit import zugangstoken
from ..models import Forum, ForumKonferenzTeilnehmer

__all__ = [
    "forum_konferenz_beitreten",
    "forum_konferenz_raum",
    "forum_konferenz_ping",
    "forum_konferenz_verlassen",
]


def _zugang_oder_404():
    zugang = get_video_zugang()
    if zugang is None:
        raise Http404
    return zugang


def _forum_oder_404(forum_id):
    return get_object_or_404(Forum, pk=forum_id)


def _darf_lesen(user, forum_id):
    # Lazy import: forums importiert dieses Modul für die Button-Zahlen.
    from .forums import _forum_access

    return _forum_access(user, forum_id)


def konferenz_teilnehmer(forum, jetzt):
    """Die frischen Teilnehmer des Forums; ältere Stille-Zeilen werden gelöscht."""
    grenze = jetzt - timedelta(seconds=konferenz_logik.STILLE_SEKUNDEN)
    ForumKonferenzTeilnehmer.objects.filter(
        forum=forum, zuletzt_gesehen__lt=grenze
    ).delete()
    return list(
        ForumKonferenzTeilnehmer.objects.filter(
            forum=forum, zuletzt_gesehen__gte=grenze
        ).select_related("user")
    )


def konferenz_namen(forum, jetzt):
    """Die Namen der aktiven Teilnehmer, alphabetisch sortiert."""
    return sorted(str(zeile.user) for zeile in konferenz_teilnehmer(forum, jetzt))


def _teilnahme_lesen(forum_obj, user):
    return ForumKonferenzTeilnehmer.objects.filter(
        forum=forum_obj, user=user
    ).first()


def _teilnahme_eintragen(forum_obj, user, jetzt):
    zeile = _teilnahme_lesen(forum_obj, user)
    if zeile is None:
        ForumKonferenzTeilnehmer.objects.create(
            forum=forum_obj, user=user, zuletzt_gesehen=jetzt
        )
    else:
        ForumKonferenzTeilnehmer.objects.filter(pk=zeile.pk).update(
            zuletzt_gesehen=jetzt
        )


def _zuletzt_gesehen_setzen(forum_obj, user, jetzt):
    ForumKonferenzTeilnehmer.objects.filter(
        forum=forum_obj, user=user
    ).update(zuletzt_gesehen=jetzt)


def _teilnahme_entfernen(forum_obj, user):
    ForumKonferenzTeilnehmer.objects.filter(forum=forum_obj, user=user).delete()


@login_required
@require_POST
@never_cache
def forum_konferenz_beitreten(request, forum):
    _zugang_oder_404()
    forum_obj = _forum_oder_404(forum)
    if not _darf_lesen(request.user, forum_obj.pk):
        raise PermissionDenied
    _teilnahme_eintragen(forum_obj, request.user, timezone.now())
    return redirect("forum_konferenz_raum", forum=forum_obj.pk)


@login_required
@require_GET
@never_cache
def forum_konferenz_raum(request, forum):
    zugang = _zugang_oder_404()
    forum_obj = _forum_oder_404(forum)
    if not _darf_lesen(request.user, forum_obj.pk):
        raise PermissionDenied
    jetzt = timezone.now()
    zeile = _teilnahme_lesen(forum_obj, request.user)
    if zeile is None or not konferenz_logik.ist_aktiv(zeile.zuletzt_gesehen, jetzt):
        if zeile is not None:
            _teilnahme_entfernen(forum_obj, request.user)
        return redirect("forum_view", forum=forum_obj.pk)

    url, api_key, api_secret = zugang
    jetzt_unix = int(time.time())
    token = zugangstoken(
        api_key=api_key,
        api_secret=api_secret,
        raum=konferenz_logik.raumname(forum_obj.konferenz_raum),
        identitaet=f"u{request.user.pk}",
        name=str(request.user),
        jetzt=jetzt_unix,
    )
    forum_url = reverse("forum_view", args=[forum_obj.pk])
    kontext = {
        "seitentitel": f"Konferenz: {forum_obj.thema}",
        "forum": forum_obj,
        "up_url": forum_url,
        "konferenz_client_daten": {
            "url": url,
            "token": token,
            "ice_servers": get_video_turn_zugang(request.user.pk, jetzt_unix),
            "ping_url": reverse("forum_konferenz_ping", args=[forum_obj.pk]),
            "verlassen_url": reverse("forum_konferenz_verlassen", args=[forum_obj.pk]),
            "forum_url": forum_url,
        },
    }
    return render(request, "konferenz.html", kontext)


@login_required
@require_POST
@never_cache
def forum_konferenz_ping(request, forum):
    _zugang_oder_404()
    forum_obj = _forum_oder_404(forum)
    if not _darf_lesen(request.user, forum_obj.pk):
        raise PermissionDenied
    jetzt = timezone.now()
    zeile = _teilnahme_lesen(forum_obj, request.user)
    if zeile is None:
        return JsonResponse({"ok": False, "grund": "nicht_teilnehmer"}, status=409)
    if not konferenz_logik.ist_aktiv(zeile.zuletzt_gesehen, jetzt):
        _teilnahme_entfernen(forum_obj, request.user)
        return JsonResponse({"ok": False, "grund": "nicht_teilnehmer"}, status=409)
    _zuletzt_gesehen_setzen(forum_obj, request.user, jetzt)
    return JsonResponse({"ok": True})


@login_required
@require_POST
@never_cache
def forum_konferenz_verlassen(request, forum):
    _zugang_oder_404()
    forum_obj = _forum_oder_404(forum)
    _teilnahme_entfernen(forum_obj, request.user)
    return JsonResponse({"ok": True})
