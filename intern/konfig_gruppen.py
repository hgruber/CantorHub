"""Thematische Gruppierung der Konfigurationsschlüssel.

Die einzige Stelle, die weiß, welcher Schlüssel in welche Gruppe gehört. Bewusst
**ohne DB- und Model-Import**, damit sie mit ``SimpleTestCase`` testbar ist
(Projektregel: ein ``TestCase`` würde die Datenmigration ``0003_import`` gegen
die Legacy-MySQL fahren).

Die Zuordnung wird aus dem Schlüsselnamen abgeleitet — exakter Treffer schlägt
Präfix, das längste Präfix schlägt kürzere (einzige Kollision:
``MAIL_MAILINGLISTE_`` vs. ``MAIL_``). Ein Schlüssel ohne jeden Treffer landet
in der Restgruppe ``"sonstiges"``.
"""

from typing import NamedTuple

# Eingabewidget je Schlüssel — abgeleitet aus der Lese-Verwendung im Code, nicht aus
# dem Schlüsselnamen: ``get_config_bool`` → "bool", ``get_config_int`` → "int",
# einzeilige Werte (URL/Host/JID/E-Mail/Passwort/Secret/Name/Komma-Liste/Uhrzeit) →
# "string", mehrzeilige Texte (Mail-Body, Homepage-Prosa, Adresse, Einwilligung) →
# "text", Werte aus einer festen Optionliste (IANA-Zeitzone) → "select" (die
# Optionen stehen in ``SELECT_OPTIONEN``), Hex-Farbwerte → "color" (Textfeld +
# nativer Color-Picker, siehe ``_color_picker.html``; das gespeicherte Format
# bleibt ein String, leer erlaubt). Die gespeicherten Werte bleiben Zeichenketten;
# nur das Widget beim Editieren passt zur Funktion.
FELDTYPEN: dict[str, str] = {
    # bool (gelesen via get_config_bool)
    "EMAIL_USE_TLS": "bool",
    "EMAIL_USE_SSL": "bool",
    "CARDDAV_AKTIV": "bool",
    "CARDDAV_FOTO": "bool",
    "CALDAV_AKTIV": "bool",
    "CALDAV_GEBURTSTAGE": "bool",
    "MAIL_BEI_AKTIVIERUNG": "bool",
    "MAIL_SIGNATUR_MITGLIEDER_ANZEIGEN": "bool",
    "FORUM_WICHTIG_MAIL_AKTIV": "bool",
    "TERMIN_BANNER_AKTIV": "bool",
    "VIDEO_AKTIV": "bool",
    # int (gelesen via get_config_int — SATZUNG_FILE_ID / BEITRAGSORDNUNG_FILE_ID /
    # MAP_CENTER_ID sind PKs für FilerFile.objects.get / Ort.objects.get)
    "EJABBERD_BOT_PORT": "int",
    "EMAIL_PORT": "int",
    "UPLOAD_MAX_MB": "int",
    "MAP_CENTER_ID": "int",
    "MAP_DEFAULT_ZOOM": "int",
    "PWRESET_MAX_PER_HOUR": "int",
    "CARDDAV_AUTH_TTL": "int",
    "CARDDAV_MAX_FEHLVERSUCHE_PRO_STUNDE": "int",
    "CALDAV_TAGE_RUECKWIRKEND": "int",
    "CALDAV_AUTH_TTL": "int",
    "CALDAV_MAX_FEHLVERSUCHE_PRO_STUNDE": "int",
    "NOTIFY_POLL_MS": "int",
    "NOTIFY_DISMISS_MS": "int",
    "SATZUNG_FILE_ID": "int",
    "BEITRAGSORDNUNG_FILE_ID": "int",
    "MAILINGLISTE_INTERVALL_MIN": "int",
    "MAILINGLISTE_OPTIN_TAGE": "int",
    "MITGLIED_EINLADUNG_TAGE": "int",
    "MITGLIED_BESTAETIGUNG_TAGE": "int",
    "AENDERUNGSPROTOKOLL_AUFBEWAHRUNG_TAGE": "int",
    "DATEIVERSION_AUFBEWAHRUNG_TAGE": "int",
    "DATEIVERSION_AUFBEWAHRUNG_ANZAHL": "int",
    "ERINNERUNG_VERSAND_AUFBEWAHRUNG_TAGE": "int",
    "SICHERUNG_STUNDEN": "int",
    "ICAL_TAGE_RUECKWIRKEND": "int",
    "CALDAV_STANDARDDAUER_STUNDEN": "int",
    "EJABBERD_API_TIMEOUT": "int",
    "EJABBERD_BOT_RESCAN_SECONDS": "int",
    "EJABBERD_BOT_RELAY_SECONDS": "int",
    # string (einzeilig; MAILINGLISTE_WOCHEN = Komma-Liste, MAILINGLISTE_VERSANDZEIT
    # = Uhrzeit HH:MM)
    "FORUM_ANZEIGE_AB": "string",  # ISO-Datum, gelesen via get_forum_anzeige_ab
    "EJABBERD_API_URL": "string",
    "EJABBERD_HOST": "string",
    "EJABBERD_MUC_SERVICE": "string",
    "EJABBERD_BOT_JID": "string",
    "EJABBERD_BOT_PASSWORD": "string",
    "EJABBERD_BOT_NICK": "string",
    "ICAL_SECRET": "string",
    "EMAIL_HOST": "string",
    "EMAIL_HOST_USER": "string",
    "EMAIL_HOST_PASSWORD": "string",
    "DEFAULT_FROM_EMAIL": "string",
    "CARDDAV_ADRESSBUCH_NAME": "string",
    "CARDDAV_ORGANISATION": "string",
    "CALDAV_KALENDER_NAME": "string",
    "CALDAV_GEBURTSTAGE_NAME": "string",
    "VEREINSNAME": "string",
    "VEREINSNAME_LANG": "string",
    "VEREINSNAME_KURZ": "string",
    "ANTRAG_EMAIL": "string",
    "VEREINS_URL": "string",
    "MAILINGLISTE_WOCHEN": "string",
    "MAILINGLISTE_VERSANDZEIT": "string",
    "OSM_TILE_URL": "string",
    "OSM_NOMINATIM_URL": "string",
    "MAP_CENTER_LAT": "string",
    "MAP_CENTER_LNG": "string",
    "FILE_PREFIX": "string",
    "DSB_URL": "string",
    "TELEFON_LANDESVORWAHL": "string",
    "VIDEO_URL": "string",
    "VIDEO_API_KEY": "string",
    "VIDEO_API_SECRET": "string",
    "VIDEO_TURN_URL": "string",
    "VIDEO_TURN_SECRET": "string",
    "VIDEO_TURN_TTL": "int",
    # color (Hex-Farbwert; Textfeld + nativer Color-Picker, siehe _color_picker.html)
    "BRAND_FARBE": "color",
    # text (mehrzeilig: Mail-Body, Homepage-Prosa, Adresse, Einwilligung)
    "VEREINSADRESSE": "text",
    "HOMEPAGE_UEBER_UNS": "text",
    "HOMEPAGE_AUFNAHME": "text",
    "MAIL_ANTRAG": "text",
    "MAIL_ANTRAG_ADMIN": "text",
    "MAIL_ANTRAG_ADMIN_MINDERJAEHRIG": "text",
    "MAIL_ANTRAG_ADMIN_FOERDER": "text",
    "MAIL_BESTAETIGUNG": "text",
    "MAIL_BESTAETIGUNG_BESTAETIGT": "text",
    "MAIL_EINLADUNG": "text",
    "MAIL_NEUES_PASSWORT": "text",
    "MAIL_WILLKOMMEN": "text",
    "MAIL_REAKTIVIERT": "text",
    "MAIL_RUNDMAIL": "text",
    "MAIL_FORUM_WICHTIG": "text",
    "MAIL_FOOTER": "text",
    "MAILINGLISTE_TEXT": "text",
    "MAILINGLISTE_EINWILLIGUNG": "text",
    "MAIL_MAILINGLISTE_OPTIN": "text",
    "MAIL_MAILINGLISTE_WILLKOMMEN": "text",
    "MAIL_MAILINGLISTE_BEREITS_ANGEMELDET": "text",
    "MAIL_MAILINGLISTE_ERINNERUNG": "text",
    "HOSTING_ANBIETER_NAME": "text",
    "HOSTING_ANBIETER_ANSCHRIFT": "text",
    "DSB_NAME": "text",
    "DSB_ANSCHRIFT": "text",
    # select (Optionen aus SELECT_OPTIONEN — IANA-Zeitzonen, Sprachkennungen)
    "ZEITZONE": "select",
    "SPRACHE": "select",
}


