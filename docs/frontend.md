# Frontend: pages, components, design system

No framework. Vanilla JS per concern in `intern/static/intern/js/`, htmx for the few partial
swaps, one stylesheet (`intern/static/intern/css/intern.css`) built entirely on CSS custom
properties. The public homepage is the one page outside all of this — see the last section.

## Detail pages

All list views use django-tables2 with clickable rows (`data-href` on `<tr>`). Each table row
navigates to a detail page. Detail pages have an edit button in the top bar (via `edit`/`id`
context variables rendered in `base.html`).

Every table is zebra-striped (`--bg-row-alt` on even `tbody` rows) and relies on **that stripe
alone** — the per-row 1 px border was dropped in November 2026; it sat in `--bg-row-hover`,
where it was invisible, and competed with the stripe. Tables that draw their own grid or colour
their rows themselves are excluded: wiki tables (own grid), the permission matrix and the
article diff. They are listed in the `:not()` of the stripe rule in `intern.css`; a new table
with its own row colouring belongs there too. The rule is wrapped in `:where()` so hover,
drag-over and the live-refresh flash still win over it. The member list *is* striped; its voice
bar is an inset box-shadow on `td:first-child`, and a 2 px top border marks the start of a voice
group when the list is sorted by voice.

| URL pattern | View | Template |
|---|---|---|
| `/intern/forum/<id>/` | `forum_view` | `forum.html` |
| `/intern/forum/<id>/edit/` | `forum_edit` | `forum_edit.html` |
| `/intern/termin/<id>/` | `termin_view` | `termin.html` |
| `/intern/termin/<id>/edit/` | `termin_edit` | `termin_edit.html` |
| `/intern/titel/<id>/` | `titel_view` | `titel.html` |
| `/intern/titel/<id>/edit/` | `titel_edit` | `titel_edit.html` |
| `/intern/mitglied/<id>/` | `member_view` | `mitglied.html` |
| `/intern/mitglied/<id>/edit/` | `member_edit` | `member_edit.html` |
| `/intern/galerie/<ordner_id>/` | `galerie_view` | `galerie.html` |

Detail pages use the `.detail-page` / `.detail-card` CSS layout (2-column card grid, single
column on mobile). Edit pages use the `.wiki` container with `.form-grid`.

## Form fields

**Rendered via the `{% form_field %}` inclusion tag** (`intern/templatetags/form_tags.py` →
`_form_field.html`): `{% form_field form.feld "Label" %}` emits the standard `form-group`
(label, widget, `invalid-feedback` errors). Options: `req=True` shows the `*` marker when the
field is required (join form), `privacy=form.priv_x` appends the "verbergen" checkbox when
`can_set_privacy` is in the context (member edit), `hilfe=True` renders `help_text` (opt-in so
Django's default help texts, e.g. on `username`, don't leak in). Without `label` the form
field's own label is used. Non-standard groups (checkbox rows, label-less textareas, the
search-select Ort widget, static read-only rows) stay hand-written.

## Select fields

`SchnellSelect` (`intern/forms.py`) is the `<select>` the filter bars use, and
`SchnellSelectMultiple` its multi-value sibling; `TriStateToggle` builds on it. Django renders
**one template per `<option>`** (`django/forms/widgets/select_option.html`), and the „Konzert"
filter offers every event — 215 entries in the member list, 105 in the repertoire — which put
about 17 ms of each list page into the filter bar alone. The widget writes the same markup with
`format_html`, so escaping stays Django's.

`SchnellSelectTest` compares its output against `forms.Select` character for character (empty,
selected, optgroups, special characters, disabled). Should a future Django change the markup,
that test fails rather than the portal silently drifting.

## Multiple selection as chips

Every multi-select in the project goes through one component: the chosen entries sit on top as
chips, below them a search box and a scrollable pool of what is left. Entries move by click, by
drag (SortableJS), or — on touch devices — via a target popover opened with a 500 ms
long-press.

- **`intern/templates/_chip_multiselect.html`** is the only markup, with two entry points.
  Forms use the `ChipMultiSelect` widget (`intern/forms.py`, built like `TriStateToggle`),
  which sets the partial as `template_name` and fills the contract in `get_context()`. Pages
  without a Django form — the three permission pages — `{% include %}` the same partial and
  build their `eintraege` with `chip_eintraege(objekte, ausgewaehlt, label_attr="name")`
  (`views/_auswahl.py`), which yields the `{id, label, selected}` dicts the partial expects.
  Options:
  `auswahl_label`, `vorrat_label`, `such_platzhalter`, `leer_text`, `suche_ab` (search box only
  from N entries, default 8) and `variante="exclude"` for the red styling of the „Nicht in
  Gruppen" filter.
- **The `<select multiple>` stays the single source of truth.** The server renders only it;
  `chip-multiselect.js` builds the chips from its `<option>`s and moving an entry does nothing
  but set `option.selected`. No hidden inputs, no state to synchronise on submit — and a
  `<select multiple name="read_groups">` posts exactly what same-named checkboxes post.
  Whoever reads the selection reads `option:checked` and listens for the `change` event the
  widget dispatches (see `berechtigungen.js`).
- **Progressive enhancement is load-bearing, and CSS must not break it.** The JS hides the
  native field via the `hidden` attribute, so `.chip-ms-native` must never get a `display` rule
  and `.chip-ms-ui` hangs its `display` on `:not([hidden])`. Without JS a fully usable native
  multi-select remains.
- **Drag is limited to `(pointer: fine)`** — on touch SortableJS would fight both page
  scrolling and the long-press for the same gesture. The popover is `position: fixed` and
  positioned from raw `getBoundingClientRect()` values (unlike `.att-move-picker`, which uses
  scroll offsets): the offcanvas panels are `fixed` and scroll internally, so a scroll-offset
  popover would drift. It is appended to `document.body` because `.offcanvas` establishes a
  containing block via `transform`.
- **The JS is loaded globally in `base.html`, deliberately not via `class Media`** — the
  permission pages have no form at all, and two `.media` calls on one page (`table.html`
  renders both a filter and an add form) would execute the IIFE twice. It bails out in its
  first line when the page has no `[data-chip-multiselect]`.

## Color field: text + native picker

One component for every hex-color input: a text field (source of truth, allows empty/free-form
values) plus a native `<input type="color">` next to it, which doubles as both the picker *and*
a live swatch — every modern browser already renders it filled with the current color, so no
separate `<span>` swatch element exists.

- **`intern/templates/_color_picker.html`** is the only markup, with two entry points. Forms use
  the `ColorPickerInput` widget (`intern/forms.py`, built like `ChipMultiSelect`), which sets the
  partial as `template_name`. Pages without a Django form — the configuration page — `{% include
  %}` the same partial directly. Options: `extra_class` (adds a caller-defined class to the
  *text* input only — e.g. `kf-value-input` so `konfiguration.js`'s single `.kf-value-input`
  `querySelector` keeps finding exactly one element), `placeholder`, `pflicht`.
- **The text field stays the single source of truth.** `color-picker.js` only keeps the two
  fields in sync: typing a valid `#rrggbb` in the text field updates the picker; picking a color
  updates the text field and dispatches an `input` event on it (so change-tracking code that
  listens for `input`, e.g. `konfiguration.js`, sees it). An invalid or empty text value leaves
  the picker untouched rather than erroring — `<input type="color">` cannot represent "empty" at
  all, which is exactly why it is never the sole widget.
- **The JS is loaded globally in `base.html`**, like `chip-multiselect.js` — it bails out
  immediately if the page has no `[data-color-picker]`.

## Delete confirmation

**One `<dialog id="delete-dialog">`**, `_confirm_delete_dialog.html`, for `ort_edit.html`,
`termin_edit.html` and `titel_edit.html`: `{% include "_confirm_delete_dialog.html" with
titel="Ort löschen" objekt=ort.name action=loeschen_url %}` (resolve the URL with `{% url … as
loeschen_url %}` first). `warnungen` takes a list of extra lines naming what a delete would
take with it — `termin_edit` passes `loesch_warnungen`, built in the view so the pluralisation
stays in Python. The opening button stays in each page's `.form-actions`, because it is guarded
differently per page (`titel_edit` renders it disabled with a tooltip when the song is still
referenced, and then omits the dialog entirely).

The folder browser has its own flow — it asks the server what a delete or rename would break
first; see `files.md`.

## Attendance (Zusage) and the next-event banner

`Zusage.option` values: `"1"` = Zusage, `"2"` = Absage, `"3"` = Eventuell, empty/missing =
Keine Angabe. The attendance table on the termin detail page groups users by `Stimme`
(S, A, T, B, C, M) and splits into two tables on mobile.

