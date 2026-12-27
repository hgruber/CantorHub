# CLAUDE.md

Guidance for Claude Code (claude.ai/code) when working in this repository. It is the
**developer** entry point: a map of the code, the rules that are not visible from any single
file, and pointers to the topic documents. `README.md` is the public front page for choirs
considering CantorHub (screenshots in `docs/screenshots/`); running and configuring a
deployment is `INSTALL.md`.

**Language:** this file must be written strictly in English. Do not add German prose; code
identifiers and string literals may remain in their original form. Note that the domain
vocabulary in the code *is* German (`Termin`, `Zusage`, `verknuepfte_dateien`,
`darf_avatar_aendern`) and all user-facing text is German — match the surrounding module rather
than translating.

## What this is

CantorHub is a Django 6 member portal for a gospel choir: members, events with attendance, a song
repertoire, forums bridged to XMPP, a versioned wiki, a file archive, a public homepage and a
public gig-reminder mailing list. Phones can subscribe to the directory and the calendar over
CardDAV/CalDAV.

## Direction: one code base, a generic template, our configuration on top

The next goal is a container that a non-technical choir can start and run as an interactive
website out of the box. It must **share its updates with the production site** — one code base,
one image line, no fork. Production's peculiarities (names, domain, logos, photos, texts,
defaults that only fit this choir) are therefore extracted step by step, until the code alone
yields a runnable, neutral template and everything choir-specific comes from configuration that
overrides it (`Konfiguration`, uploaded assets, the data volume). Consequences for every change:

- Do not add new choir-specific literals to code, templates or static files; put them behind a
  `Konfiguration` key or an asset with a neutral default.
- When touching a place that still carries one, prefer extracting it in the same change only if
  asked; otherwise note it in `docs/branding.md`, which holds the inventory and the plan.
- A fresh installation (`/einrichtung/`) must work without any of our values.

## Commands

```bash
python manage.py runserver 0.0.0.0:8000     # dev server (DB already set up)
DEBUG=1 ./start.sh                          # dev, incl. background jobs
./start.sh                                  # container: nginx + gunicorn
DEBUG=1 python manage.py test intern        # needs no database — see invariants
python manage.py makemigrations intern --name <name> && python manage.py migrate
python manage.py seitenmessung             # Seitenzeiten + Abfragezahl, gegen eine DB-Kopie
python manage.py rauchtest                  # smoke test of the same pages against a production copy
./build.sh                                  # image, tagged from `git describe --tags`
podman run -p 8000:8000 -v cantorhub-data:/data \
    -e DATABASE_URL=… -e VEREINS_URL=… cantorhub:latest
```

The management commands an operator runs (reminders, re-confirmation mails, cleanup jobs,
ejabberd admin) are listed in `INSTALL.md`.

## Where things are documented

| Topic | File |
|---|---|
| Request flow, proxy assumptions, URLs, logging, cache, runtime config | `docs/architecture.md` |
| Files: identity, versions, standard folders, avatar protection, folder rights, retention | `docs/files.md` |
| Frontend: pages, components, design tokens, calendar, maps, homepage | `docs/frontend.md` |
| Public homepage: shipped page, override from `DATEN/startseite/`, `/startseite/` files | `docs/startseite.md` |
| Automated e-mails and their markup | `docs/mail.md` |
| Members: joining, re-confirmation, leaving, field privacy | `docs/members.md` |
| Permissions: where each right of `/intern/gruppen/` is checked, and the rules it does not show | `docs/permissions.md` |
| Forums: read permissions, reactions and unread markers | `docs/forum.md` |
| Articles: versioning, editor, permissions, wiki markup, placeholders, help articles | `docs/articles.md` |
| Public gig-reminder mailing list | `docs/mailinglist.md` |
| CardDAV and CalDAV | `docs/dav.md` |
| XMPP/ejabberd bridge | `docs/xmpp.md` |
| Video conferences in forums: join button, presence, LiveKit token and external service | `docs/video.md` |
| `Konfiguration` key catalog and mail placeholders | `docs/configuration.md` |
| Privacy-policy compliance tracking | `docs/datenschutz.md` |
| Known technical debt | `docs/technical-debt.md` |
| Branding: the keys and files an installation sets, what is left | `docs/branding.md` |

## Code map

