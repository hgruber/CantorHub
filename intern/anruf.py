"""Zustandsregeln eines Videoanrufs — ohne Datenbank und ohne Uhr.

Die View-Schicht übergibt ``jetzt`` und die aus der Datenbank gelesenen Werte;
hier stehen nur die Entscheidungen, damit sie mit ``SimpleTestCase`` prüfbar
bleiben. Ein aktiver Anruf ist eine Zeile ``Anruf`` mit ``aktiv=1``.
"""

# Die Call-Seite meldet sich so oft.
PING_SEKUNDEN = 10

# Ohne angenommene Teilnehmer endet ein Anruf nach dieser Zeit.
KLINGELN_SEKUNDEN = 60

# Erst wenn *kein* angenommener Teilnehmer mehr pingt, gilt der Anruf als
# verwaist. Ein einzelner stiller Client (kurzer Netzausfall, Tab im
# Hintergrund) darf die Konferenz nicht beenden.
STILLE_SEKUNDEN = 120

# Der Klingelton im Popup läuft höchstens so lange.
KLINGELN_TON_SEKUNDEN = 30

# Obergrenze gegen vergessene Anrufe, unabhängig von Pings.
MAX_ANRUF_SEKUNDEN = 6 * 60 * 60

# Beendete Anrufe werden beim nächsten Start gelöscht, wenn sie älter sind.
AUFBEWAHRUNG_TAGE = 7


def raumname(raum) -> str:
    """Der LiveKit-Raumname zu einer Anruf-UUID."""
    return f"anruf-{raum}"


def klingelt(status) -> bool:
    """Nur ohne eigene Teilnehmerzeile klingelt es."""
    return status is None


def darf_beenden(*, user_id, starter_id, ist_superuser: bool) -> bool:
    """Beenden darf, wer den Anruf gestartet hat — oder ein Superuser."""
    if ist_superuser:
        return True
    return starter_id is not None and user_id == starter_id


def anruf_abgelaufen(
    *,
    gestartet_am,
    jetzt,
    angenommen: int,
    juengstes_gesehen,
    klingel_sekunden: int = KLINGELN_SEKUNDEN,
    stille_sekunden: int = STILLE_SEKUNDEN,
    max_sekunden: int = MAX_ANRUF_SEKUNDEN,
) -> bool:
    """Ist der Anruf verwaist und soll beendet werden?

    ``juengstes_gesehen`` ist das Maximum über die angenommenen Teilnehmer,
    nicht ein beliebiger Wert — sonst beendete ein einzelner stiller Client die
    ganze Konferenz.
    """
    laufzeit = (jetzt - gestartet_am).total_seconds()
    if laufzeit >= max_sekunden:
        return True
    if angenommen <= 0:
        return laufzeit >= klingel_sekunden
    if juengstes_gesehen is None:
        return True
    return (jetzt - juengstes_gesehen).total_seconds() >= stille_sekunden
