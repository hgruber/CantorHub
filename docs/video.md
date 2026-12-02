# Video calls („Anruf“)

CantorHub carries the ringing and the call state; the media itself runs through an
**external LiveKit service** operated by the choir. Django never proxies WebRTC and
never stores a recording: it only signs a short-lived join token.

## Flow

```
Browser A ──POST /intern/anruf/start/──► Django ──Anruf(aktiv=1)──► DB
Browser B ──GET /intern/anruf/status/ (5 s)──► Django ──"call running"──► popup + ringtone
Browser B ──POST /intern/anruf/annehmen/──► Django ──Teilnehmer(angenommen)──► DB
Browser B ──GET /intern/anruf/──► Django ──LiveKit JWT──► browser
Browser A+B ──WebRTC (wss/UDP)──► LiveKit service
```

- **„Logged in“ means a portal tab is polling.** There is no presence table; the
  status poll is the presence. Only members with the portal open are rung, which is
  exactly what the popup needs.
- **One call at a time.** `Anruf.aktiv` is `1` for the running call and `NULL` for
  every ended one; the unique constraint lets the database enforce the rule even if
  two members start at the same moment. The second start joins the first call.
- **All active accounts may start and join.** No permission codename is involved.
  Only the starter (or a superuser) may end the call for everyone.

## Models

`intern/models.py`:

- `Anruf` — `raum` (random UUID, unique; LiveKit room name is `anruf-<uuid>`),
  `gestartet_von` (nullable, `SET_NULL`), `gestartet_am`, `beendet_am`,
  `aktiv` (unique/nullable).
- `AnrufTeilnehmer` — `anruf`, `user`, `status` (`angenommen`, `abgelehnt`,
  `verlassen`), `beigetreten_am`, `zuletzt_gesehen`; unique per `(anruf, user)`.
  A **missing row means the member is still being rung**. `abgelehnt` and
  `verlassen` are not final: starting or accepting again sets `angenommen`.

Migration: `intern/migrations/0008_anruf_video.py`.

## State machine

| Trigger | Effect |
|---|---|
| `start` without a running call | create `Anruf(aktiv=1)`, caller becomes `angenommen` |
| `start` with a running call | join it (`angenommen`) |
| `annehmen` | `angenommen` for the active call |
| `ablehnen` | `abgelehnt`; the popup does not return for this call |
| `verlassen` | `verlassen`; if no `angenommen` row remains, end the call |
| `beenden` | starter/superuser sets `beendet_am`, `aktiv=NULL` |
| no accepted participant for 60 s | call ends (nobody joined / caller closed the tab immediately) |
| no accepted participant pinged for 120 s | call ends — the **maximum** `zuletzt_gesehen` counts, so one silent client cannot kill the conference |
| runtime ≥ 6 h | call ends |

All timings live in `intern/anruf.py`; `jetzt` is always passed in, so the rules are
tested without a database.

## HTTP endpoints (`intern/views/anruf.py`)

| Route | Method | Meaning |
|---|---|---|
| `/intern/anruf/` | GET | call page: start, join, or the LiveKit room |
| `/intern/anruf/start/` | POST | start or join; redirects to the call page |
| `/intern/anruf/status/` | GET JSON | global 5 s poll: running call, caller, accepted count, own status |
| `/intern/anruf/annehmen/` | POST | join; JSON (fetch) or redirect (plain form) |
| `/intern/anruf/ablehnen/` | POST | decline |
| `/intern/anruf/verlassen/` | POST | leave |
| `/intern/anruf/beenden/` | POST | end for everyone; starter or superuser only |
| `/intern/anruf/ping/` | POST | heartbeat of the call page every 10 s |

Every action carries the call id in the `anruf` form field and compares it with the
running call — a stale or guessed id can never address another call. Calls are
`@login_required`, POSTs `@require_POST`, responses `@never_cache`. While the feature
is off or incomplete, the page and all endpoints answer `404`.

The status JSON deliberately contains **no token, no room name and no participant
names beyond the caller's display name**.

## LiveKit token (`intern/livekit.py`)

A plain HS256 JWT, built with `hmac`/`hashlib`/`base64`/`json` — no extra dependency.
`iss` is `VIDEO_API_KEY`, `sub` is `"u<user id>"`, `name` is the member's display name,
and the `video` grant allows `roomJoin` for exactly one room plus publish/subscribe —
never `roomAdmin`, never recording. The token is valid for two hours and is rendered
only on the call page of an **accepted** participant, through Django's
`json_script`.

Because the identity is the member id, opening the call page in a second tab or device
displaces the first connection (LiveKit `DUPLICATE_IDENTITY`); the old tab says so
instead of sending double audio.

## Polling and presence

`intern/static/intern/js/anruf.js` polls the status endpoint every 5 s on every
authenticated page — including hidden tabs, otherwise a portal in the background
would never ring. Browsers throttle background timers and block audio without a user
gesture; the ringtone is therefore best effort, the popup is not.