**The event list shows the answers as a stage picture** (column „Aufstellung", `_aufstellung.html`),
modelled on the legacy portal: one square per active member, back row Tenor | Bass, front row
Sopran | Alt, Chorleiter and Musiker set apart top right. Within a voice the Zusagen face the
aisle — the left voice runs Absage → Offen → Eventuell → Zusage from the outside in, the right
one mirrored — so a green block forms in the middle. The two-column grid is sized by the longer
voice of each side, which keeps the aisle aligned in both rows. **Each state has its own shape,
not only its own colour** (WCAG 1.4.1): filled = Zusage, half-filled = Eventuell, empty outline =
offen, struck through = Absage. Colour is the second channel, so the picture survives
red-green blindness and grey printing. There are no count chips — the picture alone carries the
numbers, and the totals only feed its `aria-label`, computed from the
very same placed members; members with Stimme `N` are neither drawn nor counted. The layout logic is
the pure `intern/aufstellung.py`; `_aufstellungen_anhaengen()` in `views/termine.py` is the DB
half and needs two queries per page, for the first load and the infinite-scroll reloads alike.
The viewer's own square carries a `--brand` outline, every square a name tooltip.

**A missing answer blinks.** Has the viewer not answered an upcoming event, or only with
„Eventuell", the `--brand` outline of their own square pulses (`offen-puls`, `1.6 s`, `intern.css`) *and* the event's own
name in the list carries the same pulsing outline (`render_kurz` → `span.termin-offen`). Only
the name is framed, not the row: the marker belongs to the event, not to its date and
aufstellung cells. The span has no padding — it would push the name out of line with the
unmarked events; the outline sits outside the text via `outline-offset` instead. Both elements share **one** animation, which is what keeps them in step —
same duration, same easing, same start, and both are rendered in the same fragment (a reloaded
page or an htmx batch brings square and name together). The class comes from the
`meine_antwort_fehlt` annotation, which `termin_list` sets **only for upcoming events** — an
open answer to a past event is meaningless — and `render_kurz` gates it on `record.anwesenheit`
because events without an attendance poll have no aufstellung at all. The rest of the phase
stays visible (the outline fades out and in rather than switching between two states), so the
square remains recognisable as one's own; `prefers-reduced-motion: reduce` stops the animation
and leaves both outlines standing.

**Two narrow columns between date and name mark a public gig.** `TerminTabelle.render_auftritt`
fills the first one with a microphone when `Termin.extern` is non-empty; `render_lieder` fills the
second with a `.badge` pill carrying the number of Ablauf entries when `repertoire` is set and
entries exist. They are two columns rather than one so that icon and pill line up down the list.
The microphone's criterion is the
**raw** field — the very one `home()` lists by (`OHNE_ANKUENDIGUNG` in `intern/models.py`) — and not
the display filter `extern_html`, which drops pure whitespace; a lone space therefore marks the
event, exactly as it lists it on the homepage. The count arrives as a `Count("konzert")` annotation
from `termin_list`, one query for the whole page, and is deliberately **not** filtered on `lied`
so that it equals the pill on the termin page's card „Lieder". The calendar chip carries the same
microphone (`cal-chip-icon`, so the offcanvas day list inherits it — it copies the cell's
`innerHTML`), but only on the first day of a multi-day event; the chip's `is-konzert` colour still
follows `repertoire` alone and is independent of the microphone.

The termin detail page repeats it larger as the wide card „Aufstellung" right above
„Anwesenheit" (`_termin_aufstellung_karte.html`, `gross=True` → `.aufst-gross`, which only
overrides the `--aufst-*` size variables). The card has to follow every change of the answers:
`termin_zusage` and `termin_anwesenheit_update` attach the aufstellung too, and
`_termin_zusage.html` sends the card with `hx-swap-oob` next to `#attendance-section`. The admin
drag-and-drop editor does not go through htmx, so `anwesenheit.js` swaps `#aufstellung-section`
from the same response by hand.

That editor offers both gestures in both layouts — the wide table and the split tables below
768 px: drag (SortableJS; on touch only after a 200 ms hold, `delayOnTouchOnly`, so a swipe still
scrolls the page) and tap → target popover (`.att-move-picker`). Each layout used to have only
one of them, which left a tablet in the wide layout with drag alone and a phone with the popover
alone. The click a browser may fire after a drop is swallowed (`gezogenBis`).

A slim banner is shown site-wide in `base.html` (`_termin_banner.html`), directly below the
top bar and — deliberately — *next to* `<main class="content">`, not inside it: `.content` is the
scroll container, and a page that fills it (`.table-view`, `.forum-layout`, `.article-editor`,
`.history-view`, `.diff-view` all carry `height: 100%`) would overflow it by exactly the banner's
height, giving the page a second scrollbar beside the scrolling table body. Sitting outside also
keeps it clear of the full-bleed map (`.karte-wrap` is `position: absolute; inset: 0` in
`.content`), which used to cover it. It highlights the next upcoming event (`banner_termin` /
`banner_my_option`, computed in `config/context_processors.py`'s `project_meta`) with a
countdown, location and — when `anwesenheit=True` — the same quick Zusage buttons
(governed by `ZUSAGE_TRANSITIONS`). It is deliberately quiet: neutral surface with a hairline,
**no accent tint and no accent bar** (a rose brand turned the full-width band into an alert
strip on every page), the event name leads and the countdown trails the date line; below 640 px
the countdown drops so date and place fit without an ellipsis. The buttons POST to `termin_zusage` with a hidden
`source=banner` field, which makes that view render `_termin_banner.html` instead of the detail
widget (htmx swaps `#termin-banner`).

**All-day events are counted in calendar days, not hours.** An event entered without a time
sits at `00:00`, so Django's `timeuntil` would both measure against
midnight — „3 Tage, 14 Stunden" where „4 Tage" is meant — and treat the event as past from
00:01 of its own day. The rules live in `intern/terminzeit.py`, pure and clock-free so they are
testable as `SimpleTestCase`:

- `zeitraum_aus_eingabe()` turns the event form's four fields into `datum` / `datum_bis`. Date
  and time are separate at both ends and the time is optional at both: an end without a time
  sits at `00:00` and means its whole last day, an end time without an end date falls on the
  start's day. A time at one end only is refused — the event would be timed and end at the
  midnight before its last day — and so is an end before the start. The forms leave a time
  field empty for `00:00` rather than offering it.
- `countdown_text()` yields „heute" / „morgen" / „N Tage" for all-day events and falls back to
  `timeuntil` for events that carry a time, where hours are the useful answer. It keeps the
  non-breaking space `timeuntil` uses between number and unit.
- `kommende_q()` is the single definition of „upcoming" and feeds both `banner_termin` and the
  `offen_termine` badge — including the `answered` subquery, which would otherwise use a
  narrower definition and count an already-answered event as open forever. Besides the real
  future it admits today's all-day event (`datum` equals midnight of today) and an all-day
  event still running, up to and including `datum_bis` — the same reading as the month grid.
  Events *with* a time are unaffected and still leave the banner when they start.

The countdown is a template filter (`intern/templatetags/termin_tags.py`), not a value
precomputed in the context processor: `termin_zusage` re-renders the banner with its own
`banner_termin`, where a precomputed variable would still describe the event the context
processor picked. `zeitraum_bis` in the same module gives the date line the full span of a
multi-day all-day event, so „heute" is not paired with a start date in the past.

The banner is rendered with the `hidden` attribute and only revealed by a small inline script
at the end of `_termin_banner.html` — the dismissed state lives in `localStorage` and is
therefore not known server-side, so deciding before paint avoids a flash of a banner that is
immediately removed. That script removes the banner on that termin's own detail page (avoids a
duplicate widget) and when it was dismissed for the current login session: both the dismiss
button and following the banner link store the session key `banner_login` (exposed as
`data-login`) in `localStorage["termin-banner-dismissed"]`, so the banner reappears after the
next login when that value changes. `banner_login` is `"<pk>-<last_login timestamp>"` and is
computed in `project_meta` from `request.user` on purpose — reading `user.last_login` in the
template would break on detail views such as `mitglied_view`/`mitglied_edit`, which shadow
`user` with the member being looked at. The script sits *inside* `#termin-banner` so an htmx
`outerHTML` swap replaces it along with the markup; `intern.js` (`initTerminBanner`) keeps the
dismiss click handler and the same logic as a fallback.

Narrow screens only break the banner into rows where it has to: the three answer buttons get a
row of their own below ≤640px (`:has(.zusage-actions)`), and only then is the dismiss button
absolutely positioned in the top right corner. The answered state is a single „Zugesagt" pill
and stays on the first row; below ≤480px it drops its label (`.zusage-state-text`) and shows
the check alone, with the wording kept in `title`/`aria-label`. A second row for one pill would
make the banner tower over the page it only annotates.

## Calendar (month view)

`/intern/kalender/` (`termin_kalender` in `views/termine.py`, sidebar entry right after
"Termine") is a classic month grid (7 columns Mon–Sun) — not an agenda. Month is chosen via
`?jahr=&monat=` (defaults to the current month; invalid values fall back to it). The grid is
built with `calendar.Calendar(firstweekday=0).monthdatescalendar()`; the leading/trailing days
of neighbouring months are shown dimmed (`.is-outside`).

