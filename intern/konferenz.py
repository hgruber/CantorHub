"""Regeln der Foren-Konferenz — ohne Datenbank und ohne Uhr.

Die Views übergeben ``jetzt`` und die aus der Datenbank gelesenen Werte; hier
stehen nur die Entscheidungen, damit sie mit ``SimpleTestCase`` prüfbar bleiben.
Eine Konferenz gehört zu genau einem Forum und ist immer beitretbar; es gibt
keinen Start-/Beenden-Zustand, nur frische Teilnehmerzeilen.
"""

# Die Raumseite meldet sich über den Heartbeat so oft.
PING_SEKUNDEN = 10

# Ohne frischen Heartbeat gilt eine Teilnahme als beendet; die Zeile wird beim
# nächsten Zugriff gelöscht.
STILLE_SEKUNDEN = 120

RAUM_PRAEFIX = "forum-"


def raumname(raum) -> str:
    """Der LiveKit-Raumname zu einer Forum-UUID."""
    return f"{RAUM_PRAEFIX}{raum}"


def ist_aktiv(zuletzt_gesehen, jetzt) -> bool:
    """Ist eine Teilnahmezeile noch frisch genug für den Raum?"""
    if zuletzt_gesehen is None:
        return False
    return (jetzt - zuletzt_gesehen).total_seconds() < STILLE_SEKUNDEN