# Optionlisten für ``select``-Typen — Schlüssel → ((Wert, Anzeige), …). Bewusst
# hartcodiert und DB-frei, damit es mit ``SimpleTestCase`` prüfbar ist. Werte sind
# IANA-Namen; die Gültigkeit testet ``KonfigTypenTest`` gegen
# ``zoneinfo.available_timezones()``.
SELECT_OPTIONEN: dict[str, tuple[tuple[str, str], ...]] = {
    "ZEITZONE": (
        ("Europe/Berlin", "Berlin (DE)"),
        ("Europe/Zurich", "Zürich (CH)"),
        ("Europe/Vienna", "Wien (AT)"),
        ("Europe/Amsterdam", "Amsterdam (NL)"),
        ("Europe/Brussels", "Brüssel (BE)"),
        ("Europe/Paris", "Paris (FR)"),
        ("Europe/Luxembourg", "Luxemburg (LU)"),
        ("Europe/Copenhagen", "Kopenhagen (DK)"),
        ("Europe/Stockholm", "Stockholm (SE)"),
        ("Europe/Oslo", "Oslo (NO)"),
        ("Europe/Helsinki", "Helsinki (FI)"),
        ("Europe/Warsaw", "Warschau (PL)"),
        ("Europe/Prague", "Prag (CZ)"),
        ("Europe/Rome", "Rom (IT)"),
        ("Europe/Madrid", "Madrid (ES)"),
        ("Europe/Lisbon", "Lissabon (PT)"),
        ("Europe/London", "London (UK)"),
        ("Europe/Dublin", "Dublin (IE)"),
        ("Atlantic/Canary", "Kanaren"),
        ("America/New_York", "New York (US-Ost)"),
        ("America/Los_Angeles", "Los Angeles (US-West)"),
        ("UTC", "UTC"),
    ),
    # Die Portaltexte sind deutsch; diese Auswahl steuert Djangos eigene
    # Texte sowie Datums- und Zahlenformate. Nur Sprachen, für die Django
    # Übersetzungen mitbringt.
    "SPRACHE": (
        ("de-de", "Deutsch"),
        ("de-at", "Deutsch (Österreich)"),
        ("de-ch", "Deutsch (Schweiz)"),
        ("en-gb", "Englisch (UK)"),
        ("en-us", "Englisch (US)"),
        ("fr-fr", "Französisch"),
        ("nl-nl", "Niederländisch"),
    ),
}