Events are loaded once with an **overlap** query (`datum__date <= grid_end AND (datum_bis >=
grid_start OR single-day in range)`) so multi-day events (`datum_bis`) that start before or end
after the grid are caught; each is expanded to one occurrence per covered day (a dict `{t,
mehrtaegig, start, ende}`), rendered as a connected band (`.is-span` chips bleed into the cell
padding, clipped by `.cal-day{overflow:hidden}`; only the start/end day is rounded,
continuation days show a `‹` marker) that wraps correctly across week and month boundaries.
Birthdays are active members with a set `geburtstag` **whose field is not hidden**
(`"geburtstag" not in user.private_fields`, no viewer/admin bonus — same for everyone) mapped
by `(month, day)`. Each event chip links to `termin_view`, each birthday chip to
`mitglied_view`. Group by `t.datum.date()` directly — `USE_TZ = False`.

Prev/next/"Heute" navigate via htmx: the toolbar + grid live in the partial
`_kalender_grid.html` (wrapped in `#cal-view` by `kalender.html`); an `HX-Request` renders only
the partial (swapped into `#cal-view`, `hx-push-url` keeps the URL in sync). Clicking any day
with entries opens a large offcanvas detail panel (`#cal-day-panel`, sibling of `#cal-view` so
it survives swaps): `kalender.js` clones that day's `.cal-day-detail` into the panel and shows
its German date label (`d.label` → `data-datum`); Esc/overlay/close button dismiss it.

**The panel also creates events.** Holders of `intern.add_termin` get the same `TerminForm` the
`/intern/termin/` add panel uses, rendered once into `#cal-day-panel` (below `.cal-panel-body`,
both inside the shared scroll box `.cal-panel-scroll`) — it lives outside `#cal-view` and thus
survives the htmx month swap, which is why `kalender.js` fills it per day instead of the
server: `form.reset()`, `datum` = the day's `data-iso`, and `next` = `location.pathname +
search`, i.e. the month currently shown. It sits collapsed behind a „Neuer Termin" button and
opens by itself on a day with no entries, where creating is the only thing left to do. For
those users **every** day opens the panel, empty ones included (`.cal-can-add` on `.cal-page`
supplies the cursor); without the permission the view renders no form and only days with
entries open.

`termin_add` honours that `next` (POST or GET) and redirects there instead of to `termin_view`,
guarded by `url_has_allowed_host_and_scheme` so it can't be turned into an open redirect;
`termin_edit.html` re-emits it as a hidden field so an invalid form keeps the way back. The
toggle relies on the `hidden` attribute, so `.cal-add-open[hidden]` must state `display: none`
explicitly — `.btn` sets `display` and would otherwise win over the UA default.

On desktop the cells show the chips inline; below 768px they collapse to coloured dots
(`--brand` = event, `--cal-geb` = birthday) and the panel is the readable view. The whole month
grid fills the viewport height — `.content:has(.cal-page)` becomes a flex column so the grid
(with `grid-auto-rows: 1fr`) shares the space with the next-event banner without a scrollbar.
CSS lives under `/* === Kalender === */` in `intern.css`; birthdays use the `--cal-geb` /
`--cal-geb-bg` tokens (green, distinct from the pink event colour) and weekend day
numbers/headers use `--cal-weekend`, which is deliberately the neutral `--t2`: red is reserved
for destructive actions and errors. All with dark-mode values.

## Design tokens and colours

All colours use CSS custom properties defined in `:root` (light mode). Dark mode is a
`[data-theme="dark"]` block that overrides all colour tokens. When adding new colours, always
use CSS variables and add dark-mode values; avoid hardcoded hex values in component styles.
`intern/startseite/statisch/startseite.css`, the public homepage, is the one stylesheet outside this
rule — it has its own token block and follows `prefers-color-scheme`; see „Public homepage" below.

**Spacing and shape are on a grid.** `gap` and `padding` use a 4 px grid — 2, 4, 8, 12, 16,
20, 24 … — with 2 px only for optical half-steps; odd values (1, 3, 5, 7 … px) do not appear.
Radii come from four tokens: `--r-xs` 2, `--r-sm` 4, `--r` 8, `--r-lg` 12; `999px`/`50%` are the
pill and circle forms. A new value is a decision, not a local measurement.

**Page geometry** is one left axis — the sidebar edge — with capped widths, carried by the
`--page-max` custom property that the page class sets on `.app-main`: lists, the forum list, the
calendar, the gallery, the forum search and the conference room at `--content-max` (1400 px); detail
pages, the configuration and the release notes at 1100 px; article view, article editor and the
forum detail page `/intern/forum/<id>/` at 824 px (720 px of text plus its padding). Nothing is
centred, so the left edge does not move when a list opens a detail page; on a 1920 px screen the
cap is what keeps a table from drifting apart across the full width. The map stays full-bleed on
purpose — its `--page-max` is `none`, so top bar and banner run full width too. The top bar, the
next-event banner and the fixed action bars (`konfig-apply-bar`,
`perm-apply-bar`) end with their surface and hairline at the same `--page-max`, so title and
actions end on the page's right edge too.

**Touch devices get larger targets.** `@media (pointer: coarse)` raises nav rows to 44 px,
Zusage buttons to 40 px and the topbar icons to 38 px; below 768 px the table rows grow to
`padding-block: 12px`. WCAG 2.5.8 asks for 24 px, 44 px is the comfortable size — the old 30–35 px
rows were below both. The three Zusage buttons share the row as equal columns (`flex: 1 1 0`,
capped at 420 px), so the third option no longer drops into a line of its own on a phone.

The accent colour is the one exception worth calling out explicitly: never hardcode the default `#2b6cb0`
(or the old `#c14468`) in component styles — always reference `var(--brand)`, one of its
derived tokens (`--brand-dark`, `--brand-light`, `--brand-ring`, `--brand-text`), or a fresh
`color-mix(in srgb, var(--brand) X%, transparent|white|black)` expression, so a `BRAND_FARBE`
override (see `_brand_boot.html`) reaches every surface that uses it.

`--brand-dark` and `--brand-text` are the same tone in the light theme and **differ in the dark
one** — the accent as a *surface* (a button fill carrying white text) and the accent as *text on a
card* pull in opposite directions: lightening the surface costs its white label, darkening the
letter loses it on the dark card. This is the same split the voice palette makes with
`--stimme-X` and `--stimme-X-text`. Use `--brand-text` for every brand-coloured letter on a
surface (`--brand-dark` there was 2.7:1 on `--bg-card`); `--brand-dark` stays for fills and for
lines, which may be quiet.

**Status ("Ampel") colours** — the green/yellow/red used by the attendance badges
(`.att-count`, `.aufst-{yes,maybe,no}`) and the Zusage widgets (`.zusage-state-*`, `.zusage-btn-*`)
come from one token family:
`--status-{success,warning,danger}-{bg,text,border,solid}`. `bg`/`text`/`border` are the soft
surface, `solid` the strong fill used on hover/active; the dark-mode block redefines the first
three, so those components need **no** `[data-theme="dark"]` rules of their own — only the
neutral "keine Angabe" state does. Destructive buttons use `--error-solid` /
`--error-solid-hover`; do **not** reach for `--error-bg` there, that is a pale surface colour
and carries no white text.

**Categorical palette** — the permission categories
(Artikel/Forum/Dateien/Orte/Termine/Repertoire/Mitglieder) use `--kat-1..6`, with the
dark-mode block redefining all six. The category „Termine" is the accent colour
(`var(--brand)`, not a `--kat-*`), so a `BRAND_FARBE` override reaches it too. Tints are
written inline as `color-mix(in srgb, var(--kat-N) X%, transparent)`; the permission column
tints (`.perm-col-cat-*`) keep their light/dark opacity difference (5 % light vs 8 % dark)
via explicit `[data-theme="dark"]` rules, while the `.perm-cat-*` colour bar needs none,
because it uses the full-tone token that the dark block already overrides.

**Voice palette** — `--stimme-{s,a,t,b}`, a family of its own. The voices used to share
`--kat-*`, which cost them both ways: three of the six tones sat inside a 40° arc of the hue
circle, so at the 7 % row-tint opacity Tenor and Musiker were 3.7 sRGB units apart — nothing —
and the shared tokens meant the voices could not be retuned without moving the permission
matrix with them. The replacement is built in OKLCH for two properties at once: even hue
spacing (smallest pair distance 100) **and** a lightness ladder falling monotonically from
Sopran to Bass (0.282 > 0.201 > 0.171 > 0.090), so the pitch order survives red-green
colour blindness, greyscale printing and a bad projector. Alt is deliberately *not* on
`var(--brand)` any more: against a full-tone bar a choir setting `BRAND_FARBE` to teal would
render Alt and Tenor identical. Chorleiter and Musiker are roles, not voice types, and get
the neutral `--t4` rather than a hue of their own — which also keeps the hue circle from
crowding again.