All application logic lives in the `intern/` app; `config/` holds only settings and URL routing.
Views are split into domain modules under `intern/views/` (`auth.py`, `files.py`, `folders.py`,
`forums.py`, `titel.py`, `termine.py`, `mitglieder.py`, `artikel.py`, `bestellung.py`,
`karte.py`, `orte.py`,
`galerie.py`, `auftritte.py`, `auslieferungen.py`, `konfiguration.py`, `sicherung.py`, `notify.py`,
`konferenz.py`). The package's `__init__.py`
re-exports all public views, so `urls.py` uses `views.forum_list` etc. unchanged.

Four underscore-prefixed modules hold what the view modules share:

- **`views/_pagination.py`** — the infinite-scroll contract: `parse_offset`, `ist_nachladen`,
  `nachlade_antwort`, `paginate_ordered`. Details in `docs/frontend.md`.
- **`views/_decorators.py`** — `perm_or_home(perm)` guards the management pages
  (`aufgaben`, `gruppen`, `aenderungsprotokoll_list`) and the release notes (`auslieferungen`): permission or superuser, else a silent
  redirect to „Aktuell" rather than a 403, because a member without the right never sees the menu
  entry. It includes `login_required`. `tabellenzustand` remembers a list's sort and filters in
  a per-path cookie and redirects before rendering; every view that renders `table.html` carries
  it (below `login_required`). Details in `docs/frontend.md`.
- **`views/_auswahl.py`** — `chip_eintraege()` builds the entry list `_chip_multiselect.html`
  expects, for the pages that have no Django form.
- **`views/_tabelle.py`** — the standard set of every list on `table.html`: `tabellenseite()`
  applies the list's filter registry, its column choice, sorting and infinite scroll in one call
  and returns the base context; `sichtbare_spalten()` reads the stored column choice. The table
  derives from `tables.Spaltenwahl` (column default, manager-only columns). Details in „The
  filter builder" in `docs/frontend.md`.

