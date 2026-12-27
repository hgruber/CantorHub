# Video conferences in forums („Konferenz“)

A video conference belongs to **one forum**. Who may read the forum may join its conference;
the existing forum read permissions (`ForumPermission`, archived forums, `manage_forum_permissions`)
are the access rule. There is no global call, no ringing, no popup and no sidebar entry.

CantorHub carries only the join state and the LiveKit token; the media itself runs through an
**external LiveKit service** operated by the choir. Django never proxies WebRTC and never stores
a recording.

## Flow

```
Forum page ──„Konferenz (N)“ POST /intern/forum/<id>/konferenz/──► Django
          ── participation row (ForumKonferenzTeilnehmer) ──► DB
          ── 302 to /intern/forum/<id>/konferenz/raum/ ──► room page
Room page ──GET /…/konferenz/raum/ (participation fresh?)──► Django ──LiveKit JWT──► browser
Browser A+B ──WebRTC (wss/UDP, TURN fallback)──► LiveKit service
Room page ──POST /…/konferenz/ping/ every 10 s──► Django ──zuletzt_gesehen──► DB
„Verlassen“ ──POST /…/konferenz/verlassen/──► Django ──row deleted──► redirect to forum
```

- **One room per forum, always joinable.** There is no start/end state and no owner; LiveKit
  creates an empty room on demand and removes it when the last participant leaves. Different
  forums (and different installations) have independent rooms.
- **Join only through the button.** The room page requires a fresh participation row. A direct
  call of `/intern/forum/<id>/konferenz/raum/` without following the button (or with a stale
  row) redirects to the forum. A shared room link therefore lets nobody in.
- **Presence is the heartbeat.** The room page pings every 10 s; a row without a fresh
  heartbeat for 120 s is stale and is deleted on the next access. No background job is needed.
- **No ringing.** Nobody is called; members see the button in the forum, with the number of
  active participants and their names in the tooltip.

## Access and button

`forum.html` (`topbar_after`) shows a POST form to
`/intern/forum/<id>/konferenz/` named „Konferenz (N)“ when `video_bereit` is set. The count and
names come from fresh `ForumKonferenzTeilnehmer` rows of that forum (`konferenz_namen()` in
`views/konferenz.py`); stale rows are deleted while computing them. The tooltip lists the active
names. All endpoints check `_forum_access(user, forum_id)` — the same rule as the forum view —
and return `403` if the forum is not readable; with the video feature off or incomplete they
answer `404`.

## Models and migration

`intern/models.py`:

- `Forum.konferenz_raum` — unique UUID, not editable; the LiveKit room is `forum-<uuid>`
  (`intern/konferenz.py` · `raumname()`). Unguessable and stable per forum.
- `ForumKonferenzTeilnehmer` — `forum`, `user`, `beigetreten_am`, `zuletzt_gesehen`; unique per
  `(forum, user)`, index on `(forum, zuletzt_gesehen)`. A row means „joined and alive“; there is
  no status, no history, no retention period.

Migration `0010_forum_konferenz` adds the UUID (nullable, fills one fresh UUID per existing forum,
then makes it non-null unique), creates the participant table and **deletes the old global call
models `Anruf` / `AnrufTeilnehmer`** from `0008_anruf_video`.

## State rules (`intern/konferenz.py`)

DB-free and clock-free: `PING_SEKUNDEN = 10`, `STILLE_SEKUNDEN = 120`, `raumname()`,
`ist_aktiv(zuletzt_gesehen, jetzt)`.

## HTTP endpoints (`intern/views/konferenz.py`)

| Route | Method | Meaning |
|---|---|---|
| `/intern/forum/<id>/konferenz/` | POST | button entry: checks access, creates/refreshes the participation row, redirects to the room |
| `/intern/forum/<id>/konferenz/raum/` | GET | room page; needs a fresh participation row, else redirect to the forum; renders the LiveKit token |
| `/intern/forum/<id>/konferenz/ping/` | POST | heartbeat; `409` when no fresh participation row exists |
| `/intern/forum/<id>/konferenz/verlassen/` | POST | deletes the own participation row; JSON `{"ok": true}` |

Calls are `@login_required`, POSTs `@require_POST`, the room `@require_GET`, all `@never_cache`.
The JSON payload of the room page contains no room name beyond what is inside the token; the
status/ping responses contain no token and no participant names.

## LiveKit token (`intern/livekit.py`)

A plain HS256 JWT, built with `hmac`/`hashlib`/`base64`/`json` — no extra dependency.
`iss` is `VIDEO_API_KEY`, `sub` is `"u<user id>"`, `name` is the member's display name, and the
`video` grant allows `roomJoin` for exactly one room, publish/subscribe and the publish sources
`camera`, `microphone`, `screen_share`, `screen_share_audio` — never `roomAdmin`, never
recording. The token is valid for two hours and is rendered only on the room page of a member
with a fresh participation row, through Django's `json_script`.

Because the identity is the member id, opening the room in a second tab or device displaces the
first connection (LiveKit `DUPLICATE_IDENTITY`); the old tab says so instead of sending double
audio.

## Room page and vendor bundle

`intern/templates/konferenz.html` holds the room: a large area for screen shares, a grid for
camera tiles and a control bar with exactly four buttons: **Mikrofon**, **Kamera**,
**Bildschirm** (only on devices with `getDisplayMedia`; hidden on phones/tablets) and
**Verlassen**. A **Ton einschalten** fallback appears only when the browser blocks audio
playback. There is no „Anruf beenden“, no accept/decline and no popup.