Each tone comes with a derived `--stimme-X-text` (`color-mix(… 80%, black)` in light, the
tone itself in dark, following `--brand-dark`), because a Sopran bright enough for the
lightness ladder is too bright to be text on white. All four text variants clear 4.5:1 in
both themes.

**The voices are carried by a bar, not a surface.** In the member list the row stays neutral
— `.mitglied-table` is back in the zebra striping — and `.row-stimme-*` sets a local
`--stimme-farbe` that `td:first-child` paints as `box-shadow: inset 4px 0 0`. A box-shadow
draws over the cell background, so zebra, hover and the row-fresh animation need no special
rules, and `.row-inactive` keeps winning for free because it simply never sets the variable.
When the list is sorted by voice, `tabelle.js` merges equal voices into the vertical
`.stimme-merged-cell`, which tints itself at 16 % of the same variable. The narrow permission
column in `aufgaben.html` keeps a surface tint (`.perm-stimme-*`): it is vertical and narrow,
where a bar would have nothing to delimit. Both palettes are domain-fixed
(soprano/alto/tenor/bass are not a per-choir setting) and not exposed in `Konfiguration`.

**The voice follows the member to their page.** The setter rows are the single place that maps a
voice to a tone, so they carry a second selector (`.row-stimme-s, .stimme-s`, and so on) rather
than a second table: one setter, four consumers — the list bar, the member page's edge, the
portrait ring and the topbar pill. That page is *not* a card: it follows the `.detail-page` /
`.detail-cards` pattern of its thirteen siblings, and its accent is the list bar one level up —
`.detail-page.member-voice` carries `border-left: 4px solid var(--stimme-farbe)`, damped to 55 %
in the dark theme, with the portrait wearing a 3 px ring in the full tone inside `.detail-icon`
(the one place with no text on it). No surface takes the tone: a full-tone *surface* fails
contrast (white on Sopran 3.2:1, on Alt 4.2:1; black on Tenor 4.4:1, on Bass 2.8:1), and tinting
sections would turn the accent into decoration.

The card went because of its *shape*, not its colour: a card claims four visible corners, and this
page is longer than the scroll area, so its top and bottom edge were never on screen at once — the
white block with its corners scrolled away read as broken, and its `margin: 20px auto` lived
*inside* the scroll area, so the gap above it vanished after one wheel turn. The page edge has
neither problem: it belongs to the container, so it scrolls with the content and never
re-establishes a gap. `padding-left: 20px` plus the 4 px edge keeps the first card on exactly the
same x as `mitglied_edit.html`'s. Its fallback is `transparent`, not `--border`: a 4 px grey page
margin would be a design element without a statement, and „no tone, no marker" is the rule the row
and the pill already follow. The grid is what makes the page short — halving the stack took it from
1256 px to 909 px (the map's own card uses the 250 px `min-height` of `.detail-map` instead of a
handed-down 400 px), but a grid row also stretches to its tallest member, so the two song lists are
`detail-card-wide`: 92 songs in half a column had doubled the height *and* stretched Personalien
into an 825 px box holding four rows.

The `(S)` that used to ride along inside `seitentitel` is now a `.stimme-pille` in the topbar's
`topbar_after` slot, beside the title instead of inside it — `.top-bar .title` has
`text-overflow: ellipsis`, so a long name used to eat exactly that letter. It wears the tone as
its surface and `--bg-card` as the letter, the reverse of what a pill would use on a coloured
bar: the topbar is `--bg-card` in both themes (`--tb-bg`), where a card-coloured pill would be
invisible. Contrast is direction-independent, so the documented 4.5:1 pair holds either way
(light 4.7–9.8:1, dark 7.4–10.2:1). The letter is template text rather than generated content,
so a stray legacy code (`"X"`) still prints one and screen readers keep it. Roles take `--t3`
where their text in the list takes `--t4` (4.3:1 on the tint of the merged strip): a line may be
quiet, a letter may not. `stimme = "N"` gets no pill at all — no tone, no marker — matching
`tables.py`, which gives such rows no class and is why there is no `.stimme-n`.

## Explanation tooltips

A small info icon whose bubble explains what an option means and what it does. Two rules make
it work:

- **The text lives as `help_text` on the model field, never in a template.** The form inherits
  it for free, and display-only pages read the same string. `Termin.repertoire`,
  `Termin.anwesenheit` and `Termin.extern` are the current users — each has effects a member cannot
  guess from the word alone: `repertoire` brings the card „Lieder", `anwesenheit` the Zusage
  buttons, and `extern` decides the entry on the public homepage *and* the gig-reminder mails
  (see `docs/startseite.md`). `extern` is also the one field whose content is rendered as HTML —
  `extern_html` in `intern/templatetags/termin_tags.py` turns its line breaks into `<br>`, strips
  `style` attributes and rewrites `<h1>`–`<h3>` to `<strong>`, and is explicitly not a sanitizer
  („Trust boundary" in `docs/technical-debt.md`).
- **One component, two entry points.** `{% hilfe form.repertoire %}` takes a `BoundField`
  inside a form; `{% hilfe "Termin.repertoire" %}` takes a `"Model.field"` string on a display
  page (`intern/templatetags/ui_tags.py` → `_hilfe_icon.html`). A wrong field name raises
  rather than rendering an empty icon.

`tooltip.js` keeps a single `.hilfe-bubble` on the body and hangs **delegated** handlers off
`document` for `[data-hilfe]` — the calendar day panel is filled by `kalender.js`, the termin
banner is swapped by htmx and table rows arrive by infinite scroll, so an init-time
`querySelectorAll` would miss them all. It shows on hover (200 ms), on `:focus-visible`
(keyboard only — a mouse click would otherwise open and immediately re-close it) and on tap,
which is the only way touch devices reach it at all; that is why the plain `title` attribute
used elsewhere was not enough here. The bubble is `position: fixed` because `.table-container`
and `.cal-panel-scroll` scroll internally and would clip an absolutely positioned one.

Two traps when placing the icon: it must stay **outside** a checkbox `<label>` (inside, a click
on it toggles the checkbox), and where the surrounding template also renders `help_text` as
`<small>` (`table.html`'s generic add panel) that branch must be limited to non-checkbox
fields, or the same sentence appears twice. The attribute is `data-hilfe`, not `data-tooltip`,
because `gruppen.html` still carries its own page-local tooltip on the latter — moving it onto
this component is an open cleanup (its bubble also references `--border-strong`, a token only
defined on `.perm-matrix-wrap`, so it renders without a border).

## Symbols

The icons of the interface are inline SVGs on a 24-unit grid with a `currentColor` stroke. The
width is chosen per optical size — 2 at 16 px, 2.5 on the 12–14 px marks inside buttons, 1.7 on
the 18 px file-type icons, 3 on the oversized error-page icon — so that the drawn line looks the
same at every size. What is wrong is a *missing* stroke width, not a different number. They live once in `intern/symbole.py` — 47 in all, the whole navigation
included — and reach a template through
`{% symbol "trichter" class="toolicon" %}` (`intern/templatetags/ui_tags.py`). Every other
attribute goes onto the `<svg>` as given (`width="14"`, `stroke_width="2.5"`, `aria_hidden="true"`
— an `_` becomes `-`, `None` drops a default), and an unknown name raises. Articles use the same
list through `{symbol:…}` (`docs/articles.md`).

`SymboleTest.test_vorlagen_kopieren_kein_symbol` fails when a template carries one of these
symbols as its own `<svg>` again. JavaScript strings are the exception: a script that builds an
icon (the Zusage check in `aufgaben.html` and `gruppen.html`, the edit pencil in `karte.html`)
keeps its markup, because the tag's output does not belong inside a JS literal. What is left
inline is the set the registry does not cover yet — error pages, a few page-local menu icons;
a new icon that a help text should be able to show goes into `SYMBOLE` instead.

## Theme boot

The inline `<script>` that sets `data-theme` before paint lives in exactly one place:
`intern/templates/_theme_boot.html`. Every standalone page includes it right after its
`intern.css` link and before any visible markup — `base.html`, `dialog.html`,
`mitglied_public_base.html`, `datenschutz.html` and the five error pages. Put it anywhere later
and the flash of the wrong theme comes back. The script only **reads** `localStorage["theme"]`,
falling back to `prefers-color-scheme`; it never writes.

Writing is the toggle's job alone (`initTheme` in `intern.js`, `apply(theme, persist)`): the
initial call passes `persist = false`, only a click persists. That distinction matters —
persisting on load would freeze whatever the system happened to prefer on the first visit, and
a later OS switch would have no effect. While nothing is stored, a `prefers-color-scheme`
change listener follows the system live.

The same script applies the **font size**. Ctrl+mouse wheel has no counterpart on phones: the
app shell (`html, body { height: 100%; overflow: hidden }`) turns pinch-zoom into panning
without reflow, and the installed PWA (`display: standalone`) has no browser zoom menu. So
Einstellungen → Schrift in the sidebar offers 90 · 100 · 115 · 130 · 150 %
(`initSchriftgroesse` in `intern.js`). The factor is stored per device as
`localStorage["schriftgroesse"]` — the key is removed at 100 % — and set as `--schrift-faktor`
on `<html>`, where `intern.css` computes `font-size: calc(14px * var(--schrift-faktor, 1))`.

This only works because every font size hangs off that root: the five steps `--fs-2xs` (11),
`--fs-xs` (13), `--fs-sm` (15), `--fs-md` (17) and `--fs-lg` (20) in `:root` hold
`calc(Nrem / 14)` (identical to `Npx` at 100 %). Every rule — and every template `<style>`
block — takes one of them, never a literal and never `px`; mail templates are exempt. The
ladder is closed: a new size is a decision, not a local value. Only text scales — paddings and
icons stay in `px`. `--sb-width` and the submenu height grow along
(`min(calc(232rem / 14), 85vw)`). A fixed `px` width next to text that must fit, such as the
rotated column heads of the permission matrices, needs `rem` as well. Check new layouts at
150 % on a 390 px viewport.

Rejected alternative: CSS `zoom` on `<html>` would scale `100dvh` past the screen edge and put
Leaflet, SortableJS and the fixed popovers out of step with pointer coordinates.

**Auth pages** (`dialog.html` → `login.html`, `register.html`, `register_success.html`,
`reset_confirm.html`) are themed like everything else: they load `intern.css`, carry
`class="join-page"` on `<html>`/`<body>` and reuse the `.join-wrap`/`.join-card`/`.join-header`
shell of the public join pages. `login-style.css` loads *after* it and holds only what
`intern.css` does not cover (narrower card, the `<h1>` that sits outside `.join-header`,
full-width submit button, `helptext` sizing for `{{ form.as_div }}`) — tokens only, no hex
values. Form fields, labels, buttons, error boxes (`.error`, `ul.errorlist`) and the
password-strength meter all come from `intern.css`.

## Maps

Map pages use Leaflet, and everything they share lives in
`intern/static/intern/js/osm-map.js`. Both are pulled in by
`{% include "_leaflet_assets.html" %}` inside the `extra_js` block of the four templates that
show a map (`karte.html`, `mitglied.html`, `ort_detail.html`, `termin.html`) — **not** by
`base.html`: 147 KB of JavaScript plus a render-blocking stylesheet on every page, for four
pages. A new page with a map has to include that partial, otherwise `L` is undefined.

Leaflet, Dropzone, SortableJS and LiveKit's `livekit-client` are served from
`intern/static/intern/vendor/` at a fixed version rather than from unpkg/jsdelivr/cdnjs. The
first three are global; `livekit-client.umd.min.js` (2.26.3) is loaded only on the conference
room page. The CDN files used to block the first
paint of every page behind a foreign connection, `dropzone@5` and `sortablejs@latest` were
redirects with a short cache lifetime, and every visit handed a member's IP to a third party —
which the privacy policy now rules out in „Sichtbarkeit Deiner Daten im Portal". Under
`/static/` nginx serves them with a one-year `immutable` cache. To upgrade one, drop in the new
file; nothing else changes.

What `osm-map.js` does:

- It patches `L.TileLayer.prototype.createTile` to set `referrerPolicy = "origin"` —
  OpenStreetMap's tile servers reject requests without a `Referer` header. Per-page map code
  must not re-add this patch.
- `window.CantorMap` holds the pieces every map needs: `tiles(map, opts)` (the `/tiles/…` layer
  plus attribution — never call `L.tileLayer` directly, or a server change misses one map),
  `pin("ort"|"mitglied")` (the `.karte-pin` divIcons, colour and SVG defined once), `esc(s)`,
  and `init(el)`/`initAll()`.
- **Detail-page maps are declarative.** `{% include "_leaflet_map.html" with lat=… lng=…
  popup=… %}` renders only a `[data-osm-map]` container; `initAll()` builds the map from its
  data attributes on load. Parameters: `lat`, `lng`, `zoom` (default 15), `popup` (first line),
  `popup_ort` (an `Ort` whose address is appended as further lines), `pin`, `map_id`, `hoehe`.
  Always pass a `pin`: without one Leaflet draws its default marker and looks for
  `marker-icon.png` next to `leaflet.css` — which `ManifestStaticFilesStorage` serves hashed, so
  Leaflet's path detection fails and the image 404s relative to the page (works under
  `runserver`, breaks in the container).
  Popup text travels as plain text with `&#10;` line breaks and is escaped in JS — no
  `escapejs` in a template, no HTML from the DB. Used by `ort_detail.html`, `termin.html` and
  `mitglied.html`.
- `karte.html` keeps its own init (layer groups, live locations, search) but takes the tile
  layer and both pin icons from `CantorMap`.

## Audio player: one engine, several displays

`initMiniPlayer` in `intern.js` owns **the** playback — one `HTMLMediaElement` at a time, in the
closure variables `audio`, `queue`, `queueIndex`, `aktuellerItem`. Everything else is a display:

- the floating `#mini-player` from `base.html`, present on every page;
- the `.wiki-player` video bars a wiki article embeds in its text (`docs/articles.md`). Audio
  in an article has no bar: its `.wiki-audio` figure only starts the queue, and the mini-player
  is its display.

The bars deliberately reuse the mini-player's `.mp-*` classes, which are defined **without** a
`.mini-player` ancestor — only the positioning lives on `.mini-player` itself. Keep it that way.

`leistenRendern()` walks `document.querySelectorAll(".wiki-player")` afresh on every render
rather than keeping a registry. That is what makes the bars survive htmx swaps without a hook,
and it means no state ever points at a removed node. Playing, progress, times and the enabled
state of prev/next all come from that one function; it is called from `loadTrack`, `stop` and the
`timeupdate` / `play` / `pause` handlers, so every path through the engine ends up there.

Video plays **in** the engine: `loadTrack` looks for the `<video>` of a matching bar
(`medienElement()`) and adopts it instead of building `new Audio()` — same API, so nothing below
changes, and video stays part of the same queue. While such an adopted `<video>` plays,
`loadTrack` hides the mini-player — the bar is already the controls, a second set would be
redundant; the next audio track in the queue opens it again. Because that element outlives the track, its
listeners are bound with an `AbortController` (`trackAbbruch`) and dropped on the next load;
`new Audio()` used to take its listeners with it.

Two exclusivity guards: `loadTrack` pauses the previous element, and a capture-phase `play`
listener on `document` silences the engine when anything else on the page starts — an
`<audio controls>` produced from an external URL in wikitext, say. `play` does not bubble, hence
capture.

Trigger paths are separate on purpose. `.audio-btn` (repertoire table, `titel.html`, the folder
context menu) plays a single track and clears the queue; the bars' own delegated listener and the
one on `.wiki-audio-start` call `artikelQueueStarten()`, which reads every bar and audio figure
in the `.wiki` container in document order and
starts `playQueue(items, false, index)` at the clicked one. Building the queue from the DOM
instead of a `json_script` mirrors exactly what the reader sees — old article versions included —
and spares the view a second pass over the wikitext.

## Uploads

There is no upload without a target. A page takes a drop over its whole content area only where
the view sets `upload_content`: the folder browser with write access (the root only for
`intern.manage_folder_permissions` — the one zone that may file at the top level, and the upload
card then asks to move the file), an article with write access, a forum, a song for holders of
`intern.change_lied` and one's own profile. `base.html` renders the topbar icon `#uploadBtn` (and
its hidden file input) only under that flag, and `intern.js` builds the page Dropzone `appMainDz`
on `#app-main` only then: overlay, icon and dropzone come and go together, there is no second
condition. Every other page has neither. `upload` in `views/files.py` still enforces folder write
access and the root rule on its own, and refuses a `lied_id` without `intern.change_lied` with a
403 rather than filing the file elsewhere.

The same view context names the target: `upload_folder_id` (empty means the root, which only the
root page may send), `upload_folder_name` for the icon's tooltip and the upload card, `upload_artikel` for the article version bump, and `upload_avatar` on one's own
profile, where a dropped image is uploaded only after the dialog „Als Profilbild setzen?“ and then
becomes the member's avatar. Uploads on an article's page and one's own profile reload the page
when the queue is done; the folder browser refreshes its table instead, and a forum upload leaves
the message box in place, its link appended to the text.

