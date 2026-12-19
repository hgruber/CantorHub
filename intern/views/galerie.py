import logging

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render
from easy_thumbnails.files import get_thumbnailer
from filer.models import File, Folder

from intern.folder_access import folder_access, is_folder_visible
from intern.views.folders import _build_folder_flat, _folder_breadcrumb, _sieht_backstage
from intern.views._pagination import ist_nachladen, nachlade_antwort, parse_offset

logger = logging.getLogger(__name__)

__all__ = ["galerie_view", "galerie_ordner"]

_GALLERY_PAGE_SIZE = 48
_GALERIE_AUSWAHL_GRENZE = 10


def _bildordner_waehlen(ordner, zaehler, grenze):
    """Die jüngsten Ordner, die mindestens eine Datei haben und nur Bilder.

    ``ordner`` sind ``(id, name, created_at)``-Tupel, ``zaehler`` die
    aggregierten ``{folder_id, gesamt, bilder}``-Zeilen. Ohne Datenbank, damit
    die Regel in ``SimpleTestCase`` prüfbar bleibt."""
    nur_bilder = {
        z["folder_id"]
        for z in zaehler
        if z["gesamt"] and z["gesamt"] == z["bilder"]
    }
    treffer = [o for o in ordner if o[0] in nur_bilder]
    treffer.sort(key=lambda o: (o[2], o[0]), reverse=True)
    return treffer[:grenze]


@login_required
def galerie_view(request, ordner_id):
    folder = get_object_or_404(Folder, pk=ordner_id)
    if not is_folder_visible(request.user, folder):
        raise Http404

    can_read, _, _ = folder_access(request.user, folder)
    if not can_read:
        raise Http404

    files = File.objects.filter(
        folder=folder,
    ).select_related("owner").order_by("original_filename")

    all_items = []
    lb_idx = 0
    for f in files:
        mime = f.mime_type or ""
        is_image = mime.startswith("image/")
        is_thumbnailable = is_image or mime.endswith("pdf")

        thumb_url = None
        if is_thumbnailable:
            thumb_opts = (
                {"size": (400, 400), "crop": True, "quality": 85}
                if is_image
                else {"size": (400, 566), "crop": False, "quality": 85}
            )
            try:
                thumb = get_thumbnailer(f.file).get_thumbnail(thumb_opts)
                thumb_url = thumb.url
            except Exception:
                logger.debug("Thumbnail für Datei %s fehlgeschlagen", f.pk)
                if is_image:
                    continue

        owner_name = ""
        if f.owner:
            owner_name = f.owner.get_full_name() or f.owner.username

        all_items.append({
            "is_image": is_image,
            "lb_index": lb_idx if is_image else None,
            "thumb": thumb_url,
            "url": f.url,
            "name": f.name or f.original_filename,
            "description": f.description or "",
            "owner": owner_name,
            "pk": f.pk,
        })
        if is_image:
            lb_idx += 1

    offset = parse_offset(request)

    window = all_items[offset: offset + _GALLERY_PAGE_SIZE + 1]
    has_more = len(window) > _GALLERY_PAGE_SIZE
    page_items = window[:_GALLERY_PAGE_SIZE] if has_more else window

    if ist_nachladen(request):
        return nachlade_antwort("galerie_cells.html", {"items": page_items},
                                has_more, offset + _GALLERY_PAGE_SIZE)

    return render(request, "galerie.html", {
        "folder": folder,
        "items": page_items,
        "has_more": has_more,
        "next_offset": offset + _GALLERY_PAGE_SIZE,
        "breadcrumb": _folder_breadcrumb(folder, user=request.user),
        "seitentitel": folder.name,
        "edit": None,
    })


@login_required
def galerie_ordner(request):
    """Die jüngsten sichtbaren Ordner, die ausschließlich Bilder enthalten —
    die Auswahlliste der Syntax-Hilfe im Artikel-Editor."""
    eintraege = _build_folder_flat(
        user=request.user,
        ohne_backstage=not _sieht_backstage(request.user),
    )
    pfade = {e["id"]: e["path"] for e in eintraege}
    if not pfade:
        return JsonResponse([], safe=False)

    ordner = list(
        Folder.objects.filter(pk__in=pfade.keys()).values_list("pk", "name", "created_at")
    )
    zaehler = (
        File.objects.filter(folder_id__in=pfade.keys())
        .values("folder_id")
        .annotate(
            gesamt=Count("id"),
            bilder=Count("id", filter=Q(mime_type__startswith="image/")),
        )
    )
    auswahl = _bildordner_waehlen(ordner, zaehler, _GALERIE_AUSWAHL_GRENZE)
    return JsonResponse(
        [
            {"id": pk, "name": name, "pfad": pfade.get(pk, name)}
            for pk, name, _created in auswahl
        ],
        safe=False,
    )
