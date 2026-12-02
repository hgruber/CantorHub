/* ── Anrufseite: LiveKit-Raum, Geräte, Heartbeat ──
 *
 * Läuft nur im Zustand „angenommen“ (#anruf-raum mit json_script-Daten).
 * Das Token wird serverseitig für genau diesen Raum erzeugt; der Browser
 * verbindet sich direkt mit dem externen LiveKit-Dienst.
 */
(function () {
    "use strict";

    var datenEl = document.getElementById("anruf-client-daten");
    if (!datenEl) return;

    var daten;
    try {
        daten = JSON.parse(datenEl.textContent);
    } catch (e) {
        return;
    }

    var kachelnEl = document.getElementById("anruf-kacheln");
    var hinweisEl = document.getElementById("anruf-hinweis");
    var micBtn = document.getElementById("anruf-mikrofon");
    var camBtn = document.getElementById("anruf-kamera");
    var tonBtn = document.getElementById("anruf-ton");
    var verlassenBtn = document.getElementById("anruf-verlassen");
    var beendenBtn = document.getElementById("anruf-beenden");

    function hinweis(text) {
        if (!hinweisEl) return;
        hinweisEl.textContent = text;
        hinweisEl.hidden = false;
    }

    function csrfToken() {
        // Dieses Skript läuft im <head> vor intern.js; getCsrfToken() ist beim
        // ersten Heartbeat daher noch nicht global. Das versteckte Feld steht
        // aber schon im DOM.
        var el = document.querySelector("[name=csrfmiddlewaretoken]");
        if (el && el.value) return el.value;
        var match = document.cookie.match(/csrftoken=([^;]+)/);
        return match ? match[1] : "";
    }

    function post(url) {
        var body = new URLSearchParams();
        body.set("anruf", String(daten.anruf));
        return fetch(url, {
            method: "POST",
            cache: "no-store",
            headers: {
                "X-CSRFToken": csrfToken(),
                "X-Requested-With": "fetch",
                "Content-Type": "application/x-www-form-urlencoded"
            },
            body: body.toString()
        });
    }

    if (!window.LivekitClient) {
        hinweis("Der Video-Dienst konnte nicht geladen werden. Bitte lade die Seite neu.");
        return;
    }
    var LK = window.LivekitClient;

    var optionen = { adaptiveStream: true, dynacast: true };
    if (daten.ice_servers && daten.ice_servers.length) {
        // Nur der Fallback-Weg: Der Browser versucht zuerst direkt zum
        // LiveKit-Server zu kommen und nutzt den coturn erst, wenn das scheitert.
        optionen.rtcConfig = { iceServers: daten.ice_servers };
    }
    var room = new LK.Room(optionen);
    var kacheln = new Map();
    var gewollt = false;

    /* ── Kacheln ── */
    function kachel(participant) {
        var id = participant.identity;
        if (kacheln.has(id)) return kacheln.get(id);
        var el = document.createElement("div");
        el.className = "anruf-kachel" + (participant.isLocal ? " anruf-kachel-ich" : "");
        var video = document.createElement("video");
        video.autoplay = true;
        video.playsInline = true;
        if (participant.isLocal) video.muted = true;
        var name = document.createElement("span");
        name.className = "anruf-kachel-name";
        name.textContent = participant.name || participant.identity;
        el.appendChild(video);
        el.appendChild(name);
        kachelnEl.appendChild(el);
        var eintrag = { el: el, video: video };
        kacheln.set(id, eintrag);
        return eintrag;
    }

    function kachelEntfernen(participant) {
        var e = kacheln.get(participant.identity);
        if (!e) return;
        e.el.remove();
        kacheln.delete(participant.identity);
    }

    function trackAnhaengen(track, eintrag, lokal) {
        if (!eintrag) return;
        if (track.kind === "video") {
            track.attach(eintrag.video);
        } else if (track.kind === "audio" && !lokal) {
            // Lokales Mikrofon nie anhängen (Echo). Remote-Audio hängt am Tile.
            var audio = track.attach();
            audio.autoplay = true;
            audio.className = "anruf-audio";
            eintrag.el.appendChild(audio);
        }
    }

    function alleTracksAnhaengen(participant) {
        var eintrag = kachel(participant);
        participant.trackPublications.forEach(function (pub) {
            if (pub.track) trackAnhaengen(pub.track, eintrag, participant.isLocal);
        });
    }

    room.on(LK.RoomEvent.TrackSubscribed, function (track, pub, participant) {
        trackAnhaengen(track, kachel(participant), false);
    });
    room.on(LK.RoomEvent.TrackUnsubscribed, function (track) {
        track.detach().forEach(function (el) { el.remove(); });
    });
    room.on(LK.RoomEvent.ParticipantConnected, function (participant) {
        kachel(participant);
    });
    room.on(LK.RoomEvent.ParticipantDisconnected, function (participant) {
        kachelEntfernen(participant);
    });
    room.on(LK.RoomEvent.LocalTrackPublished, function (pub) {
        if (pub.track) trackAnhaengen(pub.track, kachel(room.localParticipant), true);
    });

    /* ── Ende ── */
    function endeMit(text) {
        gewollt = true;
        hinweis(text);
        if (micBtn) micBtn.disabled = true;
        if (camBtn) camBtn.disabled = true;
        if (verlassenBtn) verlassenBtn.disabled = true;
        if (beendenBtn) beendenBtn.disabled = true;
        try { room.disconnect(); } catch (e) { /* schon getrennt */ }
        setTimeout(function () { window.location.href = daten.seite_url; }, 1800);
    }

    room.on(LK.RoomEvent.Disconnected, function (reason) {
        if (gewollt) return;
        if (reason === LK.DisconnectReason.DUPLICATE_IDENTITY) {
            endeMit("Der Anruf ist in einem anderen Tab oder Gerät geöffnet.");
        } else {
            endeMit("Die Verbindung zum Anruf wurde getrennt.");
        }
    });

    /* ── Geräte ── */
    function mikrofonSetzen(an) {
        room.localParticipant.setMicrophoneEnabled(an).then(function () {
            if (micBtn) micBtn.setAttribute("aria-pressed", String(an));
        }).catch(function () {
            if (micBtn) micBtn.setAttribute("aria-pressed", "false");
            hinweis("Das Mikrofon ist nicht verfügbar. Erlaube den Zugriff im Browser.");
        });
    }

    function kameraSetzen(an) {
        room.localParticipant.setCameraEnabled(an).then(function () {
            if (camBtn) camBtn.setAttribute("aria-pressed", String(an));
        }).catch(function () {
            if (camBtn) camBtn.setAttribute("aria-pressed", "false");
            hinweis("Die Kamera ist nicht verfügbar. Erlaube den Zugriff im Browser.");
        });
    }

    if (micBtn) {
        micBtn.addEventListener("click", function () {
            mikrofonSetzen(micBtn.getAttribute("aria-pressed") !== "true");
        });
    }
    if (camBtn) {
        camBtn.addEventListener("click", function () {
            kameraSetzen(camBtn.getAttribute("aria-pressed") !== "true");
        });
    }
    if (tonBtn) {
        tonBtn.addEventListener("click", function () {
            room.startAudio().then(function () { tonBtn.hidden = true; }).catch(function () {
                hinweis("Der Ton konnte nicht eingeschaltet werden.");
            });
        });
    }
    // Jede Geste darf die Wiedergabe freischalten; der Knopf bleibt als Hinweis.
    document.addEventListener("pointerdown", function () {
        room.startAudio().then(function () {
            if (tonBtn) tonBtn.hidden = true;
        }).catch(function () {});
    }, { once: true });

    /* ── Verlassen/Beenden ── */
    if (verlassenBtn) {
        verlassenBtn.addEventListener("click", function () {
            gewollt = true;
            post(daten.verlassen_url).finally(function () {
                try { room.disconnect(); } catch (e) {}
                window.location.href = daten.seite_url;
            });
        });
    }
    if (beendenBtn) {
        beendenBtn.addEventListener("click", function () {
            gewollt = true;
            post(daten.beenden_url).finally(function () {
                try { room.disconnect(); } catch (e) {}
                window.location.href = daten.seite_url;
            });
        });
    }

    /* ── Verbinden ── */
    room.connect(daten.url, daten.token).then(function () {
        alleTracksAnhaengen(room.localParticipant);
        // Mikrofon an, Kamera bewusst aus (Bandbreite und Privatsphäre).
        mikrofonSetzen(true);
        if (!room.canPlaybackAudio && tonBtn) tonBtn.hidden = false;
    }).catch(function () {
        hinweis("Der Anruf konnte nicht verbunden werden. Bitte lade die Seite neu.");
    });

    /* ── Heartbeat: meldet der Gegenseite, dass dieser Tab noch da ist ── */
    function ping() {
        post(daten.ping_url).then(function (r) {
            if (r.status === 409 || r.status === 410) {
                endeMit("Der Anruf ist beendet.");
            }
        }).catch(function () { /* Netzfehler: nächster Takt */ });
    }
    ping();
    setInterval(ping, 10000);
})();