The smaller zones each name their own target and share one helper, `kleineAblage()` in
`intern.js`: `[data-termin-dateien]` on the event page (sends `termin_id`, reloads), the drop area
of the article editor `[data-artikel-ablage]` (uploads into Wiki-Anhänge with `feld=1` and puts
`[[Datei:…]]` at the cursor through `window.wikiEinfuegen`, nothing saved until „Speichern“), and
on the repertoire list every row `tr[data-lied-id]` (sends `lied_id`, reloads). The rows are armed
only where `titel_list` sets `upload_lied_zeilen` (holders of `intern.change_lied`, printed as
`data-upload-lied-zeilen`) and never on coarse pointers, where dragging does not exist. A zone
— the page zone included — reloads only when every file arrived and no other zone of the page is
still uploading (`alleZonenFertig()`), so an error stays visible on the card and one row's reload
does not cut off another row's upload. A file dropped where no zone takes it is swallowed by a
document-level guard rather than opened by the browser, which would discard unsaved input; the
guard steps aside for any handler that has already accepted the drop (`defaultPrevented`). The Medien cards of a
song's page and edit page have their own zone in `medien.js` (see below). All zones register in
`window.internUploadZonen`, which `upload-progress.js` hooks so the progress card covers them too
— one card, one count for the page; zones made later (rows loaded by the infinite scroll) hook
themselves through `window.uploadKarteHaengen`.

Where a page zone and small zones meet — only the folder browser, whose subfolder rows take a
dropped file for that subfolder — the overlay steps back while the pointer is over a small zone
(`#app-main.drag-active:has(.dnd-file-over, .dz-drag-hover)`), so it never claims a drop that goes
elsewhere. Dropzone and the row handler both stop the event, so nothing is uploaded twice.

The field dropzones (`initFilerDropzones()`, which replace filer's widget for the avatar and the
forum picture) upload straight into their field's folder: the view passes
`feld_ordner = {field name: folder id}`, `base.html` prints it as `json_script` `#feld-ordner`.
They send `feld=1`, so the upload takes a free name („x (2).pdf“) instead of becoming a revision
of a file already there. A field
dropzone is tappable and says so („Antippen oder Datei hierher ziehen“) — on a phone it is the
only way in; the picture fields (`avatar`, `bild`) accept `image/*`, which opens the gallery or
camera. Each upload is removed from Dropzone's count afterwards, so a second file replaces the
first instead of hitting `maxFiles: 1`.

### The Medien cards

A song's files hang on role rows (`LiedDatei`), not on columns, so the detail page shows them as
one list: roles first in register order, then — under their own heading „Weitere Dateien im
Lied-Ordner“, set off by a line and muted — whatever else lies in the song folder under its file
name (`_medien()`). Every row starts with a 32 px preview that opens the file: a thumbnail for
images, PDFs and DOCX (the same set as the folder browser), else the type icon from
`tables.datei_symbol()`, which the browser's type column uses too. Every audio or video file
(`medientypen.medientyp()`, MIME type with the extension as fallback) gets a play button, with or
without a role: audio plays in the mini player (role-less files with the song id `d<file pk>`), a
video in the page's dialog `#medien-video-dialog` (`medien.js`), so it plays with its picture —
its button carries `data-video-url`, which keeps the player's `.audio-btn` handler away. Closing
the dialog stops the video. The edit page shows neither. Both Medien cards carry the page's only zone, one `ablage()` in `medien.js`
that sends `lied_id`: every file lands under its own name in the song folder, without a role —
nothing is guessed from name or extension. The detail page reloads when all files arrived; it has
no page-wide zone and no topbar upload icon.

The edit page lists one row per file with its real file name (`_medien_dateien()`); its zone
appends a new file as a row without reloading, and the card is where roles are wired by hand. A role is held once per song and **a file carries at most
one role** — `liedablage.rolle_setzen()` frees the file's other role. A chip is dragged from its
file onto another (or tapped, then the target file tapped); the role the target held returns to
the tray of free roles, and dropping a chip there or pressing its × releases it. Each row can also
be renamed in place and deleted after a confirmation — rows whose file lies outside the song folder
(older data, or moved in the browser) say „liegt woanders“ and only let their role go; the song owns its folder, so
`intern.change_lied` is enough for both, inside that folder only. Every action is one POST
(`titel_rolle`, `titel_datei`) whose answer updates the card in place — the form next to it is
never reloaded. A rename onto a name already taken is refused (409); merging into the other file
stays with the folder browser and its dialog.

## The top bar

`base.html` renders a page's actions into `.topbar-actions`: one grey icon each, no label.
`.topbar-sep` divides them into four groups — navigation (home, view, edit, back) | tools
(search, play, download, add, filter, columns) | file actions (delete, new folder, upload) |
administration (history, permissions, help). „Löschen" carries `.toolicon-danger` and turns red
only on hover, so it no longer weighs as much as „Filtern". Every icon link repeats its `title`
as `aria-label`, because a `title` alone is not a reliable accessible name.

Below 768 px `js/topbar-menue.js` moves every action without `data-topbar-bleibt` into a „…"
menu built from the `.dl-trigger`/`.dl-menu` components. The menu shows icon **and** label — a
touch device has no tooltip, so a bare icon there is a guess. The original anchors stay in the
DOM and are only hidden, so their `onclick` handlers and URLs keep working; resizing back to a
wide window restores them. Only navigation and „Bearbeiten" carry `data-topbar-bleibt`.

## The list pages' script

`intern/static/intern/js/tabelle.js` carries what every list page needs: the infinite scroll,
„Neuer Ordner" in the folder browser, the merging of equal voices when sorting by `stimme`, and
the click that opens an image in the gallery. It used to sit in `table.html` as inline
`<script>` blocks — about 9 KB going over the wire with *every* list page; now it is fetched
once and served from `/static/` with the one-year cache. Each part checks for its own anchor
and returns when there is nothing to do, so loading it on a page without a table is harmless.

The two URLs that came from the template live on two empty elements, `#ordner-anlegen` and
`#galerie-link` (`data-url`), the same way `notify.js` reads its values off `<body>`. A new
part of the script needs its own anchor; do not put a `{% url %}` back into the JavaScript.

## Infinite scroll

List views load further rows through `views/_pagination.py`: `parse_offset(request)` reads
`?offset=` (never negative, never raises, capped at `_MAX_OFFSET`), `ist_nachladen(request)`
recognises the `X-Requested-With` fetch, and `nachlade_antwort(template, context, has_more,
next_offset, request=None, **extra)` renders the row fragment and returns the JSON the sentinel
script expects (`html`, `has_more`, `next_offset`, plus any `extra`). Pass `request` only when
the fragment really needs the context processors — otherwise they (and their termin-banner
queries) run on every scroll. `paginate_ordered()` applies `?sort=` before slicing.

The contract is not tied to tables: `/intern/changelog/` loads whole *release sections* through
it (`charge()` in `intern/auslieferungen.py`, two sections per batch), and `paginate_ordered()` is
simply not used there — the sections are a list, so the slice is a `liste[a:b]`.

## Release notes (Änderungen)

`/intern/changelog/` shows `CHANGELOG.md`, which travels inside the image. One card per release:
the version as the heading, the date as `d.m.Y` text — no month names, the house left those
behind in `replacements.format_datetime` — and below that the entries, **grouped by the kind of
change** (`### Hinzugefügt`, `### Geändert`, `### Behoben`, …) exactly as the file groups them.
The group heading is a small uppercase label; a group without a name — entries written before the
first `###` line, or a file without any — gets no heading, its list follows the card header
directly. A bullet may consist of several paragraphs: a blank line in the file separates the
paragraph, not the bullet.

The release that is running — `laufende_kennung(settings.VERSION, …)`, the **longest** section
token that the `git describe` string equals or starts with, so `v1.0.0-rc4-3-g7c8b717` finds
`v1.0.0-rc4` and not a `v1.0.0` — carries a 3 px `--brand` edge on the left and the badge
„Deine Version". Nothing else is marked: the list runs newest first, so everything above it is
newer by definition, and a second badge would only repeat the position. Without git (development,
`CantorHub v0.<n>`) there is no match, and therefore no marker rather than a wrong one.

The file is not Markdown in general: `intern/auslieferungen.py` decomposes exactly the constructs
it uses (`##` release headings, `###` change groups, `- ` items with hard-wrapped continuation
lines, inline `` `code` `` , `**bold**`, `*italic*`) and escapes first, then inserts its fixed
tags — the same order as `apply_replacements`. The change groups are three hashes, never two:
`## Added` would be read as a release heading, and the card would appear in the portal without a
date. `ChangelogTest` guards the same file for the `update` hook; `AuslieferungenDateiTest`
cross-checks the two decompositions and keeps every entry to three sentences, so neither the
duplicate patterns nor the writing rule can drift apart silently.

## Video conference („Konferenz“ in forums)

A conference belongs to a forum and is entered only through its button. `forum.html` overrides
`topbar_after` with a POST form to `/intern/forum/<id>/konferenz/`, rendered only when
`video_bereit` is set (`config/context_processors.py` → `get_video_zugang()`). Its label is
`Konferenz (N)` (active participants of this forum, computed in `views/forums.py`); the `title`
tooltip lists their names. There is no sidebar entry, no global poll, no popup and no ringtone.