def feldtyp(key: str) -> str:
    """Liefert das Eingabewidget (``bool``/``int``/``string``/``text``/``select``).

    Unbekannte Schlüssel bekommen ``text`` (Textarea) — das sicherste Widget, falls
    ein ad-hoc angelegter Schlüssel nicht in ``FELDTYPEN`` steht.
    """
    return FELDTYPEN.get(key, "text")


# Anzeigereihenfolge der Schlüssel innerhalb ihrer Gruppe — nicht alphabetisch,
# sondern nach Gesichtspunkten: beim Verein beginnt die URL (technische Basis),
# dann Name, Adresse, Homepage-Texte; bei Mailtexten der Mitglied-Lebenszyklus
# (Einladung → Antrag → Aktivierung → Bestätigung → Passwort → Rundmail → Footer);
# bei CalDAV/CardDAV der Schalter vor den Detailparametern. Ein Schlüssel ohne
# Eintrag hier fällt ans Ende seiner Gruppe (alphabetisch).
SCHLUESSEL_REIHENFOLGE: tuple[str, ...] = (
    # Verein & Portal — Basis zuerst, dann Namen, Anschrift, Homepage-Texte
    "VEREINS_URL", "VEREINSNAME", "VEREINSNAME_LANG", "VEREINSNAME_KURZ",
    "BRAND_FARBE",
    "VEREINSADRESSE", "HOMEPAGE_UEBER_UNS", "HOMEPAGE_AUFNAHME",
    # Mitgliedsantrag & Dokumente — Fristen, dann wohin gehen Anträge, dann die verlinkten Dokumente
    "MITGLIED_EINLADUNG_TAGE", "MITGLIED_BESTAETIGUNG_TAGE",
    "ANTRAG_EMAIL", "SATZUNG_FILE_ID", "BEITRAGSORDNUNG_FILE_ID",
    # Datenschutz-Texte — Hosting-Anbieter, dann Aufsichtsbehörde
    "HOSTING_ANBIETER_NAME", "HOSTING_ANBIETER_ANSCHRIFT",
    "DSB_NAME", "DSB_ANSCHRIFT", "DSB_URL",
    # E-Mail-Versand — SMTP-Verbindung, dann Absender, dann Global-Schalter
    "EMAIL_HOST", "EMAIL_PORT", "EMAIL_HOST_USER", "EMAIL_HOST_PASSWORD",
    "EMAIL_USE_TLS", "EMAIL_USE_SSL", "DEFAULT_FROM_EMAIL", "MAIL_BEI_AKTIVIERUNG",
    "MAIL_SIGNATUR_MITGLIEDER_ANZEIGEN", "FORUM_WICHTIG_MAIL_AKTIV",
    # E-Mail-Texte — Mitglied-Lebenszyklus
    "MAIL_EINLADUNG", "MAIL_ANTRAG", "MAIL_ANTRAG_ADMIN",
    "MAIL_ANTRAG_ADMIN_MINDERJAEHRIG", "MAIL_ANTRAG_ADMIN_FOERDER",
    "MAIL_WILLKOMMEN", "MAIL_REAKTIVIERT",
    "MAIL_BESTAETIGUNG", "MAIL_BESTAETIGUNG_BESTAETIGT",
    "MAIL_NEUES_PASSWORT", "MAIL_RUNDMAIL", "MAIL_FORUM_WICHTIG", "MAIL_FOOTER",
    # Auftritts-Mailingliste — Timing-Parameter, dann Formular-Texte, dann Mailtexte
    "MAILINGLISTE_WOCHEN", "MAILINGLISTE_VERSANDZEIT", "MAILINGLISTE_INTERVALL_MIN",
    "MAILINGLISTE_OPTIN_TAGE", "MAILINGLISTE_TEXT", "MAILINGLISTE_EINWILLIGUNG",
    "MAIL_MAILINGLISTE_OPTIN", "MAIL_MAILINGLISTE_WILLKOMMEN",
    "MAIL_MAILINGLISTE_BEREITS_ANGEMELDET", "MAIL_MAILINGLISTE_ERINNERUNG",
    # Kalender (CalDAV) — Schalter, Namen, Zeitraum, Auth, ICS-Alternative
    "CALDAV_AKTIV", "CALDAV_KALENDER_NAME", "CALDAV_GEBURTSTAGE",
    "CALDAV_GEBURTSTAGE_NAME", "CALDAV_TAGE_RUECKWIRKEND",
    "CALDAV_STANDARDDAUER_STUNDEN",
    "CALDAV_AUTH_TTL", "CALDAV_MAX_FEHLVERSUCHE_PRO_STUNDE",
    "ICAL_TAGE_RUECKWIRKEND", "ICAL_SECRET",
    # Adressbuch (CardDAV) — Schalter, Namen, Foto, Auth
    "CARDDAV_AKTIV", "CARDDAV_ADRESSBUCH_NAME", "CARDDAV_ORGANISATION",
    "CARDDAV_FOTO", "CARDDAV_AUTH_TTL", "CARDDAV_MAX_FEHLVERSUCHE_PRO_STUNDE",
    # Forum-Chat (XMPP) — Server, dann Bot
    "EJABBERD_HOST", "EJABBERD_MUC_SERVICE", "EJABBERD_API_URL",
    "EJABBERD_API_TIMEOUT",
    "EJABBERD_BOT_JID", "EJABBERD_BOT_PASSWORD", "EJABBERD_BOT_NICK",
    "EJABBERD_BOT_PORT",
    "EJABBERD_BOT_RESCAN_SECONDS", "EJABBERD_BOT_RELAY_SECONDS",
    # Videokonferenz (LiveKit) — Schalter, dann Adresse und Zugang
    "VIDEO_AKTIV", "VIDEO_URL", "VIDEO_API_KEY", "VIDEO_API_SECRET",
    "VIDEO_TURN_URL", "VIDEO_TURN_SECRET", "VIDEO_TURN_TTL",
    # Portal, Karte & Benachrichtigungen — Sprache, Zeitzone, Limits, Karte, OSM-Server, Benachrichtigungen
    "SPRACHE", "ZEITZONE", "TELEFON_LANDESVORWAHL",
    "UPLOAD_MAX_MB", "PWRESET_MAX_PER_HOUR", "MAP_CENTER_ID", "MAP_DEFAULT_ZOOM",
    "MAP_CENTER_LAT", "MAP_CENTER_LNG", "OSM_TILE_URL", "OSM_NOMINATIM_URL",
    "NOTIFY_POLL_MS", "NOTIFY_DISMISS_MS", "TERMIN_BANNER_AKTIV", "FILE_PREFIX",
    # Aufbewahrung & Bereinigung — Löschfristen der Cleanup-Jobs
    "AENDERUNGSPROTOKOLL_AUFBEWAHRUNG_TAGE", "DATEIVERSION_AUFBEWAHRUNG_TAGE",
    "DATEIVERSION_AUFBEWAHRUNG_ANZAHL", "ERINNERUNG_VERSAND_AUFBEWAHRUNG_TAGE",
    "FORUM_ANZEIGE_AB", "SICHERUNG_STUNDEN",
)
_REIHENFOLGE_INDEX: dict[str, int] = {k: i for i, k in enumerate(SCHLUESSEL_REIHENFOLGE)}
_REIHENFOLGE_ENDE = len(SCHLUESSEL_REIHENFOLGE)


