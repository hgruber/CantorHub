/* ── Klingel-Popup für Videoanrufe (global auf allen Seiten) ──
 *
 * Der Status-Poll alle 5 s ist die Präsenz: Wer einen Portal-Tab offen hat,
 * wird gerufen. Er läuft bewusst auch bei verstecktem Tab weiter, sonst
 * klingelte es nur bei sichtbarem Fenster. Browser drosseln Hintergrund-Timer;
 * der Klingelton ist deshalb best effort, der Popup bleibt.
 */
(function () {
    "use strict";

    var dialog = document.getElementById("anruf-popup");
    if (!dialog) return;
    // Auf der Anrufseite übernimmt anruf-seite.js.
    if (document.getElementById("anruf-raum")) return;
    if (window.location.pathname.indexOf("/intern/anruf/") === 0) return;

    var statusUrl = dialog.dataset.statusUrl;
    var annehmenUrl = dialog.dataset.annehmenUrl;
    var ablehnenUrl = dialog.dataset.ablehnenUrl;
    var seiteUrl = dialog.dataset.seiteUrl;
    var vonEl = document.getElementById("anruf-popup-von");
    var infoEl = document.getElementById("anruf-popup-info");
    var annehmenBtn = document.getElementById("anruf-popup-annehmen");
    var ablehnenBtn = document.getElementById("anruf-popup-ablehnen");
    var navEintrag = document.querySelector('.sidebar-nav .nav-item[data-path="/intern/anruf/"]');

    var POLL_MS = 5000;
    var TON_MS = 30000;
    var laeuft = true;
    var anrufId = null;
    var snoozedId = null;
    var pollTimer = null;
    var tonTimer = null;
    var tonEndeTimer = null;
    var audioCtx = null;

    /* ── CSRF/POST ── */
    function csrfToken() {
        var el = document.querySelector("[name=csrfmiddlewaretoken]");
        if (el && el.value) return el.value;
        var match = document.cookie.match(/csrftoken=([^;]+)/);
        return match ? match[1] : "";
    }

    function post(url, id) {
        var body = new URLSearchParams();
        body.set("anruf", String(id));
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

    /* ── Klingelton (Web Audio, keine Audiodatei) ── */
    function audioBereit() {
        if (!audioCtx) {
            var Ctx = window.AudioContext || window.webkitAudioContext;
            if (!Ctx) return null;
            try { audioCtx = new Ctx(); } catch (e) { return null; }
        }
        if (audioCtx.state === "suspended") {
            audioCtx.resume().catch(function () {});
        }
        return audioCtx;
    }

    function beep(ctx, start, frequenz) {
        var o = ctx.createOscillator();
        var g = ctx.createGain();
        o.type = "sine";
        o.frequency.value = frequenz;
        g.gain.setValueAtTime(0.0001, start);
        g.gain.exponentialRampToValueAtTime(0.08, start + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, start + 0.18);
        o.connect(g);
        g.connect(ctx.destination);
        o.start(start);
        o.stop(start + 0.2);
    }

    function tonStarten() {
        tonStoppen();
        var ctx = audioBereit();
        if (!ctx || ctx.state !== "running") return;
        var klingeln = function () {
            var jetzt = ctx.currentTime;
            beep(ctx, jetzt, 660);
            beep(ctx, jetzt + 0.28, 880);
        };
        klingeln();
        tonTimer = setInterval(klingeln, 1600);
        tonEndeTimer = setTimeout(tonStoppen, TON_MS);
    }

    function tonStoppen() {
        if (tonTimer) { clearInterval(tonTimer); tonTimer = null; }
        if (tonEndeTimer) { clearTimeout(tonEndeTimer); tonEndeTimer = null; }
    }

    // Der Browser erlaubt Ton erst nach einer Nutzergeste in diesem Dokument.
    document.addEventListener("pointerdown", audioBereit, { once: true });
    document.addEventListener("keydown", audioBereit, { once: true });

    /* ── Popup ── */
    function popupSchliessen() {
        tonStoppen();
        if (dialog.open) dialog.close();
    }

    function popupZeigen(daten) {
        vonEl.textContent = daten.anruf.starter;
        infoEl.textContent = daten.anruf.teilnehmer === 1
            ? "1 Person ist bereits dabei."
            : daten.anruf.teilnehmer + " Personen sind bereits dabei.";
        annehmenBtn.disabled = false;
        ablehnenBtn.disabled = false;
        var warOffen = dialog.open;
        if (!warOffen) {
            try { dialog.showModal(); } catch (e) { dialog.setAttribute("open", ""); }
        }
        // Nur beim ersten Anzeigen klingeln; sonst würde der 5-s-Poll den
        // 30-s-Ton immer wieder von vorn starten.
        if (!warOffen) tonStarten();
    }

    function navPunkt(an) {
        if (!navEintrag) return;
        navEintrag.classList.toggle("nav-item-offen", an);
    }

    /* ── Aktionen ── */
    annehmenBtn.addEventListener("click", function () {
        if (!anrufId) return;
        annehmenBtn.disabled = true;
        ablehnenBtn.disabled = true;
        post(annehmenUrl, anrufId).then(function (r) {
            if (r.ok) {
                window.location.href = seiteUrl;
            } else {
                popupSchliessen();
            }
        }).catch(function () {
            annehmenBtn.disabled = false;
            ablehnenBtn.disabled = false;
        });
    });

    ablehnenBtn.addEventListener("click", function () {
        if (!anrufId) { popupSchliessen(); return; }
        post(ablehnenUrl, anrufId).catch(function () {});
        popupSchliessen();
    });

    // Esc heißt „später“, nicht „nie“: der Popup kommt für diesen Anruf nicht
    // alle 5 s zurück, der Beitritt bleibt über die Sidebar möglich.
    dialog.addEventListener("cancel", function (e) {
        e.preventDefault();
        if (anrufId) snoozedId = anrufId;
        popupSchliessen();
    });

    /* ── Poll ── */
    function poll() {
        if (!laeuft) return;
        fetch(statusUrl, { cache: "no-store", headers: { "X-Requested-With": "fetch" } })
            .then(function (r) {
                if (r.status === 404 || r.redirected || !r.ok) {
                    laeuft = false;
                    popupSchliessen();
                    return null;
                }
                return r.json();
            })
            .then(function (daten) {
                if (!daten) return;
                if (!daten.aktiv) {
                    anrufId = null;
                    snoozedId = null;
                    navPunkt(false);
                    popupSchliessen();
                    return;
                }
                anrufId = daten.anruf.id;
                navPunkt(true);
                if (daten.ich === null && snoozedId !== anrufId) {
                    popupZeigen(daten);
                } else {
                    popupSchliessen();
                }
            })
            .catch(function () { /* Netzfehler: beim nächsten Takt erneut */ })
            .finally(function () {
                if (laeuft) pollTimer = setTimeout(poll, POLL_MS);
            });
    }

    poll();
})();