The room page `konferenz.html` is reached after the button entry. It loads
`livekit-client.umd.min.js` (only there) plus `konferenz.js` and `json_script` client data. The
page has a large area `#konferenz-bildschirme` for shared screens, a grid
`#konferenz-kacheln` for camera tiles (`minmax(min(100%, 200px), 1fr)`; stage `--video-bg`,
name overlay `--video-text`) and a sticky control bar with exactly four buttons: Mikrofon,
Kamera, Bildschirm (hidden unless `getDisplayMedia` exists, i.e. on phones/tablets) and
Verlassen; a conditional **Ton einschalten** fallback appears only when the browser blocks
audio. The toggles carry `aria-pressed` (icon swap via `.konferenz-icon-an/-aus`, active state
tinted with `--brand`/`--brand-text`); the bar wraps and gets 44 px touch targets under
`pointer: coarse`. Camera starts off, microphone on, screen share off.

`konferenz.js` renders one camera tile per participant and a large tile per
`screen_share` track, toggles the devices, calls
`localParticipant.setScreenShareEnabled()`, sends the 10 s heartbeat to
`/intern/forum/<id>/konferenz/ping/` and returns to the forum on leave, disconnect or revoked
access. When `VIDEO_TURN_*` is configured, the page JSON carries `ice_servers` and
`konferenz.js` passes them as `rtcConfig.iceServers`; ICE still tries the direct path first
and uses the relay only when needed. See `docs/video.md` for endpoints and the external
LiveKit service; `notify.js` is unchanged and independent.

## The filter builder

The lists on `table.html` do not use a fixed field per criterion. Their filter is a
**chain of conditions**: any number of them, each with its own connector (`und`/`oder`) and its
own negation. That is what makes „in Gruppe A und in Gruppe B und nicht in Gruppe C" or „Hymne
und A cappella und nicht Aufnahme" expressible — a `ModelMultipleChoiceFilter` always ORs its
values and used to appear only once.

