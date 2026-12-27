/* ── Foren-Konferenz: LiveKit-Raum, Geräte, Bildschirm teilen, Heartbeat ──
 *
 * Läuft nur auf der Raumseite (#konferenz-raum mit json_script-Daten). Das
 * Token wird serverseitig für genau den Raum des Forums erzeugt; der Browser
 * verbindet sich direkt mit dem externen LiveKit-Dienst. Die Steuerleiste
 * bleibt bewusst klein: Mikrofon, Kamera, Bildschirm teilen, Verlassen.
 */
(function () {
    "use strict";

    var datenEl = document.getElementById("konferenz-client-daten");
    if (!datenEl) return;

    var daten;
    try {
        daten = JSON.parse(datenEl.textContent);
    } catch (e) {
        return;
    }

    var kachelnEl = document.getElementById("konferenz-kacheln");
    var bildschirmeEl = document.getElementById("konferenz-bildschirme");
    var hinweisEl = document.getElementById("konferenz-hinweis");
    var micBtn = document.getElementById("konferenz-mikrofon");
    var camBtn = document.getElementById("konferenz-kamera");
    var bildschirmBtn = document.getElementById("konferenz-bildschirm");
    var tonBtn = document.getElementById("konferenz-ton");
    var verlassenBtn = document.getElementById("konferenz-verlassen");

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
        return fetch(url, {
            method: "POST",
            cache: "no-store",
            headers: {
                "X-CSRFToken": csrfToken(),
                "X-Requested-With": "fetch"
            }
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
    var kacheln = new Map();      // identity -> {el, video}
    var bildschirme = new Map();  // identity:trackSid -> {el, video}
    var gewollt = false;

    function quellenName(track, pub) {
        return (track && track.source) || (pub && pub.source) || "";
    }

    function istBildschirm(track, pub) {
        return quellenName(track, pub) === "screen_share";
    }

    /* ── Kacheln ── */
    function kachel(participant) {
        var id = participant.identity;
        if (kacheln.has(id)) return kacheln.get(id);
        var el = document.createElement("div");
        el.className = "konferenz-kachel konferenz-kachel-kamera"
            + (participant.isLocal ? " konferenz-kachel-ich" : "");
        var video = document.createElement("video");
        video.autoplay = true;
        video.playsInline = true;
        if (participant.isLocal) video.muted = true;
        var name = document.createElement("span");
        name.className = "konferenz-kachel-name";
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
        if (e) {
            e.el.remove();
            kacheln.delete(participant.identity);
        }
        bildschirmeEntfernen(participant.identity, null);
    }

    function bildschirmSchluessel(participant, pub) {
        var sid = (pub && pub.trackSid) ? pub.trackSid : "screen";
        return participant.identity + ":" + sid;
    }

    function bildschirmKachel(participant, pub, track) {
        var key = bildschirmSchluessel(participant, pub);
        var vorhanden = bildschirme.get(key);
        if (vorhanden) {
            track.attach(vorhanden.video);
            return vorhanden;
        }
        var el = document.createElement("div");
        el.className = "konferenz-kachel konferenz-kachel-bildschirm"
            + (participant.isLocal ? " konferenz-kachel-ich" : "");
        var video = document.createElement("video");
        video.autoplay = true;
        video.playsInline = true;
        if (participant.isLocal) video.muted = true;
        var name = document.createElement("span");
        name.className = "konferenz-kachel-name";
        name.textContent = (participant.name || participant.identity) + " – Bildschirm";
        el.appendChild(video);
        el.appendChild(name);
        bildschirmeEl.appendChild(el);
        var eintrag = { el: el, video: video };
        bildschirme.set(key, eintrag);
        bildschirmeEl.hidden = false;
        track.attach(video);
        return eintrag;
    }

    function bildschirmeEntfernen(identity, trackSid) {
        var weg = [];
        bildschirme.forEach(function (eintrag, key) {
            if (key.indexOf(identity + ":") !== 0) return;
            if (trackSid && key !== identity + ":" + trackSid) return;
            weg.push(key);
        });
        weg.forEach(function (key) {
            var e = bildschirme.get(key);
            if (e) e.el.remove();
            bildschirme.delete(key);
        });
        if (bildschirme.size === 0 && bildschirmeEl) bildschirmeEl.hidden = true;
    }

    function trackAnhaengen(track, pub, participant, lokal) {
        if (!track) return;
        if (track.kind === "video") {
            if (istBildschirm(track, pub)) {
                bildschirmKachel(participant, pub, track);
            } else {
                var e = kachel(participant);
                track.attach(e.video);
            }
        } else if (track.kind === "audio" && !lokal) {
            // Lokales Mikrofon nie anhängen (Echo). Remote-Audio hängt am Tile.
            var eintrag = kachel(participant);
            var audio = document.createElement("audio");
            audio.autoplay = true;
            audio.className = "konferenz-audio";
            eintrag.el.appendChild(audio);
            track.attach(audio);
        }
    }

    function trackEntfernen(track, pub, participant) {
        if (!track) return;
        if (track.kind === "video") {
            if (istBildschirm(track, pub) && participant) {
                var key = bildschirmSchluessel(participant, pub);
                var e = bildschirme.get(key);
                if (e) e.el.remove();
                bildschirme.delete(key);
                if (bildschirme.size === 0 && bildschirmeEl) bildschirmeEl.hidden = true;
            }
            track.detach();
        } else if (track.kind === "audio") {
            track.detach().forEach(function (el) { el.remove(); });
        }
    }

    function alleTracksAnhaengen(participant, lokal) {
        kachel(participant);
        participant.trackPublications.forEach(function (pub) {
            if (pub.track) trackAnhaengen(pub.track, pub, participant, lokal);
        });
    }

    room.on(LK.RoomEvent.TrackSubscribed, function (track, pub, participant) {
        trackAnhaengen(track, pub, participant, false);
    });
    room.on(LK.RoomEvent.TrackUnsubscribed, function (track, pub, participant) {
        trackEntfernen(track, pub, participant);
    });
    room.on(LK.RoomEvent.ParticipantConnected, function (participant) {
        kachel(participant);
    });
    room.on(LK.RoomEvent.ParticipantDisconnected, function (participant) {
        kachelEntfernen(participant);
    });
    room.on(LK.RoomEvent.LocalTrackPublished, function (pub) {
        if (pub.track) trackAnhaengen(pub.track, pub, room.localParticipant, true);
    });
    room.on(LK.RoomEvent.LocalTrackUnpublished, function (pub) {
        var quelle = (pub && pub.source) || "";
        if (quelle === "screen_share") {
            bildschirmeEntfernen(room.localParticipant.identity, pub.trackSid || null);
            if (bildschirmBtn) {
                bildschirmBtn.setAttribute("aria-pressed", "false");
                bildschirmBtn.title = "Bildschirm teilen";
            }
        } else if (quelle === "camera") {
            var k = kacheln.get(room.localParticipant.identity);
            if (k) k.video.srcObject = null;
        }
    });

    /* ── Ende ── */
    function endeMit(text) {
        gewollt = true;
        hinweis(text);
        [micBtn, camBtn, bildschirmBtn, verlassenBtn].forEach(function (knopf) {
            if (knopf) knopf.disabled = true;
        });
        try { room.disconnect(); } catch (e) { /* schon getrennt */ }
        setTimeout(function () { window.location.href = daten.forum_url; }, 1800);
    }

    room.on(LK.RoomEvent.Disconnected, function (reason) {
        if (gewollt) return;
        if (reason === LK.DisconnectReason.DUPLICATE_IDENTITY) {
            endeMit("Die Konferenz ist in einem anderen Tab oder Gerät geöffnet.");
        } else {
            endeMit("Die Verbindung zur Konferenz wurde getrennt.");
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

    function bildschirmSetzen(an) {
        if (!bildschirmBtn || !room.localParticipant) return;
        bildschirmBtn.disabled = true;
        room.localParticipant.setScreenShareEnabled(an).then(function (pub) {
            bildschirmBtn.setAttribute("aria-pressed", String(!!(pub && pub.track)));
            if (bildschirmBtn.getAttribute("aria-pressed") === "true") {
                bildschirmBtn.title = "Bildschirm teilen beenden";
            } else {
                bildschirmBtn.title = "Bildschirm teilen";
            }
        }).catch(function (err) {
            bildschirmBtn.setAttribute("aria-pressed", "false");
            bildschirmBtn.title = "Bildschirm teilen";
            if (!err || err.name !== "NotAllowedError") {
                hinweis("Der Bildschirm konnte nicht geteilt werden.");
            }
        }).finally(function () {
            bildschirmBtn.disabled = false;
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
    if (bildschirmBtn) {
        var kannTeilen = navigator.mediaDevices && navigator.mediaDevices.getDisplayMedia;
        if (kannTeilen) {
            bildschirmBtn.hidden = false;
            bildschirmBtn.addEventListener("click", function () {
                bildschirmSetzen(bildschirmBtn.getAttribute("aria-pressed") !== "true");
            });
        } else {
            bildschirmBtn.hidden = true;
        }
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

    if (verlassenBtn) {
        verlassenBtn.addEventListener("click", function () {
            gewollt = true;
            post(daten.verlassen_url).finally(function () {
                try { room.disconnect(); } catch (e) {}
                window.location.href = daten.forum_url;
            });
        });
    }

    /* ── Verbinden ── */
    room.connect(daten.url, daten.token).then(function () {
        alleTracksAnhaengen(room.localParticipant, true);
        room.participants.forEach(function (participant) {
            alleTracksAnhaengen(participant, false);
        });
        // Mikrofon an, Kamera bewusst aus (Bandbreite und Privatsphäre).
        mikrofonSetzen(true);
        if (!room.canPlaybackAudio && tonBtn) tonBtn.hidden = false;
    }).catch(function () {
        hinweis("Die Konferenz konnte nicht verbunden werden. Bitte lade die Seite neu.");
    });

    /* ── Heartbeat: hält die Teilnahmezeile frisch ── */
    function ping() {
        post(daten.ping_url).then(function (r) {
            if (!r.ok) {
                endeMit("Die Konferenz ist nicht mehr aktiv. Öffne sie erneut über das Forum.");
            }
        }).catch(function () { /* Netzfehler: nächster Takt */ });
    }
    ping();
    setInterval(ping, 10000);
})();
