from datetime import date

from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.shortcuts import redirect
from django.views.decorators.http import require_POST

from intern.replacements import parse_bestellung_directive, render_bestellung

from ..models import Artikel, Bestellung

__all__ = ["bestellung_abgeben"]


@login_required
@require_POST
def bestellung_abgeben(request):
    seite = request.POST.get("seite", "")
    titel = request.POST.get("titel", "")

    artikel = Artikel.objects.filter(name=seite).order_by("-version").first()
    if not artikel:
        raise Http404("Artikel nicht gefunden")

    parsed = parse_bestellung_directive(artikel.text, titel)
    if not parsed:
        raise Http404("Bestellung nicht gefunden")
    preis, deadline = parsed

    key = f"{seite}:{titel}"
    # Das Ende gilt auch gegen einen handgebauten POST: nach Ablauf wird
    # nichts mehr geschrieben.
    locked = bool(deadline and date.today() > deadline)

    if not locked:
        try:
            anzahl = int(request.POST.get("anzahl", "").strip())
        except ValueError:
            anzahl = None
        if anzahl is not None:
            anzahl = max(0, min(anzahl, 999))
            if anzahl == 0:
                Bestellung.objects.filter(person=request.user, bestellung=key).delete()
            else:
                Bestellung.objects.update_or_create(
                    person=request.user,
                    bestellung=key,
                    defaults={"anzahl": anzahl},
                )

    if not request.headers.get("HX-Request"):
        return redirect("article_view", name=seite)

    html = render_bestellung(request, seite, titel, preis, deadline)
    return HttpResponse(html)