- **The standard set: every list on `table.html` has a registry and a column choice**, and
  gets both from one call. The table derives from `tables.Spaltenwahl` — `spalten_vorgabe`
  (the columns without a stored choice, `None` = all), `spalten_verwalter` (columns only
  `intern.change_user` may choose and see), `spalten_umdeuten()` (map an old stored choice to
  today's names), `counter_offset` and the choice panel's entries (`spalten_auswahl()`). The view
  builds its queryset and calls `views/_tabelle.tabellenseite(request, Tabelle, qs,
  baukasten=…)`, which filters, picks the columns (own row → global row in
  `TabellenPreferenzen` → `spalten_vorgabe` → all), sorts, slices and answers an
  infinite-scroll fetch; the view returns `seite.antwort` if there is one and adds only its own
  keys to `seite.kontext`. Its hooks: `namen` (labels for the chips, a dict or a function of the
  conditions), `nach_filter` (what is applied after the chain — the repertoire's `konzert`),
  `seite` (attach per-page data in one query — roles, line-ups), `probe_kwargs` /
  `tabelle_kwargs`, and `seitengroesse=None` for a list without paging. The folder browser is the
  one table outside this set: a file manager with a selection column and its own data source.
- **Machine and registries.** `intern/filterbau.py` is the machine and knows no field: the
  class `Baukasten` parses (`lese_bedingungen()`), builds the `Q` (`baue_q()`), applies both
  (`aus_daten()`) and prepares the topbar display (`kette()`), all without database access so a
  `SimpleTestCase` can pin them (like `verwendung.py` or `mitgliedschaft.py`). It also holds the
  building blocks every registry uses: the operator sets `TEXT`, `DATUM`, `AUSWAHL`, the
  yes/no pair `paar()`, `mehrfach_texte()` and the factories `text_feld()`, `datum_feld()`,
  `auswahl_feld()`, `schalter_feld()` (a fixed switch) with `bool_q()`; a field only one list
  needs is still written as a `Feld`. The fields live in one registry per list,
  `filterbau_<liste>.py`, each a `Baukasten` instance: `MITGLIEDER` (`filterbau_mitglieder.py`),
  `TITEL` (`filterbau_titel.py`), `AENDERUNGEN` (`filterbau_aenderungen.py`: date, user —
  including „System“ for entries without one —, the user's group, area — including
  „Gruppenzuordnung“ — and action; it replaced the last `FilterSet`), `ORTE` (`filterbau_orte.py`, text fields plus the fixed
  switch „Karte“ — has coordinates or not), `TERMINE` (`filterbau_termine.py`: search, date,
  location; fixed switches for a public announcement — the same `OHNE_ANKUENDIGUNG` set the
  homepage lists —, „Konzert“, a running order and attendance; `past` stays a fixed parameter
  that `traeger` carries), `ARTIKEL` (`filterbau_artikel.py`: name, text, last author, date — the
  read restriction is applied **before** the chain, or a text search would betray a hidden
  article) and `FOREN` (`filterbau_foren.py`: category as text, so no choice list names the
  categories of unreadable forums, topic, last post, the fixed switch „Ungelesen“; the message
  search `?q=` keeps its own page). The hooks where the pages
  differ are optional: `vorgabe` (the manager's access default), `alt_parameter` (the
  pre-builder parameters), `marker` (extra parameters when a condition goes away) and `traeger`
  (extra hidden form fields). Only names for foreign keys need the database; the view passes
  them in.
- **Evaluation: `und` binds tighter than `oder`**, as everywhere else. The chain is split at
  every `oder`, each segment is ANDed and the segments are ORed, so `A oder B und C` is
  `A oder (B und C)`. The topbar parenthesises a segment of more than one condition whenever
  there is more than one segment — the display must not lie. A single-segment chain stays free
  of parentheses.
- **Wire format: one repeated `f` parameter per condition**, `<connector>:<field>:<operator>:<values>`.
  One assembled value per condition rather than parallel lists: a multi-select emits one entry
  per value, which would knock a positional mapping out of alignment. **Every single value is
  percent-encoded** (`quote(w, safe="")`, the script's `encodeURIComponent`): comma and colon
  are the separators, and a typed name may contain both. Reading splits first and `unquote()`s
  each part, so the old unencoded values (`1,4`) stay valid.
  Without an `f`, `lese_bedingungen()` hands the query to the registry's `alt_parameter` hook,
  which translates the pre-builder parameters — `@tabellenzustand` keeps the query in a cookie
  for a year, and a view that no longer knows those names would show an **unfiltered** list that
  looks filtered. Members: `gruppen`, `gruppen_nicht`, `stimme`, `zugang`, `status`+`konzert`;
  the old third state `zugang=unknown` („Egal") suppresses the manager default just like the new
  `zugang=egal`. Repertoire: the names of the old **`FilterSet` attributes**, not the model
  fields — `titel` is the search, `sheet` is `pdf`, `notensatz` is `noten`, plus `tempo`,
  `tonart`, the eight `true`/`false`/`unknown` switches, `solist` and `dirigent`. The field
  keys `pdf` and `noten` stay even though the roles are now `notenblatt` and `notensatz`: a
  saved filter keeps addressing the same thing. The „has a file“ fields ask an `EXISTS` on the
  `LiedDatei` row; `text` is the fifth such field. Audit log: the fields of the former
  `ChangeLogFilter` — `model_name`, `action`, `user`, `gruppe`, `datum_von`, `datum_bis`; the
  two dates included their day, the builder's „nach“/„vor“ exclude it, so the translation moves
  them one day out.
- **A registry is a `FELDER` dict**; a field is one entry — label, operators, `Q` builder, and
  `recht`. The member registry covers every column of the list (name, voice, e-mail, XMPP,
  birthday, last login, entry date, address and phone fields, fax, access) plus `gruppen` and
  `zusage` — a separate `termin` condition was dropped because `zusage` + „geantwortet" is
  exactly what it could say. The repertoire registry has the search (over title, composer
  *and* arranger), tempo, key, the four flags, the four „has a file" fields, soloist and
  conductor. A field's `art` picks the value widget, generically for both: `text`, `datum`,
  `ohne` (no values, the operator carries the statement, as with `Zugang` or `Hymne`),
  `auswahl` (one `<select>`), `mehrfach` (chip multi-select) and the member-only `zusage`
  (termin + answer). The entries of `auswahl`/`mehrfach` come from the registry's `eintraege`.
- **`konzert` is not part of the repertoire's chain.** The same parameter switches the running
  order mode and restricts the player's queues, so it stays a fixed field: `titel_list` and
  `titel_playlist` apply it next to the chain (`_mit_konzert`), and `table.html` takes its
  `<select>` through `filter_zusatz` (`_filter_konzert.html`) below the rows. The running order
  view (`?konzert=<id>&edit`) has no filter at all — both of its lists come from their own
  querysets — and shows a hint pointing to the repertoire list instead.
- **A condition over a multi-valued relation is an `EXISTS` subquery, never a join.** This is
  not a style choice: `Q(groups__pk__in=[A]) & ~Q(groups__pk__in=[B])` compiles to a plain
  join plus `NOT (…)` on the **link row**, and Django correlates the subquery it builds for the
  negation to that row instead of to the person — so a member who is in A *and* in B slipped
  through the exclusion. `_gruppen_q` and `_zusage_q` (members) and `_personen_q` (soloist and
  conductor) therefore ask `Exists(… objects.filter(… OuterRef("pk"), …))`. Since no condition joins any more, no
  condition can duplicate a row either, which is why the builder has no `.distinct()` and no
  `mehrfach` flag; a future field that *does* join has to handle that itself. The regression is
  pinned in `FilterbauQTest`.
- **Rights are part of a field, and the gate has two halves.** `Feld.recht` is `None` or
  `intern.change_user`; `felder_kontext()` hides the rest from the dropdown, and
  `lese_bedingungen()` drops them again while parsing — a hand-written URL must not slip past the
  form. What this protects is the **order of operations**: the filter runs on the raw queryset in
  the view, while `MitgliederTabelle.__init__` blanks hidden fields only when it renders. A filter
  on `email__icontains` would therefore betray through the *hit count* what the cell keeps quiet.
  `PRIVACY_FIELDS` and `zugang` are gated; groups and the attendance fields are not. No
  repertoire field carries a right. The `namen` map handed to the topbar is
  `{field_key: {pk: name}}` — groups and termin labels, or soloists, conductors, keys and tempi.
- **The editor** is `_filter_baukasten.html` + `_filter_zeile.html` + `_filter_wert.html`, in the
  filter offcanvas, driven by `filter-baukasten.js`. No list has a `FilterSet` left, and
  django-filter is gone from the requirements.
  Its visible controls carry **no** `name`; the script writes one hidden `<input name="f">` per
  row and disables it while the row has no values (except for `ohne` fields, where no values are
  the point). New rows are cloned from `<template>` elements, **one per field**, not per `art`:
  soloist and conductor share `mehrfach` but not their entries and labels, and keyed by `art`
  a row switched from one to the other kept the first one's list. Cloned markup arrives
  uninitialised, which is why `chip-multiselect.js` exposes `window.chipMultiSelectInitAlle`.
  The **choice lists come as one JSON bundle** (`filter-optionen`, `{field: [{wert, label}]}`,
  from `Baukasten.optionen()`), not as `<select>` markup: there are hundreds of termine and
  people, and they would otherwise be repeated in every row and every template.
- **Fixed switches.** A yes/no field without a value (`ist_fest()`: `ohne_wert` plus one
  yes/no pair — the repertoire's four flags and four „has a file" fields, the members'
  `Zugang`) is not in the field dropdown. Like `konzert` it is always there, as a compact grid
  of three-state switches below the chain, „egal" by default; each switch carries its own
  hidden `f` input. These conditions apply to the whole chain: `lese_bedingungen()` moves them
  to the front, `baue_q()` builds `fest und (Kette)`, and the topbar parenthesises the rest of
  the chain when it has more than one `oder` segment. An `oder` on them is deliberately not
  offered.
- **The three-state switch in a row** (✗ / · / ✓) replaces the operator `<select>` where a
  field has one yes/no pair (`hat_paar()`: two operators, the first affirmative, the second
  negating) **and a single value** — tempo, key, attendance (`hat_schalter()`). It sits right
  next to the value, which then collapses to its content width. A multi-select (groups, voice,
  soloist, conductor) keeps the „ist in / ist nicht in" list: an empty selection already says
  „egal". Text and date fields keep their word operators. The field and operator selects carry
  no caption, only an `aria-label`, and the row's ✕ always sits at the right. It reuses the
  `.tri-toggle*` classes but is
  driven by `filter-baukasten.js`, not `tri-toggle.js`, which bails out without a sibling
  `.tri-toggle-select`; the thumb offset is rendered inline for that reason. Two traps: the
  **operator `<select>` stays in the DOM**, hidden — `aktualisiere()` reads it unconditionally,
  and the switch only sets its value; and the **middle position („egal") silences the row**
  (`data-egal`, hidden input disabled) while field and values stay, so it can be switched back
  on. Without that an `ohne` field such as `Zugang` would keep sending its last operator.
  Segment clicks do not fire `change`, so the switch has its own `click` handler.
- **The manager's access default** is prepended as a `Zugang: hat` condition rather than injected
  as a URL parameter. It is a real row in the editor and a real chip in the topbar; removing that
  chip sets `?zugang=egal`, because an absence cannot be told from "never had one" otherwise.
  The form follows the same rule: `feste_kontext()` names each fixed switch's `marker`, and when
  the `Zugang` switch stands on „egal" at submit, the script adds `zugang=egal` as a hidden
  field.
- **The topbar is one chain, not a second bar.** `filter_kette` hands its elements to
  `filter_chips`, whose rows are either a chip, a connector word or a parenthesis; chips stay
  removable links. **A chip is a finished sentence**, never „Feld: Wert": the operator carries
  its wording in `Feld.operatoren` and fills `{w}`/`{feld}`, so it reads „ist in Gruppe A, B",
  „hat keinen Zugang", „hat geantwortet zu Konzert am 06.06.27". `satz_bauer` overrides that
  where the wording depends on the values — the answer brings its own verb, so the negation
  lands in the right place („hat nicht zugesagt", but „hat eine Angabe gemacht"). The sentence
  contains the „nicht" itself, so nothing prefixes a second one; `ist_verneinend` only paints the
  chip red. `filter_chips` takes nothing but the chain. `MAX_CHIPS` caps the chain at
  three conditions and collapses the rest into a „+n" that opens the filter. A capped chain drops
  its parentheses — half a bracket is noise — and carries the full sentence in its `title`.
- **Guards in `table.html`**: the column selector hangs on `column_choices` (matching its button
  in `base.html`), the filter panel on `baukasten`, the chip line on `kette`.

## Remembered list state

A list remembers its last sort and filters per device. `@tabellenzustand`
(`views/_decorators.py`, placed below `@login_required`) handles this on the server:

- A `GET` with query parameters stores them without `offset` in a cookie whose `Path` is the
  list's path. The name comes from `zustand_cookie(path)`, a hash, because `Path` matches as a
  prefix and a fixed name would be ambiguous (`/intern/ordner/1/` vs. `/intern/ordner/12/`).
  The cookie is only written on a 200.
- A `GET` without parameters answers with a 302 to the stored state **before the view runs**.
  It used to be a script at the end of `table.html`: the server rendered the unfiltered list
  first and the browser then loaded the filtered one, so the list jumped.
- A `GET` without parameters whose `Referer` path is the list itself („Zurücksetzen" `href="?"`,
  the last filter chip removed, a menu click on the open list) forgets the state.
  `SECURE_REFERRER_POLICY = "same-origin"` guarantees that header.
- Infinite-scroll fetches and `POST` (column selection) pass through untouched.

Every new view that renders `table.html` needs the decorator, and goes through `tabellenseite()`.

## Public homepage

The page the code ships is `intern/startseite/index.html` + `intern/startseite/statisch/startseite.css`
— a **neutral demo** that a new installation shows until it brings its own page under
`DATEN/startseite/` (mechanism in `docs/startseite.md`). This choir's own page, with its photo,
logos and the design notes behind them, lives in its own repository (`cantorhub-jg-startseite`,
`GESTALTUNG.md` there).

The demo is a standalone one-pager: it extends neither `base.html` nor uses `intern.css`. It has
no photo; the site name is text (`VEREINSNAME_KURZ`, falling back to `VEREINSNAME_LANG`) next to
the portal logo (`logo.svg`, see „The portal logo" in `docs/startseite.md`), and the hero is a
gradient between two darkenings of `--brand` (`--buehne-a` at 90 %, `--buehne-b` at 62 % towards
black), so white type holds at 5.8:1 on the default brand colour. The shipped seal is coloured
with exactly these values for the default blue — `#27619e` → `#1b436d`, ring `#2b6cb0` — which is
why it sits on a white disc in the hero, where it would otherwise vanish into the gradient. `{% markenfarbe %}` after the stylesheet link sets `--brand` from
`BRAND_FARBE`; every other accent is derived with `color-mix()`. Unlike the old page it follows
`prefers-color-scheme` with a dark token block — there is no theme toggle on a public page, so the
system setting decides.

Sections: sticky header (logo and name, Termine, Kontakt, Login), hero (the logo,
`VEREINSNAME` as a small line when it differs from the long name, the long name as `<h1>`, two
buttons), Über uns and Mitsingen cards
(each only when its `HOMEPAGE_*` text is set), Termine (date, title, place and the rendered
`Termin.extern` text — the selection rule is the one described under „The Termine list" in
`docs/startseite.md`), a link to the gig-reminder sign-up, Kontakt and Impressum cards, footer.
A superuser sees a hint strip under the hero explaining where the texts are set and how to replace
the page; visitors never see it.

`NeutraleDemoTest` keeps the demo neutral: no file under `intern/startseite/` may name a choir
or be a binary other than the three PNGs rendered from the seal (`statisch/brand/`, see
`docs/startseite.md`).