`intern/static/intern/js/konferenz.js` connects, renders one tile per camera track and a large
tile per screen-share track (`.konferenz-kachel-bildschirm`), starts with microphone on and
camera off, toggles the devices, calls `localParticipant.setScreenShareEnabled()`, sends the
10 s heartbeat and redirects to the forum on leave, disconnected or revoked access. The ringtone
and the global 5 s poll (`anruf.js`) are gone; `notify.js` remains separate.

The vendored `livekit-client` UMD bundle lives at
`intern/static/intern/vendor/livekit-client.umd.min.js` — version **2.26.3** from the npm
package (`livekit-client@2.26.3`, `dist/livekit-client.umd.js`), SHA256
`3307eda305534c576bc6f754961f34d2ff2d8c80916f1fd1f8d46159dab21b38`, with the
`sourceMappingURL` line removed. It is loaded **only** on the room page; `docs/frontend.md`
lists it with the other vendor files.

## Configuration

| Key | Type | Default | Meaning |
|---|---|---|---|
| `VIDEO_AKTIV` | bool | `0` | switch the feature on |
| `VIDEO_URL` | string | `""` | WebSocket address of the LiveKit service (`wss://…`, `https://…` is converted) |
| `VIDEO_API_KEY` | string | `""` | API key; becomes the token's `iss` |
| `VIDEO_API_SECRET` | string | `""` | matching secret; masked in the audit log because of the `SECRET` marker |
| `VIDEO_TURN_URL` | string | `""` | comma-separated coturn URLs (`turn:`/`turns:`); blank = no TURN |
| `VIDEO_TURN_SECRET` | string | `""` | coturn shared secret (`use-auth-secret`); masked; blank = no TURN |
| `VIDEO_TURN_TTL` | int | `7200` | lifetime of the minted TURN credentials in seconds |

The feature counts as ready only when the switch is on **and** all three LiveKit values are set
and the URL has a WebSocket scheme (`intern/app_settings.py` · `get_video_zugang()`). Without
that, the forum button and the endpoints are absent (`404`). The three LiveKit values are in
`OPTIONAL_LEER`: blank is the documented “feature off” state, so the completeness banner does not
nag every installation that does not use video.

## Operating LiveKit

- Run `livekit-server` (or the official container) on a host of your own with
  `keys: {<VIDEO_API_KEY>: <VIDEO_API_SECRET>}`. The same pair goes into the portal
  configuration.
- `VIDEO_URL` must be the public `wss://` address, with a valid certificate; an HTTPS
  portal must not use `ws://` (mixed content).
- Expose the signalling port (7880, usually behind a TLS reverse proxy) and the RTC UDP port
  (7882 by default). With NAT, enable `use_external_ip` on the LiveKit side. For members behind
  restrictive networks see the TURN section below.
- Room auto-create is the LiveKit default. Do not enable recording/Egress.
- The service sees the participants' IP addresses and display names. It belongs to the choir,
  not to a third party; the privacy policy covers this under „Videokonferenzen“.

## TURN fallback (coturn)

TURN is only the fallback for participants whose direct UDP path to LiveKit fails; ICE tries the
direct candidates first. CantorHub does **not** run a TURN server. It mints short-lived coturn
credentials from `VIDEO_TURN_SECRET` according to the TURN REST API (`intern/turn.py`): the
username is `<expiry>:u<id>`, the credential is `base64(HMAC-SHA1(secret, username))`. The
secret never leaves the server; the page carries only the per-member pair.

Run coturn as its own small service (a container next to LiveKit, not inside the CantorHub
image). A minimal `turnserver.conf`:

```ini
use-auth-secret
static-auth-secret=<VIDEO_TURN_SECRET>
realm=turn.example.org
listening-port=3480
tls-listening-port=5350
min-port=50100
max-port=50199
external-ip=<public IP>/<container or private IP>
fingerprint
no-cli
no-multicast-peers
```

Publish `3480/udp`, `3480/tcp`, `5350/tcp` and the relay range `50100–50199/udp` (or run the
container with host networking and firewall those ports). For `turns:` mount a valid
certificate (`cert`/`pkey`). The ports in the example deliberately avoid 3478 and 50000–50099,
which an ejabberd TURN may already occupy.

Then configure:

```
VIDEO_TURN_URL    = turn:turn.example.org:3480?transport=udp,turns:turn.example.org:5350?transport=tcp
VIDEO_TURN_SECRET = <the same static-auth-secret>
VIDEO_TURN_TTL    = 7200
```

`VIDEO_TURN_URL` accepts a comma-separated list. Keep coturn and portal clocks synchronised
(NTP): the username is an expiry timestamp in Unix time.

**Do not reuse ejabberd's built-in TURN.** `ejabberd_stun` only offers XMPP user
authentication (JID/password) or anonymous access; it has no shared-secret/TURN REST mode.
Handing XMPP credentials to every browser is not an option, and an anonymous relay on a public
server is an open relay.

## Privacy and retention

The portal stores only participation metadata (forum, member, joined at, last heartbeat). No
media and no recording are stored. A participation row is deleted immediately on „Verlassen“
and otherwise once it is older than 120 seconds without a heartbeat (`STILLE_SEKUNDEN` in
`intern/konferenz.py`); there is no history and no seven-day retention any more. The privacy
policy has a paragraph „Videokonferenzen“ under „Sichtbarkeit Deiner Daten im Portal“.

## Limits

- One room per forum; different forums can run conferences simultaneously, but a single
  LiveKit node realistically serves 10–15 participants per call.
- Screensharing is offered on desktop browsers with `getDisplayMedia`; phones and tablets do
  not show the button.
- No recording, no chat inside a call, no browser notification, no ringing.
- A member whose forum access is revoked is disconnected at the next heartbeat (≤ 10 s);
  an already issued token technically stays valid until its two-hour expiry.