def _sortierschluessel(key: str) -> tuple:
    """Position in ``SCHLUESSEL_REIHENFOLGE``; unbekannte Schlüssel ans Ende."""
    return (_REIHENFOLGE_INDEX.get(key, _REIHENFOLGE_ENDE), key)


# --- Vollständigkeit ------------------------------------------------------
#
# Welche Schlüssel überhaupt zum Katalog gehören, steht in
# ``SCHLUESSEL_REIHENFOLGE`` — ``KonfigGruppenTest`` hält die Menge deckungsgleich
# mit ``_CONFIG_DEFAULTS``. Deshalb reicht die Konstante hier als Katalog, und das
# Modul bleibt ohne Import aus ``apps.py``.
_KATALOG: frozenset[str] = frozenset(SCHLUESSEL_REIHENFOLGE)

# Schlüssel, bei denen ein leerer Wert **kein** Mangel ist. Die Regel dahinter:
# leer darf bleiben, wo der Code einen arbeitsfähigen Ersatz kennt
# (``CARDDAV_ADRESSBUCH_NAME`` → Vereinsname) oder wo leer eine gemeinte
# Betriebsart ist, die eine Funktion abschaltet (``EMAIL_HOST`` → kein Versand).
# Pflicht ist alles andere — auch das, was der Code zwar mit einem hartkodierten
# Wert auffängt, aber mit einem fremden (``VEREINSNAME``).
#
# Bewusst eine Ausnahmeliste, keine Pflichtliste: ein neuer Schlüssel gilt damit
# erst einmal als Pflicht und fällt im Banner auf, statt still leer zu bleiben.
# Wer ihn optional meint, trägt ihn hier mit der Begründung ein.
OPTIONAL_LEER: frozenset[str] = frozenset({
    # Abschalter — leer ist die dokumentierte „Funktion aus"-Stellung
    "EMAIL_HOST",            # leer = kein E-Mail-Versand (is_email_configured)
    "ICAL_SECRET",           # leer = kein öffentlicher iCal-Feed
    "EJABBERD_HOST",         # leer = keine XMPP-Brücke (is_ejabberd_configured)
    "EJABBERD_MUC_SERVICE",
    "EJABBERD_BOT_JID",
    "EJABBERD_BOT_PASSWORD",
    "EJABBERD_BOT_NICK",     # leer = „Bot"
    # SMTP ohne Anmeldung ist ein normaler Fall
    "EMAIL_HOST_USER",
    "EMAIL_HOST_PASSWORD",
    # Ersatz im Code dokumentiert
    "CARDDAV_ADRESSBUCH_NAME",   # → „<Vereinsname> – Mitglieder"
    "CARDDAV_ORGANISATION",      # → langer Vereinsname
    "CALDAV_KALENDER_NAME",      # → „<Vereinsname> – Termine"
    "CALDAV_GEBURTSTAGE_NAME",   # → „<Vereinsname> – Geburtstage"
    "VEREINSADRESSE",            # → es werden nur die Vorstandsnamen genannt
    "ANTRAG_EMAIL",              # → Mitglieder mit change_user-Recht
    "SATZUNG_FILE_ID",           # → kein Link in den Formularen
    "BEITRAGSORDNUNG_FILE_ID",   # → kein Link in den Formularen
    "MAP_CENTER_ID",             # → MAP_CENTER_LAT / MAP_CENTER_LNG
    # Textbausteine, die nur ergänzen
    "MAIL_FOOTER",                      # leer = keine Fußzeile
    "MAIL_ANTRAG_ADMIN_MINDERJAEHRIG",  # Zusatz zu MAIL_ANTRAG_ADMIN
    "MAIL_ANTRAG_ADMIN_FOERDER",        # Zusatz zu MAIL_ANTRAG_ADMIN
    # Videokonferenz: leer = Funktion aus (VIDEO_AKTIV schaltet sie ein, diese
    # drei Werte verbinden sie mit dem externen LiveKit-Dienst)
    "VIDEO_URL",
    "VIDEO_API_KEY",
    "VIDEO_API_SECRET",
    # TURN ist optional: leer = kein Relay, die Anrufe laufen direkt
    "VIDEO_TURN_URL",
    "VIDEO_TURN_SECRET",
})


