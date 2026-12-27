# Änderungen

Alle nennenswerten Änderungen an diesem Projekt stehen in dieser Datei, die jüngste oben.

Das Format folgt [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), die Auslieferungen
folgen [semantischer Versionierung](https://semver.org/lang/de/). Ein Eintrag sagt in höchstens
drei Sätzen, *was* sich ändert — wie es dazu kam, steht im Commit. Wie eine Auslieferung
freigegeben wird (Sammelabschnitt umbenennen, committen, taggen), steht in `INSTALL.md`.

## v1.2.11 — 2026-12-27

### Hinzugefügt

- Videokonferenz: Jedes Forum hat eine eigene, immer beitretbare Konferenz. Der Button „Konferenz“ neben dem Forums-Titel zeigt die Zahl der aktiven Teilnehmer und nennt sie im Tooltip; beitreten können nur Mitglieder, die das Forum lesen dürfen. Im Raum gibt es Mikrofon, Kamera, Bildschirm teilen und Verlassen.

### Geändert

- Videokonferenz: Die Teilnehmerliste wird beim Verlassen sofort und sonst nach zwei Minuten ohne Verbindung gelöscht; die Datenschutzerklärung beschreibt die forengebundenen Konferenzen und diese Löschung.

### Entfernt

- Videokonferenz: Der bisherige portalweite Eintrag „Anruf“ in der Seitenleiste mit Klingel-Popup, Klingelton und globaler Statusabfrage ist entfernt. Die Seite `/intern/anruf/` und ihre Endpunkte gibt es nicht mehr.

## v1.2.10 — 2026-12-20

### Hinzugefügt

- Wiki: Mit `[[Galerie:<Ordner-ID>|Name]]` verlinkt ein Artikel oder Forenbeitrag auf die Galerie eines Ordners; ohne Namen zeigt der Link den Ordnernamen.
- Artikel-Editor: Die Syntax-Hilfe hat einen Galerie-Knopf, der die zuletzt angelegten Ordner mit ausschließlich Bildern zur Auswahl öffnet und den passenden Galerie-Link einfügt.

### Geändert

- Abhängigkeiten auf aktuelle Fassungen angehoben: gunicorn 27.0.1, httpx 0.29.0, icalendar 7.3.3, pypdfium2 5.15.2, reportlab 5.1.3, slixmpp 1.18.0, django-tables2 3.0.1, mysqlclient 2.3.2 (jetzt exakt gepinnt), htmx 2.0.11, SortableJS 1.15.7, Dropzone 6.3.5 und livekit-client 2.26.3.
- Layout: Kopfleiste, Termin-Banner und die festen Aktionsleisten enden mit ihrer Fläche auf gedeckelten Seiten an derselben rechten Kante wie der Inhalt. Kalender und Forum-Suche sind auf 1400 px, der Artikel-Editor auf 824 px und die Änderungsseite auf 1100 px begrenzt; die Karte bleibt mitsamt Kopfleiste und Banner absichtlich randlos.
- Galerie: Die Adresse der Bildergalerie heißt jetzt `/intern/galerie/<ordner_id>/`; die Schreibweise „Gallerie“ ist aus Pfad, Code und Dokumentation entfernt.

### Behoben

- Artikel-Editor: In der Syntax-Hilfe bleibt die Beschriftung der Knöpfe beim Überfahren sichtbar; der Knopf bekommt keine Markenfläche mehr, die im hellen Thema Schrift und Hintergrund gleich färbte.
- Kleine Ablageflächen (Profilbild, Lied-Medien, Termin-Dateien, Artikel-Editor) öffnen die Dateiauswahl wieder per Klick oder Tippen auf Inhalt und Symbol; Dropzone 6 öffnet sie nur noch beim direkten Klick auf die Fläche selbst.

### Sicherheit

- Django auf 6.0.11, Pillow auf 13.0.0, django-filer auf 3.6.0 und tzdata auf 2026.6 angehoben; die Versionen schließen bekannte Sicherheitslücken in ORM, Bilddecodern und Dateiverwaltung.

## v1.2.9 — 2026-12-12

### Hinzugefügt

- Artikel: Mit `{bestellung:Titel:Preis:Ende}` sammelt ein Artikel Kartenbestellungen für eine Aufführung. Jedes Mitglied trägt nur die eigene Anzahl ein, und die Liste zeigt Name, Anzahl und Summe samt Gesamtsumme; nach dem Ende-Datum ist sie nur noch lesbar.
- Videokonferenz: Der Eintrag „Anruf“ in der Seitenleiste ruft alle Mitglieder mit geöffnetem Portal; sie bekommen ein Fenster mit Annehmen oder Ablehnen und einen Klingelton, und alle Angenommenen treffen sich in einem gemeinsamen Raum. Die Medien laufen über einen selbst betriebenen LiveKit-Dienst, CantorHub speichert weder Bild noch Ton. Einrichtung, Grenzen und Datenschutz stehen in `docs/video.md`.
- Videokonferenz: Ein eigener coturn lässt sich als TURN-Fallback anbinden; CantorHub erzeugt dafür kurzlebige Zugangsdaten aus einem Shared Secret, das den Server nie verlässt.

## v1.2.8 — 2026-11-15

### Sicherheit

- Auftritts-Mailingliste: Eine Anmeldung, deren Name nach Link, Adresse oder Mail-Markup aussieht, wird stillschweigend verworfen — keine Zeile, keine Bestätigungsmail, nur ein Logeintrag mit IP und Zieldomain. Bisher ließ sich über das Namensfeld Spam per Bestätigungsmail an fremde Adressen verschicken.
- E-Mails: Eingesetzte Platzhalterwerte wie Namen oder Forenthemen erzeugen kein Mail-Markup mehr — kein benannter Link, kein Button, kein Fettdruck. So ließ sich etwa über den Vornamen im Beitrittsformular ein getarnter Link in die Hinweismail an die Mitgliederverwalter schleusen; nur die Hinweistexte und der Rundmail-Text behalten ihr Markup.

## v1.2.7 — 2026-11-06

### Hinzugefügt

- Forum-Chat: Der Nickname des Forum-Bots in den XMPP-Räumen und im Portal ist in der Konfiguration einstellbar (`EJABBERD_BOT_NICK`, Standard „Bot“; leer fällt darauf zurück). Ein Wechsel löst einen sauberen Bot-Neustart aus, und die Echos der MUC-History werden über ihre origin-id erkannt, sodass keine Beiträge doppelt entstehen.

### Behoben

- Sicherung: Die Datenmigration 0006 las ihre Zeilen aus der Standarddatenbank statt aus der entstehenden Sicherungskopie, sodass jede Sicherung auf MariaDB mit „Unknown column original_id“ abbrach. Sie arbeitet jetzt auf der Zieldatenbank; bestehende Sicherungen sind nicht betroffen.

## v1.2.6 — 2026-11-05

### Hinzugefügt

- Foren: Ein Beitrag lässt sich im Eingabefeld als „wichtig“ markieren; er erscheint dann mit einem Hinweis in der Kopfzeile und geht zusätzlich als E-Mail an alle, die das Forum lesen dürfen. Die Zusatzmail lässt sich im Profil unter „Benachrichtigungen“ abschalten (voreingestellt an) und in der Konfiguration instanzweit ausschalten (`FORUM_WICHTIG_MAIL_AKTIV`).

### Geändert

- Foren: Zwischen Eingabefeld und Nachrichtenliste lässt sich die Höhe des Eingabefelds jetzt an einem Griff mit Doppelpfeil ziehen oder mit den Pfeiltasten ändern; ein Doppelklick stellt die Standardhöhe wieder her, und die gewählte Höhe bleibt beim nächsten Besuch erhalten.
- Foren: Die Forum-Ansicht ist auf die Lesebreite der Wiki begrenzt (824 px); die Forenliste unter `/intern/forum/` bleibt in der vollen Breite.

## v1.2.5 — 2026-11-04

### Hinzugefügt

- Rundmail: Wer für mehrere Gruppen verschicken darf, sieht über der Gruppenauswahl einen Hinweis, dass der Name der gewählten Gruppe in der Signatur erscheint.
- Rundmail: Die Mitgliedernamen unter der Gruppensignatur lassen sich in der Konfiguration abschalten (`MAIL_SIGNATUR_MITGLIEDER_ANZEIGEN`, standardmäßig aus). Ohne sie unterschreibt nur der Gruppenname, in der gesendeten Mail wie in der Vorschau im Formular.
- Konfiguration: Jeder E-Mail-Text hat in seiner Beschreibung einen Knopf „Vorschau“, der die gespeicherte Fassung in einem überlagernden Fenster mit Absender, Empfänger, Betreff und Beispielwerten für die Platzhalter zeigt. Das Fenster nutzt dieselben Vorlagen wie der Versand, seine Beispiel-Links bleiben ohne Ziel, und der Mail-Rahmen lädt aus einer eigenen, fürs Einbetten freigegebenen Adresse — so blockt auch Firefox ihn nicht.

### Geändert

- Hilfe: Die Artikel „Chat auf dem Telefon“, „Termine aufs Telefon“ und „Kontakte aufs Telefon“ verlinken Conversations und DAVx⁵ zusätzlich direkt als APK, sodass man dafür nicht erst F-Droid installieren muss.

## v1.2.4 — 2026-11-01

### Hinzugefügt

- Änderungsprotokoll: Das Protokoll hat jetzt den Filter-Baukasten und die Spaltenauswahl wie die anderen Listen. Gefiltert wird nach Datum, Benutzer (auch „System“), Gruppe des Benutzers, Bereich und Aktion; gemerkte Filter von vorher gelten weiter.
- Termine, Artikel und Foren: Die Listen haben jetzt den Filter-Baukasten und die Spaltenauswahl wie Mitgliederliste und Repertoire. Termine filtern nach Text, Datum und Ort sowie danach, ob ein Termin angekündigt ist, ein Konzert ist, einen Ablauf hat oder die Anwesenheit abfragt; Artikel nach Name, Text, Autor und Datum; Foren nach Kategorie, Thema, letztem Beitrag und Ungelesenem.
- Orte: Die Liste unter Orte hat jetzt den Filter-Baukasten und die Spaltenauswahl wie Mitgliederliste und Repertoire. Gefiltert wird nach Name, Adresse, Beschreibung und danach, ob ein Ort auf der Karte liegt; die Beschreibung lässt sich als Spalte einblenden.
- Artikel: `{symbol:trichter}` zeigt ein Symbol der Oberfläche mitten im Text, etwa Trichter, Spalten, Papierflieger oder Neuer Ordner. „Hilfe:Wiki“ listet alle Namen, der Spickzettel im Editor fügt die Markierung ein. Die mitgelieferten Hilfe-Artikel zeigen die Symbole, die sie beschreiben, jetzt selbst.

### Geändert

- Artikel: Der Text hat jetzt eine Lesebreite von rund 75 Zeichen statt über 140, und das Dokument ist auf 824 px gedeckelt. Abschnitte stehen eine Ebene unter dem Titel — `==` wird zur h2, die erste Überschrift zur h1. Notizkästen, Tabellen und Listenmarker sind neutral statt in der Akzentfarbe.
- Handy: Navigationszeilen, Knöpfe und Tabellenzeilen sind auf Touchgeräten größer (44 statt 33 px), und die drei Antwortknöpfe stehen gleich breit in einer Zeile statt umzubrechen.
- Seiten: Alle Seiten beginnen an derselben linken Kante; Listen und Forum sind auf 1400 px gedeckelt, Detailseiten auf 1100 px, statt auf großen Bildschirmen über die volle Breite zu laufen.
- Symbole: Die Navigation der Sidebar und alle kopierten Seitensymbole kommen jetzt aus einer Liste und zeichnen mit einer Strichstärke; das fehlerhafte Dokument-Symbol der Artikelköpfe ist dabei ersetzt.
- Oberfläche: Abstände folgen einem 4-px-Raster (2, 4, 8, 12, 16 …), ungerade Werte wie 7 oder 11 px gibt es nicht mehr; Radien kommen aus vier Stufen statt aus dreizehn Einzelwerten.
- Forum: Alle Beiträge stehen auf einer linken Achse, Autor und Uhrzeit in einer Kopfzeile über der Blase statt in ihrem Rand. Emoji- und Senden-Knopf liegen jetzt im Eingabefeld, und der Reaktions-Knopf ist auf Touchgeräten dauerhaft sichtbar.
- Kopfleiste: Die Aktionen stehen in vier Gruppen (Navigation, Werkzeuge, Dateien, Verwaltung), und Löschen hebt sich beim Überfahren in der Warnfarbe ab. Auf dem Handy wandern die Nebenaktionen in ein „…“-Menü mit Beschriftung, sodass der Seitentitel Platz behält.
- Listen: Die Tabellen trennen ihre Zeilen nur noch mit dem Zebrastreifen; die zusätzliche, kaum sichtbare Zeilenlinie entfällt. Datum, Vorname, Stimme und Aufstellung stehen so breit wie ihr Inhalt, sodass zusammengehörige Angaben zusammenrücken.
- Termin-Banner: Der Hinweis auf den nächsten Termin ist jetzt eine ruhige Zeile mit neutraler Fläche statt einer akzentfarben getönten Leiste über jeder Seite. Der Terminname steht vorn, der Vorlauf am Ende der Datumszeile; auf schmalen Bildschirmen entfällt er.
- Karten: Kartenüberschriften sind jetzt kleine graue Beschriftungen über einer feinen Trennlinie statt Versalien in Markenfarbe über einem 2-px-Balken; Panel-, Abstimmungs- und Artikeltitel führen ebenfalls keine Markenlinie mehr.
- Farben: Die Zustandsfarben (Zusage, Absage, Fehler) sind fest und folgen nicht der Akzentfarbe; außerhalb des Akzents steht Rot nur noch für Löschen und Fehler. Wochenenden im Kalender sind neutral, die Symbole im Download-Menü tragen keine eigenen Farben mehr.
- Termine: Die Aufstellung unterscheidet die vier Antworten jetzt auch in der Form — voll, halb, leer, durchgestrichen — und bleibt damit auch bei Rot-Grün-Schwäche lesbar.
- Oberfläche: Alle festen Schriftgrößen kommen jetzt aus fünf Stufen (11, 13, 15, 17, 20 px) statt aus über dreißig Einzelwerten; Fließtext, Tabellen, Formulare und Buttons stehen bei 15 px statt 13 px. Die Schrift-Einstellung der Sidebar skaliert sie unverändert mit.
- Profilseite: Das Profilbild im Kopf ist jetzt 160 px groß statt 56 px; Name und Gruppen stehen an seiner Unterkante.
- Artikel: Eingebettete Bilder sind als Voransicht immer gleich breit; sehr hohe Bilder werden ab 320 px Höhe unten abgeschnitten. Der Text umfließt sie bis hinunter zu 480 px Bildschirmbreite, erst darunter stehen sie für sich.
- Artikel: Eine Überschrift der zweiten und dritten Ebene beginnt unter dem letzten Bild davor, sodass jedes Bild in seinem Kapitel bleibt.

### Behoben

- Lesbarkeit: Zeitstempel, Datumszeilen und der Versionseintrag standen bei 2,5:1 und 1,9:1 Kontrast; sie liegen jetzt wie die Grautöne im Dunkelmodus und die Symbole der Kopfleiste über der AA-Grenze. Der Versionseintrag hebt sich beim Überfahren durch Unterstreichung statt durch Deckkraft ab.
- Artikel: Linien unter Überschriften und hervorgehobene Kästen enden vor einem Bild am rechten Rand, statt darunter durchzulaufen.

### Entfernt

- Die Abhängigkeit django-filter: Keine Liste filtert mehr über ein `FilterSet`.

## v1.2.3 — 2026-10-31

### Hinzugefügt

- Forum: ein 🙂-Knopf neben dem Nachrichtenfeld öffnet eine Emoji-Auswahl und fügt an der
  Cursorposition ein — auch am PC, dessen Tastatur keine Emojis anbietet. Der Reaktions-Picker
  klappt über „…“ dieselbe Auswahl auf; das Freitextfeld darin entfällt.

## v1.2.2 — 2026-10-30

### Hinzugefügt

- Im eigenen Profil kann sich jedes Mitglied über das × an einem Lied selbst als Solist oder
  Dirigent austragen, wer das Repertoire bearbeiten darf auch andere Mitglieder. Die Rückfrage kommt
  einmal je Seitenaufruf, das Lied verschwindet ohne Neuladen. Eintragen bleibt der Bearbeiten-Seite des Lieds vorbehalten.

### Geändert

- Eine Datei, die für ein Lied abgelegt wird, landet unter ihrem eigenen Namen und ohne Rolle im
  Lied-Ordner — das Portal erkennt keine Rolle mehr an Endung oder Namenspräfix und benennt nichts
  um. Die Rollen vergibt die Karte „Medien“ der Bearbeiten-Seite.
- Die Liedseite hat nur noch eine Ablagefläche, die in der Karte „Medien“; die ganze Seite und das
  Upload-Symbol nehmen dort keine Dateien mehr an.
- Karte „Medien“ der Liedseite: jede Datei hat eine kleine Vorschau, jede Audio- und Videodatei
  einen Play-Knopf — auch ohne Rolle; ein Video spielt mit Bild in einem Dialog. Die Dateien ohne Rolle stehen abgesetzt unter „Weitere Dateien im
  Lied-Ordner“.
- Die Karte „Adresse“ der Mitgliedsseite zeigt keine Koordinaten mehr.

### Behoben

- Eine zweite PDF- oder MP3-Datei für ein Lied wurde zur neuen Fassung der vorhandenen, statt als
  eigene Datei im Lied-Ordner zu liegen.
- Wird ein Lied umbenannt, folgen der Ordner unter Backstage/Repertoire und die Dateinamen mit
  Rolle wieder dem neuen Titel.

## v1.2.1 — 2026-10-28

### Hinzugefügt

- In Artikeln und Forumsnachrichten verlinkt `[[Ordner:18|Name]]` auf einen Ordner im
  Dateibrowser; ohne `|Name` zeigt der Link den Ordnernamen.

## v1.2.0 — 2026-10-28

### Geändert

- Die Rolle einer Lied-Datei steht nur noch in der Rollenzeile; die vier bisherigen Dateifelder
  am Lied sind entfallen. Dateien, die nur dort hinterlegt waren, trägt die Migration als
  Rollenzeile nach, sodass sie auf der Liedseite sichtbar bleiben.
- Dateien lassen sich nur noch auf Seiten ablegen, die ein Ziel nennen: ein Ordner mit
  Schreibrecht, ein Artikel mit Schreibrecht, ein Forum, ein Lied (mit dem Recht, es zu ändern)
  und das eigene Profil. Alle anderen Seiten haben weder Ablegefläche noch Upload-Symbol; an die
  oberste Ebene kommt nur noch ein Webmaster auf der Wurzelseite des Dateibrowsers.
- In der Liederliste ist für alle, die Lieder ändern dürfen, jede Zeile eine Ablagefläche für ihren
  Titel (nicht auf Touch-Geräten). Die Liedseite zeigt in der Karte „Medien“ alle Dateien des
  Lied-Ordners, die mit Rolle zuerst, und ein Bild auf der eigenen Profilseite wird nach einer
  Rückfrage das Profilbild.
- Eine Lied-Datei trägt höchstens eine Rolle; wer ihr eine andere gibt, macht die bisherige frei.
- Die Erklärungen zu den Rechten sprechen nicht mehr von „dieser Seite“, weil sie auch in der Karte
  „Meine Rechte“ des Profils erscheinen, und beschreiben wieder den aktuellen Stand, etwa beim
  Hochladen auf oberster Ebene, bei Lied-Dateien und bei Artikel-Einschränkungen.

### Hinzugefügt

- Die Bearbeiten-Seite eines Liedes hat eine eigene Karte „Medien“: Neue Dateien landen dort ohne
  Rolle, die Rollen werden als Chips von Datei zu Datei gezogen oder angetippt, und Dateien lassen
  sich dort umbenennen und löschen.
- Das Ende eines Termins hat wie der Beginn ein Datum und eine optionale Uhrzeit: Ein Termin über
  mehrere Tage braucht keine Uhrzeit, und eine Endzeit ohne Datum gilt für den Tag des Beginns.
  Die Terminseite zeigt bei mehrtägigen Terminen das Enddatum.
- Der Artikel-Editor hat eine kleine Ablagefläche: Hochgeladene Dateien landen in den
  Wiki-Anhängen und erscheinen als Verweis an der Schreibmarke.

### Behoben

- Beim Ziehen einer Datei über einen Unterordner im Dateibrowser verdeckt der Hinweis „Dateien
  ablegen“ nicht mehr, wohin die Datei geht.
- Die Löschrückfragen (Termin, Ort, Lied, Sicherung) sind im dunklen Thema nicht mehr weiß.
- Der iCal-Feed gibt ganztägige Termine als ganze Tage aus; ein mehrtägiger Termin verlor dort
  bisher seinen letzten Tag.

### Entfernt

- Das Bearbeiten-Formular eines Liedes hat keine eigenen Datei-Felder mehr: Hochgeladen wird auf
  der Liedseite, wo die Datei gleich im Lied-Ordner landet. Ein entpacktes Archiv ordnet seine
  Dateien keinem Lied mehr zu.

## v1.1.0 — 2026-10-26

### Geändert

- Die Dateien eines Liedes liegen in einem eigenen Ordner unter „Repertoire“ und heißen dort
  `<Titel> – <Rolle>.<ext>`; die bisherigen Sammelordner bleiben als leerer Altbestand stehen.
- Ein Upload auf der Liedseite legt die Datei direkt in den Lied-Ordner und erkennt die Rolle an
  der Endung. Der Ordner lässt sich im Dateibrowser nicht umbenennen, verschieben oder löschen;
  er folgt dem Liedtitel.

### Hinzugefügt

- Die neue Rolle „Liedtext“ nimmt ein OpenDocument-Dokument (.odt) auf; sie erscheint auf der
  Liedseite und als eigene Spalte in der Liederliste.

## v1.0.12 — 2026-10-25

### Hinzugefügt

- Die Einstellung `TELEFON_LANDESVORWAHL` (Standard `+49`) bestimmt, mit welcher Landesvorwahl
  Nummern gespeichert werden, die mit 0 beginnen. Das Kommando
  `manage.py telefonnummern_normalisieren` zieht die bereits gespeicherten Nummern nach und
  zeigt mit `--dry-run` vorab, was es ändern würde.
- Zwei neue Hilfe-Artikel zur Sicherung: „Hilfe:Sicherung“ führt mit Bildschirmfotos Schritt
  für Schritt durch Einrichten und Wiederherstellen, ganz im Browser und ohne Kommandozeile;
  „Hilfe:Sicherung im Detail“ sammelt für Server-Betreuer, was gesichert wird, die Befehle,
  Ports und Relay, den Klon und das Nachsehen ohne neue Installation. Die Seite „Sicherung“
  verweist mit einem Hilfe-Icon oben rechts auf den ersten; bestehende Installationen holen
  beide mit `manage.py hilfe_anlegen` nach.
- Die Ersteinrichtung kann aus einer Sicherung auch einen Klon erstellen, der neben dem
  Original läuft. Er bekommt eine neue Syncthing-Identität ohne Freigaben, keinen Mailversand,
  keine XMPP-Brücke, die Adresse, unter der er eingerichtet wurde, und „Klon“ vor dem
  Vereinsnamen.
- Hilfe-Artikel zu den Admin-Seiten Aufgaben, Gruppen, Änderungsprotokoll und Konfiguration.
  Alle fünf Seiten des Admin-Menüs verweisen jetzt mit dem Hilfe-Icon oben rechts auf ihren
  Artikel; bestehende Installationen holen die neuen mit `manage.py hilfe_anlegen` nach, die
  erweiterte Übersicht „Hilfe“ mit `--force`.

### Geändert

- Telefon- und Faxnummern werden beim Speichern in die internationale Schreibweise gebracht,
  also mit Landesvorwahl und einheitlich getrennt („+49 69 1234567“). Eine Eingabe, aus der sich
  keine Nummer lesen lässt, meldet das Formular jetzt am Feld, statt sie stillschweigend
  abzulegen.
- Die Seiten „Sicherung“ und „Wiederherstellen“ nennen zuerst den Weg über die Syncthing-App;
  die Befehle für podman und das Speicherseiten-Skript stehen zugeklappt darunter.
- Die Admin-Seiten zeigen weder Hochladen-Symbol noch Ablagefläche für Dateien.

### Behoben

- Die Seite „Sicherung“ nennt die Einstellung jetzt wie Syncthing selbst „Stufenweise
  Dateiversionierung“ statt „Gestaffelte“.
- XMPP-Brücke: Nach einem Neustart der Datenbank (oder wenn sie eine ruhende Verbindung trennt)
  blieb der Bot bei „Server has gone away“ hängen; Forenbeiträge und Reaktionen erreichten die
  Chat-Räume erst nach einem Neustart des Containers wieder. Er baut die Verbindung jetzt selbst
  neu auf.

## v1.0.11 — 2026-10-18

### Hinzugefügt

- Das Datenverzeichnis ist jetzt allein das ganze Backup: einmal am Tag (Einstellung
  `SICHERUNG_STUNDEN`) legt das Portal die Datenbank als startbare SQLite-Kopie unter
  `sicherung/` ab. Ein mitlaufendes Syncthing spiegelt das Verzeichnis auf angenommene
  Speichergeräte, wahlweise verschlüsselt; `sicherung-speicherseite.sh` richtet ein solches
  Gerät mit einem Befehl ein.
- Die Seite „Sicherung“ (Admin, nur für Superuser) zeigt die letzte Datenbank-Sicherung und die
  Speichergeräte samt Verbindung und Abgleich. Wartende Geräte lassen sich dort mit einem Klick
  annehmen, wahlweise verschlüsselt, oder wieder entfernen.
- Eine neue Installation lässt sich in der Ersteinrichtung aus einer solchen Sicherung
  wiederherstellen, auch auf MariaDB: Speichergerät wählen, Empfang abwarten, „Wiederherstellen
  und neu starten“. Das Gerät sichert danach ohne Zutun vom neuen Server weiter;
  `sicherung-speicherseite.sh --freigeben` gibt ihm die Sicherung frei.

### Geändert

- Die Betriebsanleitung heißt jetzt `INSTALL.md`; `README.md` stellt CantorHub mit Screenshots
  und dem Ein-Befehl-Start vor. Neu dokumentiert ist, dass die Ersteinrichtung über `https://`
  oder `localhost` laufen muss, weil der Browser über `http://` mit bloßer IP-Adresse das
  Anmelde-Cookie verwirft.
- Zu jedem Versions-Tag legt der Workflow nach dem Abbild auch das GitHub-Release an, mit dem
  Changelog-Abschnitt als Text; Vorabversionen sind als solche markiert.

### Behoben

- Die Vorschau im Artikel-Editor sieht jetzt aus wie die Artikelseite (Überschriften, Listen,
  Zitate, Bilder, Schriftgröße).
- Hilfetexte unter Formularfeldern stehen in einer eigenen Zeile, statt das folgende Feld zu
  verschieben — sichtbar war das in der Karte „Portal“ der Ersteinrichtung.

## v1.0.10 — 2026-10-17

### Hinzugefügt

- Die Seitenleiste hat unter „Einstellungen“ einen Eintrag „Hilfe“, der zur Übersicht der
  Hilfe-Artikel führt.
- Der Artikel-Editor hat einen Umschalter „Bearbeiten | Vorschau“; die Vorschau zeigt den
  ungespeicherten Text so, wie ihn die Artikelseite darstellen würde.

### Geändert

- Abbilder entstehen bei jedem Versions-Tag auf GitHub und liegen als `ghcr.io/hgruber/cantorhub`
  für amd64 und arm64 (Raspberry Pi) in der Registry; vor der Veröffentlichung laufen die Tests im
  Abbild. Der Server zieht neue Fassungen mit `podman pull`, der Bau per `post-receive` auf dem
  Server entfällt.
- Ein neues Bot-Passwort setzt das Portal beim Speichern der Konfiguration auch in ejabberd; beim
  Eintragen erklärt ein Hinweis das. Der Chat-Bot meldet sich nach geänderten Zugangsdaten binnen
  etwa anderthalb Minuten neu an, wartet nach Anmeldefehlern, statt aufzugeben, und startet auch,
  wenn XMPP erst nach dem Containerstart eingerichtet wird.
- Einen geänderten SMTP-Zugang prüfen Konfigurationsseite und Ersteinrichtung vor dem Speichern
  durch eine Anmeldung am Server; scheitert sie, bleibt alles beim Alten und die Seite nennt den
  Grund. STARTTLS und SSL zugleich lehnt die Konfigurationsseite ab, weil damit jeder Versand
  scheiterte.

### Behoben

- Dialoge wie der Ort auf der Karte sind im dunklen Design lesbar; sie blieben weiß, während die
  Schrift hell wurde.

### Sicherheit

- Django auf 6.0.8 und Pillow auf 12.3.0 angehoben; beide Versionen schließen bekannte Lücken,
  unter anderem beim Datei-Upload und beim Öffnen präparierter Bilddateien.

## v1.0.9 — 2026-10-16

### Hinzugefügt

- Neuer Hilfe-Artikel „Hilfe:Betrieb und Kosten“ für den Vorstand: was ein eigener Server
  braucht und drei durchgerechnete Wege (zu Hause, kleiner Mietserver, Mietserver mit Reserve)
  für bis zu 100 Personen. Bestehende Installationen holen ihn mit `manage.py hilfe_anlegen` nach.
- Hilfe: Jede Seite „Hilfe:…“ verlinkt oben und unten die vorherige und die folgende Seite sowie
  die Übersicht.
- `manage.py hilfe_anlegen --force` bringt vorhandene Hilfe-Artikel und -Bilder auf den
  mitgelieferten Stand, als neue Version bzw. Fassung; die bisherigen bleiben in der Geschichte.

### Geändert

- Artikel: Die Fußzeile zeigt den Vereinsnamen ohne angehängtes Ausrufezeichen.
- Hilfe: „Erste Schritte“ beginnt nach der Anmeldung; wie man ein neues Passwort anfordert,
  steht jetzt unter „Mein Profil“, ebenso genauer, wann das Kästchen gegen die Übertragung ins
  Telefon-Adressbuch erscheint.
- Hilfe: Bei Rückfragen verweisen die Artikel aufs Forum statt auf den Vorstand. Für Ordnerrechte
  und das Freischalten von Diensten nennen sie wie die Seite „Passwort zurücksetzen“ den Webmaster
  bzw. einen Administrator.
- Ersteinrichtung: Die Startseite „Aktuell“ darf nur noch der Webmaster bearbeiten; die Gruppen
  „Kassenprüfer“, „Gründer“, „kein Bild“ und „DSGVO“ werden nicht mehr vorab angelegt.
- Startseite: Fehlt `/data/startseite` beim Containerstart, legt `start.sh` dort eine Kopie der
  mitgelieferten Demo-Seite an, deren Dateien man direkt mit eigenen überschreibt. Ein
  vorhandener Ordner bleibt unberührt.
- Konfiguration: Pflichtfelder tragen hinter ihrem Schlüssel einen Stern.

## v1.0.8 — 2026-10-15

### Hinzugefügt

- Hilfe: Eine neue Installation bringt Hilfe-Artikel für Einsteiger mit — Übersicht „Hilfe“,
  erste Schritte, Profil, Termine, Forum, Repertoire, Mitglieder, Dateien, Artikel schreiben und
  bebilderte Anleitungen für Termine, Kalender-Abo, Kontakte und Chat (Conversations, Monal) auf
  dem Telefon. Bestehende Installationen holen sie mit `manage.py hilfe_anlegen` nach, ohne
  Vorhandenes zu überschreiben.
- Artikel: Platzhalter wie `{VEREINS_URL}`, `{CALDAV_URL}`, `{BENUTZERNAME}` oder
  `{XMPP_ADRESSE}` zeigen beim Lesen den passenden Wert der Installation bzw. des Lesers; die
  Liste steht in „Hilfe:Wiki“. Links dürfen auch auf `webcal://` zeigen.
- Ersteinrichtung: Neutrale Ersatzbilder für Mitglieder ohne Foto und den Chat-Bot sowie
  sichtbare Spalten für Mitgliederliste und Repertoire.

### Geändert

- Startseite: Die mitgelieferte Startseite ist eine neutrale Vorlage ohne Foto, mit dem CantorHub-Logo und
  Texten aus der Konfiguration und dunkler Darstellung nach Systemeinstellung. Administratoren
  sehen darauf einen Hinweis, wie sie Texte einstellen oder eine eigene Seite hinterlegen.
- Portal: Das mitgelieferte Logo ist das blaue CantorHub-Siegel; ein eigenes Logo unter
  `/data/startseite/statisch/logo.svg` ersetzt es auf Login, Sidebar, Fehlerseiten und als
  Favicon.
- Konfiguration: Die vorgegebene Akzentfarbe (`BRAND_FARBE`) für neue Installationen ist ein
  Blau (`#2b6cb0`); bestehende Installationen behalten ihren Wert.
- Termine und Mitgliederliste: Die Hinweiskästen „Termine aufs Telefon“, „Kalender abonnieren“
  und „Kontakte aufs Telefon“ sind entfallen; ihre Anleitungen stehen jetzt in der Hilfe.
- Portal: Mail-Logo, PDF-Briefkopf, App-Symbole und das Web-App-Manifest kommen aus der
  Konfiguration und aus `/data/startseite/statisch/brand/`; mitgeliefert wird das CantorHub-Siegel.
- Konfiguration: Neue Installationen starten mit neutralen Vorgaben (Name „CantorHub“,
  `example.org`-Absender, Kartenmitte Deutschland); die Angaben zu Hoster und
  Datenschutzbehörde sind leer und werden in der Konfiguration angemahnt. Die eigene Aufnahme
  eines Titels heißt nach `FILE_PREFIX` („<Präfix> Aufnahme“).

### Entfernt

- Startseite: Chorfotos, Wortmarken und `main.css` sind nicht mehr Teil des Images; die eigene
  Seite einer Installation bringt sie unter `/data/startseite/` mit.
- Portal: Die Chor-PNGs (Mail-Logo, Briefkopf, App-Symbole) und das statische `manifest.json`
  sind nicht mehr Teil des Images.

### Behoben

- Artikel: Fett und kursiv (`'''…'''`, `''…''`) werden wieder dargestellt, auch mehrfach in
  einer Zeile; nummerierte Listen mit Hervorhebungen zerfallen nicht mehr.
- Artikel: Kästen (`@`) und graue Hinweise (`%`) stehen an ihrer Stelle im Text und zeigen
  Links und Hervorhebungen.
- Termin: Anwesenheiten lassen sich auf Telefon und Tablet verschieben — durch Antippen oder
  nach kurzem Halten durch Ziehen.
- Mitgliedsprofil: Leere Angaben erscheinen nicht mehr als „None“, ein fehlendes Profilbild
  zeigt ein Symbol statt eines kaputten Bildes.
- Ersteinrichtung: Auf SQLite bricht sie nicht mehr mit „database is locked“ ab.

## v1.0.7 — 2026-10-14

### Hinzugefügt

- Forenliste: Die Spalte „Bild“ zeigt das Forenbild als rundes Icon vor dem Thema. Sie ist
  standardmäßig ausgeblendet und lässt sich über die Spaltenwahl einschalten.
- Forum bearbeiten: Der Seitenkopf zeigt das Forenbild statt des allgemeinen Symbols.
- Forum: Die Kopfzeile zeigt vor dem Thema das Forenbild statt der Sprechblase.
- Startseite: Eine eigene Startseite unter `/data/startseite/` ersetzt die mitgelieferte Datei
  für Datei; Bilder und CSS daraus erscheinen unter `/startseite/`. Änderungen wirken ohne
  Neustart.

### Geändert

- Container: Das Portal ist nach dem Start erreichbar, ohne auf den XMPP-Abgleich zu warten; der
  läuft samt Bot im Hintergrund.
- Container: XMPP-Bot und Versand der Auftrittserinnerungen starten nach einem Absturz nach
  30 Sekunden neu.

### Behoben

- Termin- und Ortsseite: Die Karte zeigt den Ort wieder mit Marker, jetzt mit dem Orts-Pin der
  Übersichtskarte; vorher fehlte das Markerbild im Container.
- Forum: Beiträge, die geschrieben werden, während der XMPP-Bot neu startet, erreichen den
  XMPP-Raum nachträglich, statt verloren zu gehen.
- Forum: Reaktionen, die in einem XMPP-Client im Forenraum gesetzt werden, kommen im Forum an,
  auch auf Beiträge, die aus dem Portal weitergeleitet wurden.

## v1.0.6 — 2026-10-13

### Hinzugefügt

- Ersteinrichtung: Startet das Abbild auf einer leeren Datenbank, führt jeder Seitenaufruf auf
  „/einrichtung/“; wer sie zuerst abschließt, wird Administrator. Dort entstehen das erste Konto,
  die aus dem Aufruf vorbelegte Portaladresse, der Absender und auf Wunsch der SMTP-Zugang, dazu
  Gruppen, Standardordner und das Vorstand-Recht.
- Container: `podman run --rm -p 8000:8000 cantorhub` startet ohne Volume und ohne
  Datenbankangabe eine Demo, die beim Beenden verschwindet. nginx reicht dafür den Host samt Port an Django
  weiter.
- Ersteinrichtung: Sie legt die Startseite „Aktuell“ an und auf Wunsch Beispieldaten — einige
  Volkslieder, wöchentliche Proben, ein Konzert mit Ablauf und das Forum „Allgemeines“.
- Konfiguration: Erinnerungsmail der Auftritts-Liste und Startseitentexte haben Mustertexte, die
  eine neue Installation vorbelegen.

### Geändert

- Seitenleiste: Die Version steht für alle unten in der Leiste. Als Link auf die Änderungsseite
  erscheint sie mit dem Recht „Mitglieder › Berechtigungen“ oder „Dateien › Berechtigungen“; beide
  geben jetzt auch die Seite selbst frei.

### Entfernt

- Der einmalige Import aus dem Altportal ist ausgebaut; seine Migration bleibt als leerer
  Platzhalter in der Kette.

### Behoben

- CardDAV/CalDAV: DAVx⁵ ab Version 4.5 lässt sich wieder einrichten; es scheiterte an den
  komprimierten Antworten des Portals („Gzip file name not supported“).

## v1.0.5 — 2026-10-13

### Hinzugefügt

- Termine: Ein Termin kann Dateien tragen; sie stehen auf der Terminseite in der Karte „Dateien“.
  Wer Termine bearbeiten darf, legt sie dort direkt ab und kann sie wieder vom Termin lösen.
  Abgelegt wird in „Backstage/Termin-Anhänge“, mit dem Termindatum vorn im Dateinamen.

### Geändert

- Dateien: Die Standardordner („Backstage“ mit seinen Unterordnern, „Verein“, „Vorstand“,
  „Mitgliedsanträge“) lassen sich im Portal nicht mehr umbenennen, verschieben oder löschen.
- Dateien: Webmaster können Dateien und Ordner nach „Backstage“ verschieben, kopieren und
  verknüpfen.
- Hochladen: Eine Ablagefläche gibt es nur noch, wo die Datei einen Zielordner hat; auf oberster
  Ebene laden nur Webmaster hoch. Das Profil hat nur noch die Fläche des Profilbilds.
- Hochladen: Profilbild, Forenbild und Titel-Dateien liegen sofort in ihrem Ordner; ersetzt wird
  die bisherige Datei erst mit „Speichern“.
- Hochladen: Die Ablagefläche eines Felds lässt sich antippen und nimmt auch ein zweites Bild an;
  Profil- und Forenbild öffnen auf dem Handy Galerie oder Kamera. Das Hochladen-Symbol erscheint
  überall dort, wo eine Ablagefläche ist.
- Betrieb: Änderungen am Datenbankschema kommen als Migrationen mit dem Abbild und werden beim
  Start des Containers angewendet. Der Migrationspfad `MIGRATE=1` ist entfernt.
- Datenschutzerklärung: Unter „Verantwortliche“ stehen alle Mitglieder der Gruppe „Vorstand“,
  auch solche ohne Portalzugang.
- Repertoire: Das Feld „Konzert“ im Filter zeigt ohne Auswahl „Alle Titel“ statt „Alle Termine“.

### Behoben

- CalDAV: der Kalender übernimmt auf den Geräten die Portalfarbe `BRAND_FARBE`. Die Farbe stand
  bisher in einem XML-Namensraum, den kein Client liest.
- Profil: Ein Profilbild landet immer in „Backstage/Profilbilder“, schon beim Hochladen. Fehlte
  der Ordner, lag es bisher im Wurzelordner; jetzt legt das Portal ihn neu an.
- Mail: Antwortet der Mailserver nicht, bricht der Versand nach 10 Sekunden mit einem Fehler ab.
  Bisher hing die Seite, bis sie mit einem Serverfehler abbrach.

## v1.0.4 — 2026-10-11

### Geändert

- Repertoire: Eine hochgeladene Datei wird abgelehnt, wenn ihr Dateityp nicht ins Repertoire
  gehört oder sich keinem Titel zuordnen lässt — auf der Liste muss der Dateiname einem Titel
  entsprechen. Bisher landete sie ohne Zuordnung in „Backstage/Repertoire“.
- Dateien: „Backstage“ und seine Unterordner stehen in keiner Zielauswahl mehr, weder im
  Ordnerbrowser noch im Datei-Menü eines Artikels; Verschieben, Referenz und Kopieren dorthin
  lehnt der Server ab, auch per Drag & Drop.
- Migration vom Altportal: Den Artikel „Aktuell“ dürfen nur Webmaster, Vorstand und
  KonzertOrga bearbeiten; lesen dürfen ihn weiterhin alle.
- Artikel: Eingebettete Medien haben nur noch eine Steuerung. Ein Video spielt in seiner
  Leiste im Text, ohne dass unten der Player aufgeht; eine Audiodatei erscheint wie jede andere
  Datei mit Noten-Symbol, Dateiname und Download-Knopf, ein Klick aufs Symbol öffnet den Player
  unten.

## v1.0.3 — 2026-10-11

### Geändert

- Migration vom Altportal: Sie legt zusätzlich den Ordner „Organisation Chor/Audio & Video
  Mitschnitte“ an, lässt die Foren „Sopran“ und „Tenor“ aktiv und ersetzt das archivierte
  „Chorgespräch“ (jetzt „Chorgespräch alt“) durch ein neues. Die Foren bekommen dabei ihre
  Kategorien A–D.
- Ordnerrechte: Eine Einschränkung auf Lesen, Schreiben oder Löschen gilt auch für alle
  Unterordner ohne eigene Einschränkung und wirkt dort sofort, wenn sie geändert wird. Eine
  eigene Einschränkung im Unterordner ersetzt die geerbte; im Rechte-Editor heißt die Option
  ohne Einschränkung jetzt „Wie im übergeordneten Ordner“.

### Behoben

- Ordnerrechte: Wer nur das Schreiben oder nur das Löschen auf Gruppen einschränkte, sperrte den
  Ordner für alle zum Lesen. Dateien auf der obersten Ebene konnte jeder löschen, und in einen
  Ordner, den man nicht sehen darf, ließ sich trotzdem hochladen.

## v1.0.2 — 2026-10-11

### Hinzugefügt

- Foren: Ein Forum kann beim Anlegen oder Bearbeiten eine Kategorie bekommen. Die Forenliste
  zeigt sie als erste, sortierbare Spalte, sobald eines der angezeigten Foren eine hat.
  Sind alle Kategorien höchstens drei Zeichen lang, heißt die Spalte „Kat“; aufsteigend
  sortiert stehen Foren ohne Kategorie am Ende.
- Forenliste: Die angezeigten Spalten lassen sich wie in Mitgliederliste und Repertoire je
  Mitglied auswählen.

### Geändert

- Anmeldeseite: Der Vereinsname steht in der Begrüßung in einer eigenen Zeile und wird nicht
  mehr umbrochen.
- Auftritts-Mailingliste: Statt von „Erinnerungen“ ist auf Startseite, Anmeldeseiten, in den
  E-Mails, im Betreff und in der Datenschutzerklärung von „Informationen“ die Rede. Unverändert
  gebliebene Konfigurationstexte werden beim nächsten Start angepasst.
- Forenliste: Die Spalte „Zugriff“ heißt jetzt „Letzter Beitrag“.
- Startseite: Der Link zur Auftritts-Mailingliste steht nur noch unter „Konzerte“; die Karte
  „Auftritts-Informationen“ im Kontaktbereich entfällt.
- Passwort zurücksetzen: Die E-Mail spricht vom „Benutzernamen“ statt vom „Benutzer“; ein
  unverändert gebliebener Konfigurationstext wird beim nächsten Start angepasst.
- Datenschutzerklärung: Neben den aktiven Mitgliedern sind jetzt auch der Chorleiter und
  die Bandmitglieder als Personen mit Portalzugang genannt, die Profile einsehen und Adressbuch
  und Kalender abgleichen können.
- Datenbestätigung: Die Satzung wird nicht mehr abgefragt, und Mail und Formular sagen jetzt,
  dass man sich nach der Bestätigung im Mitgliederportal anmelden kann; eine unverändert
  gebliebene Aufforderungsmail wird beim nächsten Start angepasst. Auch Fehlerseiten und Hinweise sprechen vom „Mitgliederportal“
  statt vom „internen Bereich“.
- Terminliste: Auch ein Termin mit der eigenen Antwort „Eventuell“ blinkt jetzt, genau wie
  einer ohne Antwort — der Terminname und das eigene Kästchen der Aufstellung.

## v1.0.1 — 2026-10-11

### Hinzugefügt

- Artikel: Hochladen gibt es in der Ansicht nur mit Schreibrecht. Eine hochgeladene Datei kommt
  als `[[Datei:…]]` an den Anfang des Artikels, in der Ansicht als neue Version, im Editor nur
  ins Textfeld.
- Artikel: Ein Klick auf ein eingebettetes Vorschaubild öffnet ein Menü zum Herunterladen und
  Anzeigen, mit Schreibrecht außerdem zum Sprung in den Ordner, zum Anlegen einer Referenz und
  zum Löschen der Datei samt Verweis.
- Mitgliederliste: Der Filter besteht aus beliebig vielen Bedingungen, jede mit eigenem
  „und"/„oder" und mit „ist in"/„ist nicht in" — damit ist etwa „in Gruppe A und in Gruppe B und
  nicht in Gruppe C" möglich, und eine Verneinung schließt die Person aus, nicht bloß eine ihrer
  Zugehörigkeiten. Die Titelleiste zeigt die Kette als Satz, mit dem Verknüpfungswort zwischen den
  Chips und Klammern, wo das „und" stärker bindet. Ein gemerkter Filter aus der Zeit davor wird
  weiterhin gelesen.
- Mitgliederliste: Jedes Kriterium der Liste ist filterbar — Name, Stimme, E-Mail, XMPP,
  Geburtstag, letzte Anmeldung, Eintritt, Anschrift, Telefon, Fax, Zugang, Gruppen sowie Zusage.
  Textfelder kennen „enthält", „enthält nicht", „beginnt mit", „endet mit" und „ist"; die Zusage
  wird über Termin und Antwort bestimmt. Die Titelleiste zeigt jede Bedingung als Satz („ist in
  Gruppe Vorstand", „hat geantwortet zu Konzert am 06.06.27").
- Mitgliederliste: Was ein Mitglied verbergen kann (E-Mail, Telefon, Anschrift, Geburtstag) und
  der Zugangsschalter sind nur mit „Mitglieder bearbeiten" filterbar. Der Filter greift, bevor die
  Tabelle verborgene Angaben ausblendet — ein Kriterium darauf hätte den Wert über die
  Trefferzahl verraten.
- Gruppen: Ein Klick auf eine Berechtigung öffnet eine Hilfe, die alle Stellen im Portal
  beschreibt, an denen das Recht wirkt, und nennt, wo ein zweites Recht nötig ist. Darunter stehen
  die Personen mit diesem Recht, nach der Gruppe, über die sie es haben, direkt oder als Admin.
- Profil: Die Karte „Meine Rechte“ im eigenen Profil listet die eigenen Rechte. Ein Klick öffnet
  dieselbe Hilfe wie auf der Gruppen-Seite, statt aller Inhaber steht dort, worüber man das Recht hat.

### Geändert

- Seitenleiste: Der Schalter „Benachrichtigungen“ unter Einstellungen entfällt; alle Mitglieder
  bekommen die Benachrichtigungen jetzt immer.
- Anmeldung: Das Feld heißt „Benutzername“ statt „Username“.
- Rundmail an Mitglieder: Unter der Signatur der Gruppe steht jetzt „Gesendet von" mit dem Namen
  der Person, die die E-Mail abgeschickt hat. Das Formular zeigt die Zeile schon vor dem Versand.
- Repertoire: Der Filter ist derselbe Baukasten wie in der Mitgliederliste — beliebig viele
  Bedingungen mit „und"/„oder", etwa „Hymne und A cappella und nicht Aufnahme"; das Konzert bleibt
  ein festes Feld darunter, die Ablauf-Ansicht filtert nicht mehr. Ein gemerkter Filter aus der
  Zeit davor wird weiterhin gelesen.
- Filter: Ja/Nein-Kriterien ohne Wert (etwa Hymne, Aufnahme, Zugang) stehen als feste Schalter
  mit drei Stellungen (ausschließen, egal, einschließen) unter den Bedingungen und gelten für alle.
  Tempo, Tonart und Zusage tragen den Schalter neben ihrem Wert, Mehrfachauswahlen wählen „ist in"
  oder „ist nicht in"; Feld- und Operatorauswahl stehen kompakt in einer Zeile.
- Seitenleiste: Unter „Einstellungen“ heißt „Profil bearbeiten“ jetzt „Mein Profil“ und öffnet das
  eigene Profil; der Stift rechts daneben führt direkt zur Bearbeitung.
- Konfiguration: Die Karten stehen linksbündig wie auf den übrigen Seiten, statt auf breiten
  Bildschirmen mittig zu stehen.
- Dateien: Ein Ordner enthält jeden Namen nur einmal. Landet eine Datei auf einem vergebenen
  Namen, wird sie Fassung der vorhandenen: beim Hochladen und Kopieren ohne Rückfrage, beim
  Verschieben, Verknüpfen und Umbenennen nach einer Rückfrage, die bei einer jüngeren Datei am
  Ziel auch nach dem Datum fragt.
- Dateien: Ein Inhalt, der am Ziel schon als Fassung vorliegt, wird nicht noch einmal abgelegt;
  Hochladen und Kopieren melden das, Verschieben bietet an, die Datei hier zu löschen.
  „Version wiederherstellen“ tauscht nur noch die vordere Fassung und lässt den Namen stehen.
- Dateien: Die Fassungen einer Datei sind nach „Geändert“ sortiert, vorne steht die jüngste. Von
  identischen Fassungen bleibt nur die älteste in der Historie. „Version wiederherstellen“ gibt
  der Fassung das Datum von jetzt, „Hochgeladen“ bleibt unverändert.
- Ordner: Einen Unterordner gleichen Namens gibt es nur einmal — Anlegen, Umbenennen und
  Verschieben auf einen vergebenen Namen werden abgelehnt.

### Behoben

- Ordner: Ein Ordner lässt sich nicht mehr in sich selbst oder einen seiner Unterordner
  verschieben; der Zweig verschwand dabei aus dem Ordnerbaum.
- Profilbild, Forenbild, Titel-Dateien und Antrags-PDFs legten bei gleichem Namen eine zweite
  Datei neben die vorhandene; die neue wird jetzt deren Fassung, und der Verweis zeigt auf sie.

## v1.0.0 — 2026-10-05

### Hinzugefügt

- Dateien: Die Migration legt die Ordner „Organisation Chor“, „Organisation Konzerte“ und
  „Verein“ mit ihren Unterordnern an; „Verein/Vorstand“ sieht nur der Vorstand.
- Dateien: Ein Upload, der in der obersten Ebene landet, zeigt in der Upload-Karte den Hinweis,
  ihn in einen Ordner zu verschieben.
- Foren: „Forum deaktivieren“ auf der Bearbeitungsseite archiviert ein Forum (Recht „Forum
  bearbeiten“).
- Datenschutz-Bestätigung: Konten mit Portalzugang ohne Tag „Mitglied“ bestätigen nach dem Login
  einmalig die Datenschutzerklärung und die Foto-Einwilligung, mit PDF und Quittung. Erledigt ist
  das mit dem Tag „DSGVO“; `datenschutz_zuruecksetzen` fragt erneut.
- Mitgliedsantrag für bestehende Konten: `send_antragslink --user NAME` schickt einem Konto ohne
  Zugang und ohne Tag „Mitglied“ den Link zu einem vorausgefüllten Antragsformular. Benutzername
  und Passwort bleiben, die Aufnahme folgt wie gewohnt über „Mitgliedschaft genehmigen“.

### Geändert

- Migration: neue Ausgangsrechte der Gruppen — Vorstand: Mitglieder anlegen/bearbeiten und
  Termine; Webmaster: Mitglieder löschen sowie Dateien, Artikel und Forum vollständig; Termine:
  Termine; Mitglied: Mitglieder benachrichtigen und Orte. Die Gruppe „Repertoire" heißt jetzt
  „KonzertOrga" und darf Termine, Repertoire und Orte verwalten.
- Migration: Webmaster und KonzertOrga werden mit festen Personen besetzt statt aus den Rechten
  des Altsystems; die Gruppe „Termine" bleibt anfangs leer.
- Dateien: Den Ordner „Eingang“ gibt es nicht mehr; Uploads ohne Zielordner landen in der
  obersten Ebene. Antrags- und Bestätigungs-PDFs liegen in „Verein/Vorstand/Mitgliedsanträge“
  statt in „Mitglieder-Verwaltung“, und die Rundmail bietet Anhänge aus „Verein“ an.
- Migration: Altdateien ohne Zuordnung zu Lied oder Artikel werden nicht mehr importiert;
  übrige Audiodateien landen weiterhin in „Probenmitschnitte“.
- Dateien: „Backstage“ erscheint in der Ordneransicht nur noch für Webmaster; die Dateien darin
  bleiben überall sonst erreichbar.
- Foren: deaktivierte (archivierte) Foren sieht nur noch, wer das neue Recht „Forum: Archiv“
  hat — auch Superuser brauchen es ausdrücklich. Nur dieses Recht erlaubt das Reaktivieren; in
  der Forenliste tragen archivierte Foren ein Archiv-Symbol.
- Navigation: der Versionslink zur Seite „Änderungen" erscheint nur noch mit dem Recht
  „Mitglieder: Berechtigungen"; die Seite selbst ist nur noch damit zugänglich.
- E-Mails: Kopf und Titel jeder Mail zeigen den Vereinsnamen (`VEREINSNAME`) statt des langen
  Namens. Die Standardtexte von `MAIL_EINLADUNG`, `MAIL_MAILINGLISTE_OPTIN` und
  `MAIL_MAILINGLISTE_WILLKOMMEN` setzen `{vereinsname}` statt `{vereinsname_lang}`; unveränderte
  Texte werden beim Start nachgezogen.
- Einladungen: Eine E-Mail-Adresse, zu der es schon ein Konto gibt, wird abgelehnt, im Portal
  wie in `make_invite_url`. Die Meldung nennt den Benutzer und verweist auf `send_antragslink`.
- Datenbestätigung: Die Pflicht-Häkchen tragen ein Sternchen. Wer bestätigt, sagt bei nicht
  mehr aktuellen Daten die sofortige Korrektur nach der Freischaltung zu, und das Quittungs-PDF
  übernimmt diesen Wortlaut. Ein Hinweis erklärt, dass das Foto-Häkchen den gespeicherten Stand zeigt.
- Datenbestätigung: Aufforderungsmail und Formular sagen, dass der Zugang zum internen Bereich bis
  zur Bestätigung gesperrt bleibt. Ein nie geänderter Mailtext `MAIL_BESTAETIGUNG` wird beim Start
  auf den neuen Standard gehoben.
- Datenbestätigung: Das Formular fragt als viertes Pflicht-Häkchen die Kenntnisnahme der
  Beitragsordnung ab, wie es die Aufforderungsmail ankündigt; das Quittungs-PDF führt sie mit auf.
- Datenbestätigung: Ein Link wirkt nur noch bei einem gesperrten Konto mit Tag „Mitglied“; nach dem
  Absenden zeigt er „Bereits bestätigt“, nach „Mitgliedschaft beenden“ ist er ungültig.
  `send_reconfirmation --print-url` sperrt jetzt wie der Mailversand, und Konten ohne Tag werden
  weder angeschrieben noch gesperrt.
- Mitgliedsantrag und Datenbestätigung: Die Beitragsordnung wird nur noch zur Kenntnis genommen,
  nicht mehr anerkannt, im Formular wie im Quittungs-PDF. Die Aufforderungsmail `MAIL_BESTAETIGUNG`
  sagt das ebenso; ein nie geänderter Text wird beim Start auf den neuen Standard gehoben.

### Behoben

- XMPP-Brücke: deaktivierte Foren bleiben außen vor — der Bot tritt ihren Räumen nicht mehr bei,
  übernimmt keine Nachrichten oder Reaktionen daraus und lädt niemanden ein. Wird ein Forum
  deaktiviert, verlässt er dessen Raum beim nächsten Abgleich.

## v1.0.0-rc7 — 2026-10-04

### Hinzugefügt

- Mitglieder: das Tag „kein Bild" kennzeichnet Personen ohne Einwilligung zur Veröffentlichung
  von Fotos. Mitgliedsantrag und Datenschutz-Bestätigung setzen oder entfernen es nach dem
  Foto-Häkchen.
- Mitglied bearbeiten: Konten ohne Tag „Mitglied" (etwa Chorleitung oder Gäste) lassen sich mit
  „Zugang sperren" und „Zugang freischalten" sperren und entsperren, ohne die Mitgliedschaft zu
  berühren. Die Aktion steht nur Superusern und Inhabern des Rechts „Kann
  Mitglieder-Berechtigungen verwalten" zur Verfügung.
- Konfiguration: `FORUM_ANZEIGE_AB` unter „Aufbewahrung & Bereinigung“ legt den Stichtag fest,
  vor dem das Portal Forenbeiträge nirgends anzeigt; gelöscht wird nichts.
- Forum bearbeiten: ein deaktiviertes Forum zeigt statt „Forum deaktivieren“ die Aktion
  „Reaktivieren“, die es wieder für alle Leser sichtbar macht.
- Forenübersicht: deaktivierte Foren erscheinen in etwas hellerer Schrift.

### Geändert

- Mitgliederliste: der Hinweis im Einladungs-Panel nennt den Vorstand statt eines Admins als
  den, der das neue Mitglied freischaltet.
- Mitgliederliste: „manuell anlegen" im Einladungs-Panel steht nur noch Superusern und Inhabern
  des Rechts „Kann Mitglieder-Berechtigungen verwalten" zur Verfügung; die Seite zum manuellen
  Anlegen prüft dasselbe Recht.
- Mitglied bearbeiten: „Ruhend setzen" heißt jetzt „Mitgliedschaft beenden" und entfernt neben
  dem Zugang auch das Tag „Mitglied"; „Zugang freischalten" heißt „Mitgliedschaft wieder
  aufnehmen" und setzt beides wieder. Beide Aktionen stehen nur Superusern und Inhabern des
  Rechts „Kann Mitglieder-Berechtigungen verwalten" zur Verfügung; ein ehemaliges Mitglied sieht
  statt „Mitgliedschaft genehmigen" nur noch „wieder aufnehmen".
- Mitglied bearbeiten und Aufgaben: das Badge „Ruhend" heißt jetzt „Kein Zugang".
- Mitgliederliste: Filter und Spalte „Aktiv" heißen jetzt „Zugang", ihre Tooltips „Zugang
  erlaubt" und „Zugang gesperrt". Die übrigen Spaltenüberschriften stehen auf Deutsch wie auf der
  Profilseite (etwa „Straße", „E-Mail", „Mobil (Privat)").
- Anmeldeseite: Titel und Begrüßung nennen den Vereinsnamen (`VEREINSNAME`) statt des langen
  Chornamens.
- Migration: alle Foren und alle Beiträge des Altportals werden übernommen; Foren ohne Beitrag ab
  dem Stichtag kommen deaktiviert an und sind nur für Inhaber der Forum-Berechtigungsverwaltung
  sichtbar.
- Migration: Absender alter Beiträge und Autoren alter Artikelfassungen ohne eigenes Konto kommen
  als Namensverweis mit nur dem Vornamen, den keine Mitgliederansicht listet.
- Migration: Artikelversionen vor dem 12.12.2015 werden nicht übernommen; Artikel, die nur
  ältere Versionen haben, entfallen ganz.

## v1.0.0-rc6 — 2026-10-04

### Geändert

- Startseite: der Schriftzug, der beim Scrollen an die Stelle der Bildmarke tritt, steht in der
  Markenfarbe statt in Schwarz.
- Datenbestätigung: wer die Aufforderung per E-Mail bekommt, kann sich bis zum Absenden des
  Bestätigungsformulars nicht mehr anmelden; das Absenden gibt den Zugang ohne Eintrittsdatum
  und ohne Willkommensmail wieder frei. Die Anmeldeseite nennt bei richtigem Passwort die Sperre
  statt eines falschen Passworts.
- Mitgliedsantrag: der Button „Antrag ansehen" in der Benachrichtigung an die Verwalter führt
  direkt auf die Bearbeiten-Seite mit „Mitgliedschaft genehmigen" statt auf das Profil.
- Mitgliedsantrag: die Option, förderndes Mitglied zu werden, wird nicht mehr angeboten.
- Mitgliedsseite: der Hinweistext zu „Mitgliedschaft genehmigen" beschreibt Zugang,
  Willkommensmail und Eintrittsdatum ausführlicher.
- Mitgliedsantrag: die Begrüßung nennt den Vereinsnamen (`VEREINSNAME`) statt des langen
  Chornamens.

## v1.0.0-rc5 — 2026-09-27

### Hinzugefügt

- Mitgliedschaft: die Gruppe „Mitglied" trägt ab jetzt die Vereinsmitgliedschaft, `is_active` nur
  noch den Zugang zum Portal. Die Aktion „Mitgliedschaft genehmigen" auf der Mitgliedsseite setzt
  beides in einem Schritt — bei einem Fördermitglied nur das Tag —, und die Karte „Mitgliedschaft"
  zeigt die zwei Zustände als Pillen. Eine ruhende Mitgliedschaft behält ihr Tag.

### Geändert

- Willkommensmail und Eintrittsdatum hängen am Tag „Mitglied": ein Konto ohne Mitgliedschaft gilt
  beim Einschalten als Reaktivierung und bekommt beides nicht. Der Schalter „Ruhend setzen" bzw.
  „Zugang freischalten" fasst Tags nicht mehr an.
- Gruppenmatrix: sie listet auch ruhende Konten, gekennzeichnet mit „ruhend" — sonst wäre das Tag
  einer ruhenden Mitgliedschaft dort nicht pflegbar. Anonymisierte Konten bleiben draußen.
- Startseite: das Menüband oben rechts trägt nur noch „Login". „Konzerte" und „Kontakt" stehen als
  Buttons unter dem Schriftzug, „Home" ist die Bildmarke links. Das Milchglas sitzt jetzt am
  Login-Knopf statt hinter der ganzen Leiste.
- Ein von Hand angelegtes Mitglied bekommt das Tag „Mitglied" und den Anlagetag als
  Eintrittsdatum.
- Migration: die Gründungsmitglieder bekommen zusätzlich das Tag „Mitglied", das Chorleiter-Konto
  bleibt aktiv und ohne Mitgliedschaft. „Gründer" ist damit ein Etikett ohne weitere Funktion.

### Behoben

- Startseite: die Auftritte, deren Ankündigungstext nur aus einem Leerzeichen besteht, fehlten
  unter MySQL/MariaDB in der Konzertliste. Deren Kollation vergleicht Zeichenketten mit
  `PAD SPACE`, wo `' ' = ''` gilt; das Kriterium prüft jetzt die Länge des Feldes. Dieselben
  Auftritte lösten darum auch keine Erinnerungsmail der Auftritts-Mailingliste aus.

## v1.0.0-rc4 — 2026-09-23

### Hinzugefügt

- Änderungen: die Versionszeile in der Seitenleiste führt auf die neue Seite `/intern/changelog/`.
  Sie zeigt je Auslieferung eine Karte mit Kennung und Datum — die laufende Version mit Markenkante
  und der Pille „Deine Version" —, ältere lädt sie beim Scrollen zu zweien nach. Gelesen wird
  `CHANGELOG.md` von `intern/auslieferungen.py`, einem eigenen Zerleger ohne Markdown-Abhängigkeit
  im Abbild.
- Terminseite: der öffentliche Ankündigungstext (`Termin.extern`) steht in einer eigenen Karte
  „Extern", die fehlt, solange das Feld leer ist. Gepflegt wird er über die gleichnamige Kachel im
  Bearbeiten-Formular (mehrzeilig, HTML erlaubt); aus dem Kalender-Offcanvas bleibt das Feld
  draußen.
- Terminliste: zwischen Datum und Termin stehen zwei schmale Spalten — ein Mikrofon für Termine mit
  Ankündigungstext, bei „Repertoire" eine Pille mit der Zahl der Lieder im Ablauf. Die Zahl kommt
  als Annotation mit der Liste, und das Datum bricht nicht mehr um. Dasselbe Mikrofon trägt im
  Kalender der Termin-Chip, dort nur am ersten Tag eines mehrtägigen Termins.
- Erinnerungsmail der Auftritts-Mailingliste: der Platzhalter `{extern}` setzt den Ankündigungstext
  des Termins ein, auf einen Absatz Fließtext reduziert (ohne Markup und ohne Linkziele). Den Text
  der Mail führt nicht mehr der Code, sondern `seed_konfiguration` in der Migration;
  `_CONFIG_DEFAULTS` hält den Schlüssel leer wie die übrigen vereinsspezifischen Texte.

### Geändert

- Syntax-Hilfe im Artikel-Editor: die Pillen sind Knöpfe — ein Klick setzt das Muster an der
  Cursorposition ein und markiert den Platzhalter. Über einer Markierung umschließen Fett, Kursiv
  und der interne Link sie, statt sie zu ersetzen; die beiden Datei-Pillen übergeben an die
  Dateisuche, und beim Medienplayer steht danach `|Titel` markiert da.
- Abstimmungen: das Ende ist Pflicht — `{abstimmung:Titel:1:TT.MM.JJJJ:A;B}`. Eine Abstimmung ohne
  Datum bliebe für immer offen; das Bearbeiten-Formular speichert sie deshalb nicht mehr, sondern
  nennt die Zeile und lässt den Text im Editor stehen. Syntaxhilfe, Editor-Gerüst (Datum in zwei
  Wochen) und die Feld-Hinweise zeigen die neue Form, „Hilfe:Wiki" erklärt sie mit Beispielen zum
  31.12.2039.
- Mitgliedskarte: kein umrandeter Kasten mehr, sondern das Muster der übrigen Detailseiten —
  Seitenkopf mit Porträt und Namen, darunter die Abschnitte als Karten in zwei Spalten. Die vier
  Kopfzeilen „Vorname: / Nachname: / Stimme: / Gruppen:" sind entfallen: der Name ist die
  Überschrift, die Stimme steht als Wort neben den Gruppen-Marken, und die Liedlisten laufen über
  die volle Breite.
- Die Stimme bleibt der Akzent dieser Seite, nur ohne Kasten: eine 4 px breite Kante am linken
  Seitenrand und ein 3-px-Ring um das Porträt. Das `(S)` neben dem Namen ist eine Pille in der
  Stimmenfarbe und sitzt **neben** dem Titel statt darin — der Titel kürzt lange Namen mit einer
  Ellipsis ab, und die traf zuvor genau das `(S)`.
- Startseite: unter „Konzerte" stehen jetzt die Termine mit einem **Ankündigungstext**
  (`Termin.extern`) statt die mit „Repertoire", und der Text wird mit ausgegeben (Adresse, Einlass,
  Eintritt, Links). **Zum Ausrollen:** ein Auftritt ohne Eintrag fehlt auf der Startseite — für
  einen Auftritt ohne Text genügt ein Leerzeichen, er wird dann ohne Ankündigungsblock gelistet.
- Erinnerungsmails der Auftritts-Mailingliste: erinnert wird, was öffentlich angekündigt ist —
  Kriterium ist der Ankündigungstext (`Termin.extern`) statt „Repertoire", das jetzt nur noch die
  Karte „Lieder" auf der Terminseite steuert. **Zum Ausrollen:** ein Auftritt mit „Repertoire",
  aber ohne Ankündigungstext bekommt keine Erinnerung mehr; er braucht einen Text.
- Datumsangaben nennen den kurzen Wochentag und den Monat als Zahl: „Mi, 24.09.2026 19:30" statt
  „24. September 19:30". Das gilt überall, wo `replacements.format_datetime` ausgibt; die Zweige
  für „heute" (nur Uhrzeit) und „gestern" bleiben wie sie waren.
- Terminliste: die Spalte „Du" ist entfallen. Stattdessen pulsiert bei offener Antwort das eigene
  Kästchen der Aufstellung und mit ihm der Terminname — beides nur bei kommenden Terminen ohne
  eigene Antwort. Wer Bewegung reduziert haben will, bekommt die Rahmen stehend statt blinkend.
- Migration: der Neuaufbau startet mit den Gründerinnen und Gründern als einzigen aktiven Konten,
  Eintrittsdatum 17.06.2026; jeder andere Zugang kommt deaktiviert und ohne Eintrittsdatum an.
  **Zum Ausrollen:** diese Konten werden einzeln über die Mitgliederverwaltung freigeschaltet — das
  verschickt die Willkommensmail und stempelt den Tag der Aktivierung als Eintritt.
- Migration: welche Lieder nach dem Import aktiv sind, sagt der Wiki-Artikel „Aktuell" mit seinem
  Abschnitt „Repertoire für 2026/27" (18 Titel) — die Altsystem-Spalte `repertoire.aktiv` hatte die
  Auswahl mehrerer Spielzeiten angesammelt (32 Titel). Alles andere ist archiviert; die sieben
  Weihnachtslieder bleiben davon unberührt und stehen weiter über den Filter „Weihnachten".
- Die Altdaten bringen eigenes HTML mit: beim Anzeigen werden Zeilenumbrüche zu `<br>`,
  `style`-Angaben entfernt und Überschriften zu `<strong>` (55 der 74 Zeilen beginnen mit `<h1>`).
  Der gespeicherte Wert bleibt unberührt — eine Anzeigeregel, keine Sanitisierung.
- Diese Datei folgt jetzt Keep a Changelog: je Auslieferung eine Gruppe nach Art der Änderung, je
  Eintrag höchstens drei Sätze. Die Überschriften der Auslieferungen bleiben unverändert — der
  `update`-Hook vergleicht das zweite Feld der Zeile mit dem Tagnamen.
- Änderungsseite: die Karten sind auf 1280 px gedeckelt und bleiben linksbündig.
- Bekannte technische Schuld: der neue Abschnitt „First install vs. legacy import" hält fest, dass
  eine Erst-Installation ohne die Migration ohne Gruppen, Ordner und Administrator dasteht, und
  beschreibt die geplante Trennung von Altdaten-Import und Installationsvorgaben. Gebaut wird sie
  nach der Migration.

### Behoben

- Chorleiter und Musiker: der senkrecht beschriftete Gruppenstreifen der Mitgliederliste und die
  neutrale Topbar-Pille stehen jetzt in `--t3` — auf ihrer Tintfläche erreichte `--t4` nur 2,2:1.
  Balken und Kartenkante bleiben bei `--t4`: ein Strich darf leise sein, ein Buchstabe nicht.
- Die Markenfarbe als Schrift auf einer Karte hat einen eigenen Token (`--brand-text`); im dunklen
  Thema stand sie dort bei 2,7:1. Vier Stellen, die sich dafür ein hartkodiertes Rosa gegeben
  hatten, folgen jetzt ebenfalls der Markenfarbe.
- Startseite: im Impressum steht der Vereinsname jetzt über der Vereinsadresse — war eine Adresse
  konfiguriert, nannte die Karte „Verantwortlich für den Webauftritt" nur die Adresse.
- Migration: `{abstimmung:…}`-Direktiven aus dem Altportal bekommen beim Import die Frist
  30.06.2026. Ohne Ablaufdatum bliebe die Abstimmung im Portal für immer offen, statt ihr Ergebnis
  zu zeigen — im Altbestand trägt keine einzige eine Frist. Ergänzt wird nur, was der Renderer
  auswertet; die Syntax-Beispiele in „Hilfe:Wiki" bleiben unangetastet.

## v1.0.0-rc3 — 2026-09-22

### Hinzugefügt

- Neues Kommando `cleanup_verwaiste_blobs`: es meldet Dateien unter `MEDIA_ROOT`, zu denen es keine
  Datenbankzeile mehr gibt, und löscht sie auf ausdrückliches `--loeschen`. Es kennt die
  `DateiVersion`-Blobs, die bewusst ohne `filer.File`-Zeile liegen, und die Vorschauen neben ihrem
  Blob — deshalb ist es kein Ersatz für `filer_check --delete-orphans`, sondern dessen sichere
  Fassung.
- `UniqueConstraint(person, termin)` auf `Zusage`: zwei Antworten desselben Mitglieds für denselben
  Termin sind jetzt unmöglich. Am Bestand ändert das nichts (2873 Zusagen, keine Doppelung).
- `UniqueConstraint(person, abstimmung, option)` auf `Abstimmung` — bewusst nicht ohne `option`,
  denn eine Abstimmung darf mehrere Kreuze zulassen (`max_stimmen`) — dazu ein Index für das
  Abstimmungsfilter.
- `RegisterKonsistenzTest`: Änderungsprotokoll, Feldbeschriftungen und Dateikarten werden gegen die
  Modelle geprüft, und die Karten zusätzlich aus der Quelle gelesen, damit doppelte Schlüssel nicht
  lautlos verschwinden.

### Geändert

- `Zusage.option` ist ein `choices`-Feld geworden, der Wertebereich liegt in `intern/zusage.py`.
  Dieselben vier Antworten standen vorher an fünf Stellen, zwei Kopien waren schon auseinandergelaufen;
  die Beschriftungen bleiben wortgleich, weil `str(Zusage)` als Schnappschuss im Änderungsprotokoll
  liegt.
- Repertoire: die Suche der Titelliste greift jetzt über Titel, Komponist und Bearbeiter
  (ODER-verknüpft, `RepertoireFilter.filter_suche`). Parameter, Beschriftung und Formular bleiben
  unverändert, bestehende Links und der gemerkte Tabellenzustand greifen weiter; die
  Wiedergabelisten des Mini-Players folgen derselben Suche.
- Indizes: `db_index=True` neben `unique=True` und auf Fremdschlüsseln war wirkungslos und ist
  entfernt, `ChangeLog` hat jetzt einen Index auf `timestamp` statt zweien auf `user`. `Termin.datum`
  ist neu indiziert — danach filtern und sortieren Terminliste, Kalender, CalDAV und
  Erinnerungsversand.
- Aufräumen ohne Wirkung nach außen: die Avatar-Helfer und die Listen der verbergbaren
  Mitgliedsfelder liegen in `intern/avatare.py` und `intern/mitglied_felder.py`, und
  `ChangeLog.timestamp` benutzt `timezone.now` wie der Rest des Projekts.
- Startseite: das Foto ist freigelegt (der Hero liegt ohne Schleier, die Navigation trägt ein
  Milchglas, der Anrisstext ist entfallen), das Kontaktband ist markenrosé, der Fuß hell auf Creme.
  Gold ist als zweite Farbe dazugekommen, die Copyright-Zeile steht bei 5,2:1, und eine
  konfigurierte `BRAND_FARBE` wirkt jetzt auch hier (`_brand_boot.html` fehlte).

### Behoben

- Passwort zurücksetzen: ohne SMTP-Server nahm die Seite eine Anfrage an, die nur ins Log schrieb —
  die Erfolgsmeldung behauptete das Gegenteil. Der Knopf ist jetzt sichtbar gesperrt (Grund als
  Tooltip und als Satz darunter), ein POST wird gar nicht mehr angenommen.
- Foren: die Trennlinie „Neu seit Deinem letzten Besuch" erschien gar nicht mehr, wenn der älteste
  ungelesene Beitrag hinter den ersten 25 lag — auch nachgeladen nicht. Die erste nachgeladene
  Seite, die ihn enthält, zeichnet sie unter ihm; der Lesestand läuft dafür als `bis_id` durch die
  Sentinel-Kette.
- Foren: dieselbe Trennlinie saß auch falsch, wenn der älteste ungelesene Beitrag älter als die 25
  neuesten war — nachgeladene Ungelesene erschienen unter ihr. Sie bleibt jetzt weg, solange
  unterhalb des Fensters noch Ungelesene liegen (`hat_aeltere_ungelesene`, eine `exists()`-Abfrage).
- Änderungsprotokoll: `FIELD_LABELS` nannte den Schlüssel `gruppe` zweimal — „Signatur" und
  „Gruppe" —, und der spätere Eintrag verdrängte den früheren lautlos. Ein modellgenauer Eintrag
  wird jetzt zuerst befragt.
- Migration: ein Lauf mit `MIGRATE=1` gegen MySQL verwarf die Datenbank, ließ `media/` aber stehen —
  der nächste Import legte den ganzen Bestand daneben (filer vergibt je Datei einen frischen
  UUID-Pfad), das Volume wuchs bei jeder Migration um alles. `start.sh` räumt `media/` jetzt für
  beide Datenbanken ab, nicht nur im SQLite-Zweig.
- `Mitteilung.formatiert()` scheiterte an einer leeren Nachricht (die Spalte erlaubt `null`, Altdaten
  und XMPP-Bot); fehlender Text gilt jetzt als leerer Text. Die Spalte auf `NOT NULL` zu ziehen
  bräche `makemigrations` im `Dockerfile` und in `start.sh` („Migrations: never create `0004+`").
- `Konzert.lied` löschte beim entfernten Lied den ganzen Programmpunkt mit (`CASCADE`, obwohl das
  Feld `null` erlaubt); jetzt `SET_NULL` wie bei den übrigen nullbaren Verweisen. Ein gelöschtes
  Lied verliert seinen Platz im Ablauf, nicht den Programmpunkt.

### Entfernt

- Die `Konzert`- und `Lied`-Hilfsmethoden sowie `intern/fuzzy.py`. Der Titelvergleich hatte keinen
  Aufrufer mehr, und `fuzzy.py` ließ sich nicht einmal importieren — seine Abhängigkeit `rapidfuzz`
  stand nie in `requirements.txt`.

## v1.0.0-rc2 — 2026-09-21

### Hinzugefügt

- Changelog-Pflicht: das Bare-Repo weist ein Versions-Tag ab, dessen Commit keinen gefüllten
  `CHANGELOG.md`-Abschnitt für genau diese Version trägt (`update.sh`). Vorabversionen dürfen sich
  auf „Unveröffentlicht" oder den Abschnitt ihrer Endfassung stützen.

### Geändert

- Forenliste: die Zahl ungelesener Nachrichten steht als Badge in der Spalte „Anzahl", vor der
  gedämpften Gesamtzahl — vorher hing sie hinter dem Themennamen und wanderte mit dessen Länge über
  die Zeile. Fett gesetzte Zeile, Punkt am Menüeintrag und Trenner bleiben unverändert.
- Mitgliederliste: die Stimme steht als kräftiger Farbbalken am linken Zeilenrand statt in einem
  blassen Flächen-Tint, die Zeilen sind wieder neutral mit Zebrastreifen. Sopran bis Bass bekommen
  klar getrennte Farbtöne mit nach Tonhöhe abnehmender Helligkeit, Chorleiter und Musiker einen
  neutralen; dieselben Farben tragen die Stimm-Kennzeichen auf der Aufgabenseite.
- Konfigurationsseite: ein Banner zählt die noch leeren Pflicht-Einstellungen und nennt die
  Schlüssel ohne Zeile; nach einer frischen Installation sind das `VEREINS_URL`, `VEREINSNAME`,
  `VEREINSNAME_KURZ`, `HOMEPAGE_UEBER_UNS` und `HOMEPAGE_AUFNAHME`. Getrennt davon und in neutralem
  Grau nennt er Dienste, die mangels Schlüssel nicht laufen — ohne Mailversand gibt es weder
  Aktivierung noch Passwort-Zurücksetzen, Rückbestätigung oder Auftritts-Erinnerung.
- Rundmail an Mitglieder: ohne konfigurierten SMTP-Server ist der Senden-Knopf ausgegraut und nennt
  im Tooltip den Grund; die Seite bleibt erreichbar, Text und Anhänge lassen sich vorbereiten.
- Auftritts-Erinnerungen: die Warnung über fehlende Mailkonfiguration erscheint nur noch, wenn
  wirklich eine Erinnerung fällig ist.
- `:latest` folgt einer Vorabversion nur, solange noch keine Endfassung getaggt ist; der Schalter
  `LATEST_FUER_VORAB` im `post-receive`-Hook entfällt.

### Behoben

- Foren: der Trenner „Neu seit Deinem letzten Besuch" stand bei Nachrichten aus derselben Sekunde an
  der falschen Stelle, die Zahl der neuen Beiträge wich um eins vom Badge ab. Die Liste sortiert
  jetzt wie Lesemarker, Trenner, Nachladen und Poll nach der laufenden Nummer statt nach dem
  sekundengenauen Zeitpunkt. Nebenbei behoben: an der Grenze der ersten 25 Nachrichten wurde eine
  Nachricht beim Hochscrollen übersprungen.

## v1.0.0-rc1 — 2026-09-20

### Hinzugefügt

- Mitgliederverwaltung mit Neuaufnahme, Rückbestätigung und Austritt, Feld für Feld privat.
- Termine mit Zusagen, Aufstellung und Terminbanner; Titelliste mit Konzertprogrammen.
- Foren, an XMPP-Räume gebrückt, mit Reaktionen und Ungelesen-Markern je Mitglied.
- Versioniertes Wiki, Dateiarchiv mit Ordnerrechten und Versionsverlauf, öffentliche Homepage.
- CardDAV-Adressbuch und CalDAV-Kalender für das Telefon (beide vorerst abgeschaltet).
- Öffentliche Auftritts-Mailingliste mit Double-Opt-in.
- Hell/Dunkel-Umschaltung und Schriftgrößenregler in der Seitenleiste.

### Geändert

- Erste Auslieferung als Podman-Abbild: der Code steckt im Abbild, veränderlich bleibt allein
  `/data`; ein `git pull` auf dem Server gibt es nicht mehr. Die Version kommt aus dem Git-Tag,
  eine einzige Variable (`DATABASE_URL`) konfiguriert die Datenbank.
- `post-receive`-Hook auf dem Server: ein Versions-Tag baut das Abbild, ein Push auf `master`
  ändert am Betrieb nichts.
- Fremde CDNs entfernt, Kartenkacheln nur noch über den eigenen Proxy.
- Listenseiten deutlich beschleunigt: Abfragen je Zeile beseitigt, Zwischenspeicher über die
  Tabellenausgabe, Sitzungsfrist nur noch alle fünf Minuten verlängert.
