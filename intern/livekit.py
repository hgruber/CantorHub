"""Zugangstoken für den externen LiveKit-Dienst.

CantorHub betreibt keinen Medien-Server. Es signiert nur ein kurzlebiges
HS256-JWT, mit dem ein Mitglied genau einem laufenden Raum beitreten darf
(``roomJoin``, kein ``roomAdmin``, kein Recording). Deshalb kommt dieses Modul
ohne Django und ohne zusätzliche Abhängigkeit aus; ``jetzt`` wird übergeben,
damit die Token-Erzeugung mit ``SimpleTestCase`` prüfbar bleibt.
"""

import base64
import hashlib
import hmac
import json
from urllib.parse import urlsplit

# So lange ist ein Token gültig. LiveKit prüft es beim Verbindungsaufbau; eine
# bereits bestehende Verbindung bleibt davon unberührt.
TOKEN_GUELTIG_SEKUNDEN = 2 * 60 * 60


def _b64url(roh: bytes) -> str:
    return base64.urlsafe_b64encode(roh).rstrip(b"=").decode("ascii")


def websocket_url(url: str):
    """Die WebSocket-Adresse des Dienstes, oder ``None`` bei fremdem Schema.

    LiveKit erwartet ``ws://`` bzw. ``wss://``. Betreiber tragen oft die
    HTTPS-Adresse ein; sie wird hier umgesetzt, damit die Konfiguration nicht
    zwischen Portal und Browser verschieden aussehen muss.
    """
    roh = (url or "").strip().rstrip("/")
    if not roh:
        return None
    teile = urlsplit(roh)
    if not teile.netloc:
        return None
    schema = teile.scheme.lower()
    if schema in ("ws", "wss"):
        return roh
    if schema == "https":
        return "wss://" + roh[len("https://"):]
    if schema == "http":
        return "ws://" + roh[len("http://"):]
    return None


def zugangstoken(
    *,
    api_key: str,
    api_secret: str,
    raum: str,
    identitaet: str,
    name: str,
    jetzt: int,
    ttl: int = TOKEN_GUELTIG_SEKUNDEN,
) -> str:
    """Ein signiertes LiveKit-Zugangstoken für genau einen Raum."""
    if not (api_key and api_secret and raum and identitaet):
        raise ValueError("LiveKit-Zugang ist unvollständig")
    if ttl <= 0:
        raise ValueError("Token-Gültigkeit muss positiv sein")

    jetzt = int(jetzt)
    kopf = {"alg": "HS256", "typ": "JWT"}
    nutzlast = {
        "iss": api_key,
        "sub": identitaet,
        "name": name,
        "iat": jetzt,
        "nbf": jetzt - 10,
        "exp": jetzt + int(ttl),
        "video": {
            "roomJoin": True,
            "room": raum,
            "canPublish": True,
            "canSubscribe": True,
            # Kamera, Mikrofon und Bildschirmfreigabe (inkl. mitgegebenem Ton)
            # sind die einzigen erlaubten Quellen.
            "canPublishSources": [
                "camera",
                "microphone",
                "screen_share",
                "screen_share_audio",
            ],
        },
    }
    kodiert = ".".join(
        _b64url(json.dumps(teil, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
        for teil in (kopf, nutzlast)
    )
    signatur = hmac.new(
        api_secret.encode("utf-8"), kodiert.encode("ascii"), hashlib.sha256
    ).digest()
    return f"{kodiert}.{_b64url(signatur)}"