def ist_pflicht(key: str) -> bool:
    """Muss dieser Schlüssel einen Wert tragen?

    Nur Katalogschlüssel: ein manuell angelegter Schlüssel (Gruppe „sonstiges")
    ist nie Pflicht — das Portal kennt ihn nicht und kann ihn nicht vermissen.
    """
    return key in _KATALOG and key not in OPTIONAL_LEER


def ist_unvollstaendig(key: str, value) -> bool:
    """Pflichtschlüssel ohne Wert — reine Leerzeichen zählen als leer."""
    return ist_pflicht(key) and not (value or "").strip()


def fehlende_schluessel(vorhanden) -> tuple[str, ...]:
    """Katalogschlüssel ohne eigene Zeile, in Anzeigereihenfolge.

    Normalerweise leer: ``_seed_config`` legt beim Start jeden Katalogschlüssel
    an. Übrig bleibt, wer eine Zeile von Hand aus der Tabelle entfernt hat — für
    diesen Schlüssel greift dann still der Vorgabewert im Code.
    """
    da = set(vorhanden)
    return tuple(k for k in SCHLUESSEL_REIHENFOLGE if k not in da)


def zaehle_unvollstaendig(rows) -> int:
    """Wie viele Pflichtschlüssel ohne Wert dastehen."""
    return sum(1 for r in rows if ist_unvollstaendig(r["key"], r.get("value")))


