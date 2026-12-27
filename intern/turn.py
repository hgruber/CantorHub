"""Kurzlebige TURN-Zugangsdaten für einen coturn (TURN REST API).

Der coturn läuft als eigener kleiner Dienst, nicht im Portalcontainer. CantorHub
kennt nur das Shared Secret (`VIDEO_TURN_SECRET`) und leitet daraus pro Mitglied
und Konferenz ein Paar aus Benutzername und Kennwort ab. Das Secret selbst verlässt
den Server nie.

coturn-Format: Benutzername ist ein Unix-Zeitstempel (Ablauf), optional gefolgt
von ``:`` und einer Kennung; das Kennwort ist ``base64(HMAC-SHA1(secret,
username))``. Das ist bewusst SHA-1 — coturn verlangt dieses Verfahren.
"""

import base64
import hashlib
import hmac
from urllib.parse import urlsplit

# Gültigkeit der Zugangsdaten. Sie werden beim Öffnen der Raumseite erzeugt;
# eine spätere ICE-Neuverhandlung nach einem langen Gespräch braucht noch
# gültige Werte. Zwei Stunden entsprechen der Laufzeit des LiveKit-Tokens.
DEFAULT_TTL_SEKUNDEN = 2 * 60 * 60


def turn_urls(roh) -> list[str]:
    """Kommagetrennte TURN-URLs, nur ``turn:`` und ``turns:``.

    Ein Wert wie ``turn:host:3480?transport=udp,turns:host:5350`` wird zu einer
    Liste. Fremde Schemata und leere Einträge fallen still weg; sind danach
    keine gültigen URLs übrig, gibt es keinen TURN.
    """
    ergebnis = []
    for teil in (roh or "").split(","):
        url = teil.strip()
        if not url:
            continue
        teile = urlsplit(url)
        if teile.scheme.lower() not in ("turn", "turns"):
            continue
        # TURN-URIs schreiben den Host ohne "//" (turn:host:port). urlsplit
        # legt diesen Teil dann in path statt netloc ab.
        host = teile.netloc or teile.path.split("/", 1)[0]
        if not host:
            continue
        ergebnis.append(url)
    return ergebnis


def turn_zugang(*, secret, user_id, jetzt, ttl=DEFAULT_TTL_SEKUNDEN) -> dict:
    """Benutzername und Kennwort für den coturn, gültig bis ``jetzt + ttl``."""
    secret = (secret or "").strip()
    if not secret:
        raise ValueError("TURN-Secret fehlt")
    if ttl <= 0:
        raise ValueError("TURN-Gültigkeit muss positiv sein")
    benutzername = f"{int(jetzt) + int(ttl)}:u{user_id}"
    kennwort = base64.b64encode(
        hmac.new(
            secret.encode("utf-8"),
            benutzername.encode("utf-8"),
            hashlib.sha1,
        ).digest()
    ).decode("ascii")
    return {"username": benutzername, "credential": kennwort}


def ice_servers(urls, zugang) -> list[dict]:
    """Die ``RTCIceServer``-Liste für ``rtcConfig`` im Browser."""
    return [{"urls": list(urls), **zugang}]