Cross-cutting modules: `models.py`, `forms.py`, `signals.py` (audit log, activation mails, filer
indexing, MUC room assignment), `app_settings.py` (runtime config), `folders.py` (the standard
folders under Backstage), `dateiablage.py` (the only way into a folder: file identity, the
version chain and its merging, one name per folder — see `docs/files.md`), `liedablage.py` (a
song's own folder and its roles: `ordner_fuer`, `rolle_setzen`, `titel_geaendert`),
`liedrollen.py` (the one source of the song-file roles,
like `zusage.py`),
`folder_access.py` / `avatar_access.py` (the two file access axes), `medientypen.py` (which files a browser can play,
shared by the folder browser and the wiki media bar), `verwendung.py` (what a delete would break),
`blob_aufraeumen.py` (which files under `MEDIA_ROOT` no row references any more — the rule
behind `cleanup_verwaiste_blobs`, see `docs/files.md`), `sicherung.py` (the database as a
startable SQLite copy under `DATEN/sicherung/`, written by `sicherung --loop` through the
second DB alias `sicherung`; the built-in Syncthing mirrors the data directory — see „Backup"
in `INSTALL.md`), `syncthing.py` (that Syncthing through its local REST API, address and key
from `DATEN/syncthing/config.xml` — behind `/intern/sicherung/`), `wiederherstellung.py` (the
way back: a new installation receives a backup in its first-run setup at
`/einrichtung/wiederherstellen/`, and `start.sh` applies it before `migrate` through the DB alias
`wiederherstellung` and the same row copy as the backup; as a clone next to the original it
gets a new Syncthing identity and loses mail, XMPP and the original's address instead — see
„Restoring" in `INSTALL.md`),
`terminzeit.py` (what counts as an upcoming event, how the banner names the wait and how the
event form's date and optional time fields become start and end — all-day events are `00:00`,
see `docs/frontend.md`), `forum_gelesen.py` (the forum unread markers, see
`docs/forum.md`), `aufstellung.py` (the stage picture of the answers
in the event list), `auslieferungen.py` (the release notes from `CHANGELOG.md` — decomposition
into release sections and change groups, plus inline markup, without a Markdown dependency,
behind `/intern/changelog/`; **not** the audit log `ChangeLog`, see `docs/frontend.md`),
`zusage.py` (the value set and labels of `Zusage.option` — the one source the model, the
stage picture, the table column, the filter and the audit labels all read; guarded by
`ZusageOptionenTest`), `filterbau.py` (the filter as a chain of conditions — connector,
negation and the `und`-binds-tighter evaluation, the per-field right, the three-state switch
rule and the escaping that lets a typed name carry a comma; the machine, without a single
field and without DB access), `filterbau_<liste>.py` (its field
registries, one per list on `table.html` — `filterbau_mitglieder.py`, `filterbau_titel.py`,
`filterbau_orte.py` …; see „The filter builder" in `docs/frontend.md`), `mitgliedschaft.py` (the two axes of belonging: `is_active` = portal
access, the group „Mitglied" = club membership, plus the admission itself — guarded by
`MitgliedschaftTest`, see `docs/members.md`), `avatare.py` (fallback avatar files and thumbnails, so lists do not
load a `File` row per row), `mitglied_felder.py` (`PRIVACY_FIELDS` / `ADDRESS_TRIGGER_FIELDS`),
`telefon.py` (the international shape every stored phone number is written in — the rules alone,
without Django, used by `TelefonNormalisierungMixin` in `forms.py` and by
`telefonnummern_normalisieren`; see „How phone numbers are stored" in `docs/members.md`),
`mail.py` / `mail_markup.py`, `mailvorschau.py` (the per-key sample rendering in the
configuration page's „Vorschau" overlay — same template and context as the send path, no SMTP),
`mailingliste.py`, `replacements.py` (wiki markup),
`wiki_platzhalter.py` (the `{VEREINS_URL}`-style placeholders of articles — a whitelist, see
`docs/articles.md`), `symbole.py` (the interface icons a help text may show — one source for
`{% symbol %}` in templates and `{symbol:…}` in articles, see „Symbols" in `docs/frontend.md`),
`pdf.py`,
`ejabberd.py`, `konferenz.py` (the forum-conference rules — room name and the 120 s liveness
window — without ORM or clock, so they stay `SimpleTestCase`-testable), `livekit.py` (the HS256
join token for the external LiveKit service, equally DB-free), `turn.py` (short-lived TURN credentials for an
external coturn — TURN REST/HMAC-SHA1, equally DB-free), `bot_passwort.py` (whether saving a new bot password on the settings page sets
it in ejabberd first — see „Credentials and restarts“ in `docs/xmpp.md`), `smtp_zugang.py` (its
counterpart for the SMTP access: log in with the new values before saving — see „SMTP access“ in
`docs/mail.md`),
`konfig_gruppen.py`, `einrichtung.py` (the first-run setup of a new
installation: groups, standard folders, first administrator, first settings, the start page
„Aktuell“, the help articles from `intern/hilfe/`, the fallback avatars from
`intern/avatare_ersatz/` and optional sample data, behind
`/einrichtung/`, open to whoever comes first — see `INSTALL.md`),
`middleware.py` (the throttled session refresh, see
`docs/architecture.md`, the privacy gate for access without membership, see `docs/members.md`,
and the redirect to `/einrichtung/` while no superuser exists, after which it fixes the accepted
hostnames), `anfragespeicher.py` (values worth computing once per request —
visible folders, fallback avatars), `tables2_beschleunigung.py` (two caches over django_tables2's per-cell work —
`signature()` and `BoundColumn.attrs`; guarded by `Tables2SignaturTest`,
`Tables2AttributeTest` and a pinned version).
`intern/dav/` is shared by `intern/carddav/` and `intern/caldav/`.
`intern/startseite/` is the shipped public homepage (`index.html` + `statisch/`), rendered by the
second template engine `startseite`, which looks in `DATEN/startseite/` first; its tags are in
`templatetags/startseite_tags.py` — see `docs/startseite.md`.

## Key models (`intern/models.py`)

| Model | Purpose |
|---|---|
| `User` | Extended `AbstractUser` — voice type, address, XMPP JID, coordinates, `private_fields`, `adressbuch_verborgen`, nullable `date_joined` (see `docs/members.md`) |
| `Artikel` | Versioned wiki articles, immutable per `(name, version)` |
| `ArtikelPermission` | Per-article read/edit restriction by group |
| `Forum` / `ForumPermission` | Discussion threads, optionally bridged to an XMPP MUC room; read restriction by group |
| `Mitteilung` / `Reaktion` | Forum messages and their emoji reactions (XEP-0444) |
| `ForumGelesen` | Per member and forum, the id of the newest message seen — the unread markers |
| `Termin` / `Ort` | Events and locations |
| `Lied` / `Konzert` | Songs in the repertoire, and the ordered song list of one event |
| `LiedDatei` | One file of a song with its role (`liedrollen.py`); unique per `(lied, rolle)` |
| `Zusage` | Per-member attendance response to an event |
| `Abstimmung` | Voting records |
| `Bestellung` | Per-member card order of a `{bestellung:…}` directive in an article |
| `DateiVersion` | A superseded revision of a file (path + metadata; the blob stays put) |
| `FolderPermission` | Folder access by group, per axis — **no rule inherits the parent's** |
| `Konfiguration` | The runtime key/value settings table |
| `ChangeLog` | Audit trail; retention enforced by `cleanup_changelog` |
| `TabellenPreferenzen` | Per-user table column visibility |
| `Auftrittsabo` / `ErinnerungVersand` | Gig-reminder subscribers and the per-event send markers |
| `ForumKonferenzTeilnehmer` | Who joined a forum's conference (fresh heartbeat, deleted on leave); `Forum.konferenz_raum` is the unguessable LiveKit room; media runs through an external LiveKit service — see `docs/video.md` |

### Naming of the member reference and of `Konzert`

Two names invite confusion, so they are spelled out here instead of being renamed — a rename
would reach persisted strings (`ChangeLog.model_name`), the string-keyed `_AUDIT_FIELDS`, and
reverse accessors used in templates, and the gain would be cosmetic. See „Data model" in
`docs/technical-debt.md`.

The foreign key to `User` carries a different name depending on the role it plays: `autor` =
who wrote a file revision or article version · `sender` = who sent a forum message (a reaction
uses `sender` for the web case and `reactor_jid` for XMPP) · `person` = the member who
answers or votes (`Zusage`, `Abstimmung`, `Standort`, `TabellenPreferenzen`) · `mitglied` = the
M2M of everyone taking part in an event · `user` = the actor in the audit log and the reader in
`ForumGelesen`.

`Konzert` is **not** a concert: it is the through model of `Lied` ↔ `Termin` and holds a song's
`position` in one event's running order. What the choir calls a concert is
`Termin.repertoire = True`. Its plural label „Konzerte" is therefore misleading — the display
labels already say „Ablauf". Of the three legacy `Termin` columns, `extern` is the revived one: it
holds the public announcement text and decides which events `home()` lists (a non-empty value, both
empty forms counted) and whether the Terminseite shows the card „Extern". `Termin.wiederholung` and
`Termin.ctag` are imported and never read.

## URL structure

`/` homepage · `/startseite/*` its files · `/datenschutz/` · `/einrichtung/` first-run setup · `/auftritte/*` gig mailing list · `/carddav/*` · `/caldav/*` ·
`/tiles/<z>/<x>/<y>.png` OSM proxy · `/admin/` · `/intern/*` everything authenticated
(`/intern/forum/<id>/konferenz/*` the video conferences in forums). The full
list with the well-known redirects and the two privacy proxies is in `docs/architecture.md`.

## Project-wide invariants

These hold across the whole codebase. Each is stated once here; the topic files carry the
reasoning where it matters.

- **Migrations are a normal, checked-in chain.** Every model change gets its migration:
  `python manage.py makemigrations intern --name <name>`, committed with the change.
  `start.sh` runs `migrate` on every container start, so a delivery brings its schema along;
  neither the `Dockerfile` nor `start.sh` calls `makemigrations` any more.
  `MigrationenVollstaendigTest` fails while `models.py` and the migrations disagree.
  **Every installation runs the same chain** — no branch, no installation switch: a new one
  reaches the schema through `migrate` and its base data (groups, standard folders, first
  administrator, first settings) through the first-run setup (`intern/einrichtung.py`,
  `/einrichtung/`), so every new migration must be correct on the production data and on a
  freshly set-up database alike. Migrations run against a live MariaDB with data: a
  nullable → non-nullable change needs a default or a data step in the migration itself.
- **A version tag needs its `CHANGELOG.md` section.** The tag is the release: the GitHub
  workflow `.github/workflows/abbild.yml` builds the multi-arch image (amd64 + arm64), runs the
  tests inside it, publishes it to `ghcr.io/hgruber/cantorhub` and creates the GitHub release
  with the changelog section as text, but first calls `update.sh`,
  which refuses `v<x.y.z>` whose commit carries no filled `## v<x.y.z>` section — so no
  undocumented delivery reaches the registry. Only the image is refused — `master` and the tag
  land either way. Collect under `## Unveröffentlicht` and rename that heading
  at release time; a pre-release (`v1.0.0-rc2`) may lean on that section or on the one of its final
  version, a final version may not. Inside a version the entries sit in `###` groups by the kind
  of change (Keep a Changelog: `Hinzugefügt`, `Geändert`, `Behoben`, `Entfernt`, `Veraltet`,
  `Sicherheit`) and stay within three sentences — *what* changed, not why, the reasoning belongs in
  the commit message. Three hashes for a group, never two: `## Added` is a release heading and
  would reach the portal as a card without a date. `ChangelogTest` guards the format the check
  parses, `AuslieferungenDateiTest` the group structure and the sentence rule, the release
  steps and the escape hatch are in `INSTALL.md`.
- **All tests are `SimpleTestCase`.** The rule keeps the suite free of a test database; it stands
  until it is lifted deliberately (`docs/technical-debt.md`). Keep logic free of DB access and
  isolate the DB half in a thin wrapper so it stays testable (`lese_abmelde_token()`
  vs. `read_abmelde_token()` is the pattern).
- **The production database compares strings with `PAD SPACE`.** MariaDB's
  `utf8mb4_general_ci` treats `' ' = ''` as true; SQLite does not. A filter that has to tell a
  blank from an empty string therefore compares the **length** — `Length` is registered as a
  lookup on `TextField`, so `extern__length=0` — and never `= ""`. `OHNE_ANKUENDIGUNG` in
  `models.py` depends on it, because a single space in `Termin.extern` deliberately lifts a gig
  onto the homepage. The DB-less suite cannot see the difference, so `AnkuendigungLeerformenTest`
  pins the shape of the condition rather than its result.
- **`USE_TZ = False`.** Every datetime is naive local wall-clock time. Never call `localtime()`,
  and pass "now" in as an argument rather than reading the clock inside logic you want to test.
  The wall-clock zone is the `ZEITZONE` `Konfiguration` key (default `Europe/Berlin`), synced
  into `settings.TIME_ZONE` **and into the process** (`os.environ["TZ"]` + `time.tzset()`) at app
  start; `intern.caldav.daten.zeitzone()` reads it live for the iCal/CalDAV UTC conversion.
  Setting `settings.TIME_ZONE` alone would only reach Django's formatting, not `datetime.now()`.
  This also means the runtime image depends on the **system** `tzdata` package: without
  `/usr/share/zoneinfo`, `tzset()` falls back to UTC without a word and every displayed time is
  off. The base image happens to ship it, but the `Dockerfile` installs it explicitly because
  the failure would be silent. The `tzdata` line in `requirements.txt` is the *Python* package
  and serves `zoneinfo` only — it does not help `tzset()`.
- **The image needs the `de_DE.UTF-8` locale.** `replacements.format_datetime` prints the short
  weekday through `%a` and sets `LC_TIME` for it; if that fails it swallows the error and returns
  English names. Debian's `locale-gen` only reads `/etc/locale.gen` and ignores its argument, so
  the locale has to be written into that file before generating. `WochentagsnamenTest` guards it.
- **Changing data lives under `CANTORHUB_DATA`, never next to the code.** `MEDIA_ROOT`, the
  nginx tile cache, the generated secret key and a possible SQLite file all sit there (`/data`
  in the image, a volume; the project directory in development). The code is part of the image
  and read-only in spirit — `STATIC_ROOT` is the exception, because `collectstatic` runs at
  build time and its output is a build artefact.
- **Bootstrap settings come from at most one environment variable each**, parsed in
  `config/datenbank.py` (`DATABASE_URL`, and `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS` derived from
  `VEREINS_URL`) and `config/geheimnis.py` (the secret key file). Both modules are free of
  Django imports so that `settings.py` can load them early and `SimpleTestCase` can check them.
  **`settings.py` must never touch the database at import time** — that is what would break the
  whole test suite.
- **Runtime settings come from the `Konfiguration` table**, read through `intern.app_settings`
  helpers — never `os.environ` or `settings` for these, and never at import time. Inside a
  request the helpers share one cached read of the whole table; outside one (management
  commands, the two endless loops) every call still hits the DB —
  `konfiguration_gepuffert()` opens the cache for one bulk-mail pass, never around an endless
  loop. See `docs/architecture.md`. A new key needs
  three edits: `_CONFIG_DEFAULTS` in `apps.py`, a group in `konfig_gruppen.py`, and a `FELDTYPEN`
  entry. `KonfigGruppenTest` and `KonfigTypenTest` enforce the last two. A `select`-typed key
  additionally needs an entry in `SELECT_OPTIONEN` (same file). **A new key counts as required**
  — the settings page's banner reports it while blank; if blank is a legitimate state for it, add
  it to `OPTIONAL_LEER` with the reason. See „Completeness" in `docs/configuration.md`.
- **A file's identity is its storage path**, not its row: several `filer.File` rows may share one
  blob. Use the helpers in `intern/dateiablage.py` instead of touching `File.file`/`name`. Never run
  `filer_check --delete-orphans` — it would delete the whole version history;
  `cleanup_verwaiste_blobs` is the safe stand-in, and `intern/blob_aufraeumen.py` holds the rule
  it decides by.
- **`is_active` is portal access, the group „Mitglied" is the club membership.** Two axes, one
  source: `intern/mitgliedschaft.py`. The conductor's legacy account is „access, no tag"; a
  Fördermitglied is „tag, no access" by design. Admission („Mitgliedschaft genehmigen") sets
  both, „Mitgliedschaft beenden" removes both and keeps `date_joined`, which then offers
  „wieder aufnehmen" instead of admission. Welcome mail plus Eintrittsdatum need the tag — `date_joined is None` alone would greet a non-member
  as a newcomer on every reactivation. See `docs/members.md`.
- **One name per folder.** A folder holds one file and one subfolder per name (case-insensitive).
  Every way into a folder — upload, copy, link, move, rename, the system placements — goes
  through `intern/dateiablage.py`; a taken name makes the incoming file a revision of the one
  there, after a dialog where the table in „One name per folder" (`docs/files.md`) asks for
  one, and a conflict without a choice is skipped. Never `File.objects.create()` into a folder
  or set `folder_id` by hand.
- **No upload without a target.** A page takes a drop over its whole content area only when its
  view sets `upload_content`, and `base.html` renders the topbar icon under the same flag — the
  folder browser with write access (the root only for `intern.manage_folder_permissions`, the one
  zone that files at the top level), an article with write access, a forum, one's own profile. Every other zone names its own target
  (the event card, the article editor, the Medien card of a song's page and edit page, a
  repertoire row — the song zones only with `intern.change_lied`). A zone files every type under
  its own name: nothing is sorted by name or extension, and a ZIP is unpacked only through the
  folder browser's context menu. Where a page zone and a small zone meet, the overlay steps back over the
  small one. See „Uploads" in `docs/frontend.md`.
- **A song owns its folder.** `Lied.ordner` is the truth, not the folder name; `LiedDatei` gives
  each file its role — one role per file, one file per role, always set by hand — and
  `intern/liedablage.py` owns folder and roles. Uploading for a song needs `intern.change_lied` (plus the folder's write right);
  renaming and deleting in its Medien card need `intern.change_lied` alone. The folder is protected in
  the browser (`_enthaelt_liedordner`) and follows the title (`titel_geaendert`). Migration `0006`
  dropped the four legacy `Lied` file columns; the rows are the only source of a role now, and
  the old upload paths are gone with them.
- **Every write path on a file must call `darf_avatar_aendern()`**, or one member can overwrite
  another's profile picture.
- **Folder rights inherit per axis.** A folder without a rule on read, write or delete takes the
  nearest ancestor's; at the top, read and write are open and delete is closed. Code that creates
  a folder sets no rows — see „Folder permissions" in `docs/files.md`.
- **Forum messages are ordered by `id`, not `datum`.** The read marker (`ForumGelesen.bis_id`),
  the „Neu seit Deinem letzten Besuch" divider, the 5 s poll (`id__gt`) and the paging
  (`id__lt`) all speak ids, so the display must too. `datum` has second resolution and no
  tiebreaker: a tie put the divider inside the tied group, one off the badge. See „Order" in
  `docs/forum.md`; `ForumGelesenTest` pins `Mitteilung.Meta.ordering`.
- **Mail bodies live entirely in `MAIL_*` config keys**, never in templates. Subjects stay in
  Python.
- **DAV: bump `_SERIALISIERUNG`** in `carddav/vcard.py` / `caldav/ical.py` on every change to the
  serialisation, or synced clients keep their stale entries forever.
- **Video conferences belong to a forum and never proxy media.** Each forum has an always
  joinable room (`Forum.konferenz_raum` → `forum-<uuid>`); access follows the forum read
  rights (`_forum_access`), the button in the forum is the only entry, and a direct room URL
  without a fresh `ForumKonferenzTeilnehmer` row redirects to the forum. Presence is a 10 s
  heartbeat; rows older than 120 s are deleted, and there is a single room per forum with no
  start/end state. Media goes directly from the browser to an external LiveKit service;
  Django only signs the HS256 join token (`intern/livekit.py`, publish sources camera,
  microphone, screen_share, screen_share_audio), and neither nginx nor gunicorn ever sees
  WebRTC. Do not add WebSocket/ASGI plumbing, never store media, never enable LiveKit
  recording. `VIDEO_AKTIV` plus `VIDEO_URL`/`VIDEO_API_KEY`/`VIDEO_API_SECRET`; blank is the
  documented off state (`OPTIONAL_LEER`). TURN credentials are minted by `intern/turn.py` from
  `VIDEO_TURN_SECRET` for an external coturn and handed to `rtcConfig.iceServers`; a TURN
  server is a separate service, never part of the portal image. See `docs/video.md`.
- **Hidden member fields have no admin bonus outside the portal.** `User.field_visible_to()` lets
  holders of `intern.change_user` see hidden fields *in the portal*; the CardDAV cards, the CalDAV
  birthdays and the calendar birthday chips consult `private_fields` alone. **Every CardDAV member
  selection goes through `carddav.daten.mitglieder_qs()`** — which is why the whole-record opt-out
  (`adressbuch_verborgen`) needs a single filter and reaches collection, single card and CTag at
  once.
- **CSS uses tokens only.** Every new colour is a custom property with a `[data-theme="dark"]`
  value; no hardcoded hex in component styles. The accent has two roles and therefore two tokens:
  `--brand-text` for a brand-coloured *letter* on a surface, `--brand-dark` for a *fill* (white
  text on it) and for lines. `--brand-text` is the light theme's `--brand-dark` and a lightened
  mix in the dark one; `FarbTokenTest` covers the `--brand-*` family for exactly this reason.
- **Font sizes come from the `--fs-*` ladder, never from a literal.** Five steps in `:root` —
  `--fs-2xs` 11 (table head, badge), `--fs-xs` 13 (meta/chip), `--fs-sm` 15 (body, forms,
  buttons), `--fs-md` 17 (page/card title), `--fs-lg` 20 (large title). The tokens hold
  `calc(Nrem / 14)`, so the sidebar font-size setting still scales them; a `px` size silently
  ignores it. Use them also in template `<style>` blocks (mail templates excepted). See
  „Theme boot" in `docs/frontend.md`.
- **No `sourceMappingURL` without the `.map` next to it.** `ManifestStaticFilesStorage`
  rewrites every reference inside a static file and raises on a missing target; with `set -e`
  in `start.sh` that kills the container before gunicorn starts. Vendor bundles either bring
  their `.map` along or lose the line. `StatikQuellkartenTest` enforces it.
- **Tables: no `TemplateColumn` on a hot list.** It renders every cell with `request=`, which
  runs the context processors again per row, and `DateTimeColumn`/`DateColumn` are subclasses
  of it that compile a `Template` per cell. Use a `render_` method, and `DatumZeitSpalte` /
  `DatumSpalte` from `tables.py` for dates — same output, no template.
- **Template comments over more than one line use `{% comment %}`.** `{# … #}` ends at the
  end of its line; written across several lines Django prints the text instead. In `<head>`
  that closes the head early and the page falls apart. `VorlagenKommentarTest` enforces it.
- **Reuse the shared UI components** rather than hand-rolling: `{% form_field %}` for form rows,
  `ChipMultiSelect` / `_chip_multiselect.html` for every multi-select,
  `_confirm_delete_dialog.html` for delete confirmations, `{% hilfe %}` for explanation tooltips
  (the text lives as the model field's `help_text`), `_leaflet_map.html` for detail-page maps,
  `{% symbol "name" %}` for an icon listed in `intern/symbole.py` (`SymboleTest` rejects a copied
  `<svg>` of one).
- **One hasher per algorithm in `PASSWORD_HASHERS`.** `intern.hashers.PortalPBKDF2Hasher` writes
  new passwords and keeps the `pbkdf2_sha256` algorithm name, so Django's built-in
  `PBKDF2PasswordHasher` must *not* be listed next to it: `get_hashers_by_algorithm()` keys by
  `algorithm` and the last entry wins, so the built-in would answer every verification and its
  `must_update()` would re-hash each password back to Django's 1,200,000 iterations.
- **Redirect targets taken from a `next` parameter must pass
  `url_has_allowed_host_and_scheme()`.**

## Changing the permission system

A permission change — a new right, a renamed or dropped codename, a moved check, a different group
default, a new object-level rule — has to be carried through every place below by hand. Only the
help-dialog coverage is tested (`RechteHilfeTest`); nothing ties the rest together.

1. **Definition** — `Meta.permissions` of the model in `models.py` (custom codenames) or Django's
   default `add/change/delete/view_<model>`. A new codename needs its migration (an
   `AlterModelOptions`); Django's `post_migrate` creates the `Permission` row when `start.sh`
   runs `migrate`. Until then `has_perm()` is silently `False` and a `Permission.objects.get()`
   raises.
2. **`views/gruppen.py`** — `PERMISSION_DEFS` (column, label, category: without an entry the right
   cannot be granted in the portal), `PERMISSION_DESCRIPTIONS` (tooltip) and `PERMISSION_DETAILS`
   (the help dialog on `/intern/gruppen/` and on the card „Meine Rechte"; a third element names a
   second right the place also needs).
3. **Seed groups** — `GRUPPEN` in `intern/einrichtung.py`, read only by the first-run setup of
   a new installation; on a live instance a changed default is set in `/intern/gruppen/` as well. Rights every member
   should hold hang off the group „Mitglied" (`docs/members.md`).
4. **Checks** — the views (`permission_required`, `perm_or_home`, `has_perm`), `avatar_access.py`
   and the templates (`perms.intern.*`, `sidebar.html` included). View and template must ask the
   same question: a button without the right ends in a 403, a right without its button is
   invisible. `has_perm()` passes every superuser; a right that must be granted explicitly reads
   the permission table instead (`darf_forum_archiv()`).
5. **Object permissions** (`FolderPermission`, `ArtikelPermission`, `ForumPermission`; no rows
   means open, except that a folder inherits per axis — see the invariant) are enforced in more
   than one place each: folders in `folder_access.py` plus the per-request cache in
   `anfragespeicher.py`; articles in `views/artikel.py` **and**
   `replacements.py` (embedded articles); forums in `views/forums.py` **and** on the XMPP side
   (`_reconcile_forum_muc`, the invite filter in `management/commands/ejabberd_bot.py`), or the
   MUC room stays readable in a client.
6. **Audit** — a new editor for rights or object permissions writes a `ChangeLog` row like
   `views/gruppen.py`, `views/aufgaben.py` and `_audit_forum_permissions` do.
7. **Documentation** — `docs/permissions.md` is the per-right table of every check (module ·
   function, URL, purpose) and the list of rules `/intern/gruppen/` does not show; keep it and
   `PERMISSION_DETAILS` in step. Then the topic file that names the right: `docs/members.md`,
   `docs/files.md`, `docs/articles.md`, `docs/forum.md`, `docs/xmpp.md` („Forum read permissions →
   MUC affiliations"), `docs/mail.md`, `docs/architecture.md` (guarded management pages), and
   `docs/frontend.md` if the matrix gains a category (palette `--kat-N`). A user-visible change
   also gets its `CHANGELOG.md` entry.

## Conventions

- New domain code is written with German identifiers, in line with the models; older modules are
  mixed. Follow the file you are in.
- Views are function-based; the few class-based ones are Django's own auth views, subclassed in
  `views/auth.py`.
- Partial updates use htmx with a dedicated partial template; everything else is a full render.
  JavaScript is vanilla, one file per concern, loaded in `base.html`.
- **Every frontend change is checked at phone width as well.** Desktop is not enough: look at the
  page at 320 px (and in dark mode where colours are involved) — no horizontal page scroll, every
  control reachable, touch targets at the sizes `docs/frontend.md` prescribes under „Touch devices
  get larger targets", and drag or hover behaviour replaced by something a touch device can use.
  A layout that only works with a mouse is not done.
- Logging: `logging.getLogger(__name__)`; everything under `intern.*` is at INFO and goes to
  stdout.
- References to the privacy policy — in code comments, `Konfiguration` help texts, `docs/` —
  name the German section heading of `datenschutz.html` („Speicherdauer", „Sichtbarkeit Deiner
  Daten im Portal"), never the section number. Every `<h2>`/`<h3>` there carries a stable
  `ds-*` id and the policy's own cross-links are anchors, so renumbering breaks nothing.