# Dienste, die ohne ihre Schlüssel schlicht nicht laufen. Das ist **kein Mangel** —
# der Verzicht kann gewollt sein, deshalb stehen dieselben Schlüssel auch in
# OPTIONAL_LEER — aber der Betreiber soll es auf der Konfigurationsseite sehen
# statt es im Betrieb zu merken: ohne SMTP gibt es keine Aktivierung, kein
# Passwort-Zurücksetzen, keine Rückbestätigung und keine Auftritts-Erinnerung.
#
# Die Bedingungen sind dieselben wie in ``app_settings.is_email_configured()`` und
# ``is_ejabberd_configured()`` — eine Abweichung wäre ein stiller Widerspruch
# zwischen Anzeige und Laufzeit. ``DienstTest`` hält beides zusammen.
DIENSTE: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("E-Mail-Versand", ("EMAIL_HOST",)),
    ("XMPP-Brücke der Foren", ("EJABBERD_HOST", "EJABBERD_BOT_JID")),
)


def abgeschaltete_dienste(rows) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """``(Name, fehlende Schlüssel)`` je Dienst, dem mindestens ein Schlüssel fehlt.

    Genannt werden nur die **leeren** Schlüssel, nicht alle des Dienstes: der Banner
    soll auf das zeigen, was zu füllen ist.
    """
    werte = {r["key"]: (r.get("value") or "").strip() for r in rows}
    ergebnis = []
    for name, keys in DIENSTE:
        fehlend = tuple(k for k in keys if not werte.get(k))
        if fehlend:
            ergebnis.append((name, fehlend))
    return tuple(ergebnis)


class Gruppe(NamedTuple):
    id: str
    titel: str
    hinweis: str
    keys: tuple[str, ...]      # exakte Schlüsselnamen
    praefixe: tuple[str, ...]  # Präfix-Zuordnungen