The ringtone is a Web Audio oscillator (no audio file). It runs at most 30 s. The
`AudioContext` is created on the first click or key press; without such a gesture it
stays silent.

`notify.js` (ChangeLog bubbles, 10 s, pauses while hidden) remains separate: different
failure domains, different cadence.

## Call page and vendor bundle

`intern/templates/anruf.html` has three states: start, join, room. The room uses the
vendored `livekit-client` UMD bundle at
`intern/static/intern/vendor/livekit-client.umd.min.js` — version **2.15.1** from
jsDelivr (`https://cdn.jsdelivr.net/npm/livekit-client@2.15.1/dist/livekit-client.umd.min.js`),
SHA256 `9b2f85248363cdabf23600442c61d91017cb393a9dbae3ffaa291041602c08c0`,
with the `sourceMappingURL` line removed. It is loaded **only** on the call page and
only in the room state; `docs/frontend.md` lists it with the other vendor files.

`intern/static/intern/js/anruf-seite.js` connects, renders one tile per participant,
starts with microphone on and camera off (bandwidth, privacy), offers the toggles, the
“Ton einschalten” fallback for autoplay-blocked audio, the 10 s heartbeat, and the
leave/end buttons. Closing the tab does **not** post `verlassen` — with several tabs
open that would throw the member out; the missing heartbeat ends the call after 120 s
if nobody else is there.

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

The feature counts as ready only when the switch is on **and** all three LiveKit values
are set and the URL has a WebSocket scheme (`intern/app_settings.py` ·
`get_video_zugang()`). Without that, sidebar button, popup and poll are absent and the
page/endpoints answer `404`. The three LiveKit values are in `OPTIONAL_LEER`: blank is the
documented “feature off” state, so the completeness banner does not nag every
installation that does not use video.

## Operating LiveKit

- Run `livekit-server` (or the official container) on a host of your own with
  `keys: {<VIDEO_API_KEY>: <VIDEO_API_SECRET>}`. The same pair goes into the portal
  configuration.
- `VIDEO_URL` must be the public `wss://` address, with a valid certificate; an HTTPS
  portal must not use `ws://` (mixed content).
- Expose the signalling port (7880, usually behind a TLS reverse proxy) and the RTC
  UDP port (7882 by default). With NAT, enable `use_external_ip` on the LiveKit side.
  For members behind restrictive networks see the TURN section below.
- Room auto-create is the LiveKit default. Do not enable recording/Egress.
- The service sees the participants' IP addresses and display names. It belongs to the
  choir, not to a third party; the privacy policy covers this under
  „Videokonferenzen“.

## TURN fallback (coturn)

TURN is only the fallback for participants whose direct UDP path to LiveKit fails; ICE
tries the direct candidates first. CantorHub does **not** run a TURN server. It mints
short-lived coturn credentials from `VIDEO_TURN_SECRET` according to the TURN REST API
(`intern/turn.py`): the username is `<expiry>:u<id>`, the credential is
`base64(HMAC-SHA1(secret, username))`. The secret never leaves the server; the page
carries only the per-member pair.

Run coturn as its own small service (a container next to LiveKit, not inside the
CantorHub image). A minimal `turnserver.conf`:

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

Publish `3480/udp`, `3480/tcp`, `5350/tcp` and the relay range `50100–50199/udp` (or run
the container with host networking and firewall those ports). For `turns:` mount a valid
certificate (`cert`/`pkey`). The ports in the example deliberately avoid 3478 and
50000–50099, which an ejabberd TURN may already occupy.

Then configure:

```
VIDEO_TURN_URL    = turn:turn.example.org:3480?transport=udp,turns:turn.example.org:5350?transport=tcp
VIDEO_TURN_SECRET = <the same static-auth-secret>
VIDEO_TURN_TTL    = 7200
```

`VIDEO_TURN_URL` accepts a comma-separated list. Keep coturn and portal clocks
synchronised (NTP): the username is an expiry timestamp in Unix time.

**Do not reuse ejabberd's built-in TURN.** `ejabberd_stun` only offers XMPP user
authentication (JID/password) or anonymous access; it has no shared-secret/TURN REST
mode. Handing XMPP credentials to every browser is not an option, and an anonymous relay
on a public server is an open relay.

## Privacy and retention

The portal stores only call metadata (who started, who accepted/declined/left, when the
last heartbeat arrived). No media and no recording. Ended calls are deleted once they are
older than **seven days** (`AUFBEWAHRUNG_TAGE` in `intern/anruf.py`); the status poll
checks for them at most once an hour per worker, so the limit also holds when no new call
is ever started. Participant rows follow by `CASCADE`. The privacy policy has a
paragraph „Videokonferenzen“ under „Sichtbarkeit Deiner Daten im Portal“.

## Limits

- One call at a time; realistically 10–15 participants.
- The caller is a participant too; a call with nobody else stays open until the caller
  ends it, closes the tab (120 s) or the six-hour cap hits.
- No screen sharing, no recording, no chat inside the call, no browser notification.
- The ringing reaches browsers with the portal open. E-mail/XMPP are not involved.