# Reihenfolge = Ausgabereihenfolge. „sonstiges" steht hier nicht drin — die
# Restgruppe wird in ``gruppiere()`` nur bei Bedarf ans Ende gehängt.
GRUPPEN: tuple[Gruppe, ...] = (
    Gruppe(
        id="verein",
        titel="Verein & Portal",
        hinweis="Name, Anschrift, Akzentfarbe und öffentliche Startseite",
        keys=("VEREINSADRESSE", "VEREINS_URL", "BRAND_FARBE"),
        praefixe=("VEREINSNAME", "HOMEPAGE_"),
    ),
    Gruppe(
        id="aufnahme",
        titel="Mitgliedsantrag, Fristen & Dokumente",
        hinweis="Einladungs- und Bestätigungsfristen, Antragseingang und verlinkte "
        "Satzung sowie Beitragsordnung",
        keys=(
            "MITGLIED_EINLADUNG_TAGE",
            "MITGLIED_BESTAETIGUNG_TAGE",
            "ANTRAG_EMAIL",
            "SATZUNG_FILE_ID",
            "BEITRAGSORDNUNG_FILE_ID",
        ),
        praefixe=(),
    ),
    Gruppe(
        id="datenschutz",
        titel="Datenschutz-Texte",
        hinweis="Hosting-Anbieter und Aufsichtsbehörde in der Datenschutzerklärung",
        keys=(
            "HOSTING_ANBIETER_NAME",
            "HOSTING_ANBIETER_ANSCHRIFT",
            "DSB_NAME",
            "DSB_ANSCHRIFT",
            "DSB_URL",
        ),
        praefixe=(),
    ),
    Gruppe(
        id="mailversand",
        titel="E-Mail-Versand",
        hinweis="SMTP-Zugang, Absenderadresse und Zusatzmails",
        keys=(
            "DEFAULT_FROM_EMAIL",
            # Schalter (1/0), der MAIL_WILLKOMMEN/MAIL_REAKTIVIERT unterdrückt —
            # kein Text, deshalb auch heute schon in MAIL_NON_TEXT_KEYS des JS.
            "MAIL_BEI_AKTIVIERUNG",
            # Schalter (1/0) für die Mitgliedernamen unter der Rundmail-Signatur.
            "MAIL_SIGNATUR_MITGLIEDER_ANZEIGEN",
            # Schalter (1/0) für die Zusatzmail bei wichtigen Forenbeiträgen.
            "FORUM_WICHTIG_MAIL_AKTIV",
        ),
        praefixe=("EMAIL_",),
    ),
    Gruppe(
        id="mailtexte",
        titel="E-Mail-Texte",
        hinweis="Textbausteine der automatischen E-Mails (Wiki-Markup)",
        keys=(),
        praefixe=("MAIL_",),
    ),
    Gruppe(
        id="mailingliste",
        titel="Auftritts-Mailingliste",
        hinweis="Öffentliche Auftritts-Informationen ohne Mitgliederkonto",
        keys=(),
        praefixe=("MAILINGLISTE_", "MAIL_MAILINGLISTE_"),
    ),
    Gruppe(
        id="caldav",
        titel="Kalender (CalDAV)",
        hinweis="Kalender-Schnittstelle für Geräte",
        keys=(
            # Der alte ICS-Feed ist die Alternative ohne Login zum CalDAV-Kalender
            # und wird auf derselben Termine-Seite angeboten.
            "ICAL_SECRET",
            "ICAL_TAGE_RUECKWIRKEND",
        ),
        praefixe=("CALDAV_",),
    ),
    Gruppe(
        id="carddav",
        titel="Adressbuch (CardDAV)",
        hinweis="Adressbuch-Schnittstelle für Geräte",
        keys=(),
        praefixe=("CARDDAV_",),
    ),
    Gruppe(
        id="xmpp",
        titel="Forum-Chat (XMPP)",
        hinweis="Anbindung der Foren an ejabberd",
        keys=(),
        praefixe=("EJABBERD_",),
    ),
    Gruppe(
        id="video",
        titel="Videokonferenz (LiveKit)",
        hinweis="Konferenzen in Foren: Wer das Forum lesen darf, kann über dessen "
        "Konferenz-Button beitreten; die Medien laufen über einen externen LiveKit-Dienst",
        keys=(),
        praefixe=("VIDEO_",),
    ),
    Gruppe(
        id="portal",
        titel="Portal, Karte & Benachrichtigungen",
        hinweis="Sprache, Zeitzone und Landesvorwahl, Upload-Grenze, Karten-Mittelpunkt, OSM-Server, "
        "Benachrichtigungs-Intervalle und Terminerinnerung",
        keys=(
            "SPRACHE",
            "ZEITZONE",
            "TELEFON_LANDESVORWAHL",
            "UPLOAD_MAX_MB",
            "PWRESET_MAX_PER_HOUR",
            "OSM_TILE_URL",
            "OSM_NOMINATIM_URL",
            "TERMIN_BANNER_AKTIV",
            "FILE_PREFIX",
        ),
        praefixe=("MAP_", "NOTIFY_"),
    ),
    Gruppe(
        id="aufbewahrung",
        titel="Aufbewahrung & Bereinigung",
        hinweis="Löschfristen der Cleanup-Jobs (Änderungsprotokoll, Dateiversionen, "
        "Versand-Marker), Stichtag der Forenanzeige und Abstand der Datenbank-Sicherung",
        keys=(
            "AENDERUNGSPROTOKOLL_AUFBEWAHRUNG_TAGE",
            "DATEIVERSION_AUFBEWAHRUNG_TAGE",
            "DATEIVERSION_AUFBEWAHRUNG_ANZAHL",
            "ERINNERUNG_VERSAND_AUFBEWAHRUNG_TAGE",
            "FORUM_ANZEIGE_AB",
            "SICHERUNG_STUNDEN",
        ),
        praefixe=(),
    ),
)

# VEREINS_URL baut zwar nur Links in E-Mails (get_base_url()), steht aber hier,
# weil wer die Portal-Adresse sucht, sie hier sucht. Der Gruppenhinweis nennt
# nur die Gruppenzweck, nicht diese Einzelnote — die steht bewusst im Code.

_SONSTIGE = Gruppe(
    id="sonstiges",
    titel="Zusätzliche Parameter",
    hinweis="Manuell angelegte Schlüssel ohne feste Zuordnung — hier gefahrlos löschbar",
    keys=(),
    praefixe=(),
)

_EXAKT: dict[str, str] = {k: g.id for g in GRUPPEN for k in g.keys}
# Längstes Präfix zuerst, damit MAIL_MAILINGLISTE_ vor MAIL_ zieht.
_PRAEFIXE: tuple[tuple[str, str], ...] = tuple(
    sorted(
        ((pfx, g.id) for g in GRUPPEN for pfx in g.praefixe),
        key=lambda pp: len(pp[0]),
        reverse=True,
    )
)


def zuordnung(key: str) -> str:
    """Liefert die Gruppen-ID für einen Schlüssel.

    Exakter Treffer schlägt Präfix, längstes Präfix schlägt kürzere, sonst
    ``"sonstiges"``.
    """
    gid = _EXAKT.get(key)
    if gid is not None:
        return gid
    for pfx, gid in _PRAEFIXE:
        if key.startswith(pfx):
            return gid
    return _SONSTIGE.id


def gruppiere(rows: list[dict]) -> list[dict]:
    """Sortiert ``rows`` (je mit ``key``) in die thematischen Gruppen.

    Gibt die Gruppen in Definitionsreihenfolge zurück, überspringt leere
    Gruppen und erhält die Eingabereihenfolge innerhalb einer Gruppe. Die
    Restgruppe „sonstiges" wird nur bei Bedarf ans Ende gehängt.
    """
    nach_id: dict[str, list[dict]] = {g.id: [] for g in GRUPPEN}
    nach_id[_SONSTIGE.id] = []
    for row in rows:
        # Kopie mit angereichertem ``typ``/``manuell``/``pflicht`` — der Eingabe-dict wird nicht mutiert.
        gid = zuordnung(row["key"])
        typ = feldtyp(row["key"])
        eintrag = {
            **row,
            "typ": typ,
            "manuell": gid == _SONSTIGE.id,
            "pflicht": ist_pflicht(row["key"]),
            "optionen": SELECT_OPTIONEN.get(row["key"], ()) if typ == "select" else (),
        }
        nach_id[gid].append(eintrag)

    ergebnis: list[dict] = []
    for g in GRUPPEN:
        eintraege = nach_id[g.id]
        if not eintraege:
            continue
        eintraege.sort(key=lambda e: _sortierschluessel(e["key"]))
        ergebnis.append(
            {"id": g.id, "titel": g.titel, "hinweis": g.hinweis, "eintraege": eintraege}
        )
    rest = nach_id[_SONSTIGE.id]
    if rest:
        rest.sort(key=lambda e: _sortierschluessel(e["key"]))
        ergebnis.append(
            {"id": _SONSTIGE.id, "titel": _SONSTIGE.titel, "hinweis": _SONSTIGE.hinweis, "eintraege": rest}
        )
    return ergebnis