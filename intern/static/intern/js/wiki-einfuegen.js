// ── Syntax-Hilfe zum Anklicken (Artikel-Editor) ───────────
// Jede Pille der Leiste trägt ihr Muster in data-einfuegen; ein Klick setzt es
// an der Cursorposition ein und markiert den Platzhalter. Geschrieben wird die
// Wiki-Syntax dadurch nicht anders — sie muss nur nicht mehr abgetippt werden.
(function initWikiEinfuegen() {
  // Der Platzhalter im Muster: ${Titel} wird zu "Titel" und danach markiert.
  var PLATZHALTER = /\$\{([^}]*)\}/;

  // Reine Textfunktion — kein DOM, damit sie sich einzeln prüfen lässt.
  // Liefert {text, start, ende}: den neuen Inhalt und die neue Auswahl.
  function einfuegen(text, start, ende, muster, optionen) {
    optionen = optionen || {};
    var markiert = text.substring(start, ende);

    // Umschließen: die Markierung wird zum Inhalt des Platzhalters.
    if (optionen.umschliessen && markiert) {
      muster = muster.replace(PLATZHALTER, markiert);
    }

    // Blockmuster gehören an den Zeilenanfang; steht dort schon etwas, kommt
    // ein Umbruch davor.
    var vorsatz = "";
    if (optionen.block) {
      var zeilenanfang = text.lastIndexOf("\n", start - 1) + 1;
      if (text.substring(zeilenanfang, start).trim() !== "") vorsatz = "\n";
    }

    var eingefuegt = vorsatz + muster;
    var treffer = PLATZHALTER.exec(eingefuegt);
    if (treffer) {
      eingefuegt =
        eingefuegt.substring(0, treffer.index) +
        treffer[1] +
        eingefuegt.substring(treffer.index + treffer[0].length);
    }

    var auswahlStart = start + (treffer ? treffer.index : eingefuegt.length);
    var auswahlEnde = auswahlStart + (treffer ? treffer[1].length : 0);

    return {
      text: text.substring(0, start) + eingefuegt + text.substring(ende),
      start: auswahlStart,
      ende: auswahlEnde,
    };
  }

  // Für die Prüfung von außen (node) und für andere Skripte.
  window.wikiEinfuegen = einfuegen;

  function textarea(knopf) {
    var editor = knopf.closest(".article-editor") || document;
    return editor.querySelector(".wiki textarea");
  }

  function aufKnopf(knopf) {
    var ta = textarea(knopf);
    if (!ta) return;

    var muster = knopf.dataset.einfuegen || "";
    var geruest = knopf.dataset.geruest;
    if (geruest && window[geruest + "Geruest"]) {
      // Das Gerüst kommt mit dem Ende in zwei Wochen aus abstimmung.js; der
      // erste „Titel“ darin ist der Titelplatz und wird markiert.
      muster = window[geruest + "Geruest"]().replace("Titel", "${Titel}");
    }

    var ergebnis = einfuegen(ta.value, ta.selectionStart, ta.selectionEnd, muster, {
      block: knopf.hasAttribute("data-block"),
      umschliessen: knopf.hasAttribute("data-umschliessen"),
    });

    ta.value = ergebnis.text;
    ta.focus();
    ta.setSelectionRange(ergebnis.start, ergebnis.ende);

    // Der Medienplayer braucht hinter dem Dateinamen noch |Titel. Die
    // Dateisuche in intern.js verbraucht den Merker, sobald sie den Verweis
    // schließt.
    if (knopf.dataset.suffix) {
      ta.dataset.wikiSuffix = knopf.dataset.suffix;
    } else {
      delete ta.dataset.wikiSuffix;
    }

    // Darauf hören die Dateisuche und der Abstimmungs-Helfer.
    ta.dispatchEvent(new Event("input", { bubbles: true }));
  }

  var auswahlEl = null;
  var auswahlKnopf = null;
  var auswahlAnfrage = 0;

  function schliesseAuswahl() {
    auswahlAnfrage++;
    if (!auswahlEl) return;
    auswahlEl.classList.remove("active");
    auswahlEl.innerHTML = "";
    if (auswahlKnopf) auswahlKnopf.setAttribute("aria-expanded", "false");
    auswahlKnopf = null;
  }

  function setzeAuswahlPosition(el, knopf) {
    var rect = knopf.getBoundingClientRect();
    el.classList.add("active");
    var breite = el.offsetWidth;
    var hoehe = el.offsetHeight;
    var links = Math.max(8, Math.min(rect.left, window.innerWidth - breite - 8));
    var oben = rect.bottom + 4;
    if (oben + hoehe > window.innerHeight - 8) {
      oben = Math.max(8, rect.top - hoehe - 4);
    }
    el.style.left = links + "px";
    el.style.top = oben + "px";
  }

  function auswahlEintrag(text, titel, klick) {
    var knopf = document.createElement("button");
    knopf.type = "button";
    knopf.className = "wiki-autocomplete-item";
    knopf.textContent = text;
    if (titel) knopf.title = titel;
    knopf.addEventListener("click", function (e) {
      e.preventDefault();
      e.stopPropagation();
      klick();
    });
    return knopf;
  }

  function galerieLinkEinfuegen(knopf, id) {
    var ta = textarea(knopf);
    if (!ta) return;
    var ergebnis = einfuegen(
      ta.value, ta.selectionStart, ta.selectionEnd, "[[Galerie:" + id + "]]"
    );
    ta.value = ergebnis.text;
    ta.focus();
    ta.setSelectionRange(ergebnis.ende, ergebnis.ende);
    ta.dispatchEvent(new Event("input", { bubbles: true }));
  }

  function zeigeOrdnerListe(knopf, ordner) {
    if (!auswahlEl) {
      auswahlEl = document.createElement("div");
      auswahlEl.className = "wiki-autocomplete wiki-autocomplete--galerie";
      document.body.appendChild(auswahlEl);
    }
    auswahlEl.innerHTML = "";
    auswahlKnopf = knopf;

    if (!ordner) {
      var fehler = document.createElement("div");
      fehler.className = "wiki-autocomplete-hinweis";
      fehler.textContent = "Die Ordnerliste konnte nicht geladen werden.";
      auswahlEl.appendChild(fehler);
    } else if (!ordner.length) {
      var leer = document.createElement("div");
      leer.className = "wiki-autocomplete-hinweis";
      leer.textContent = "Keine Ordner gefunden, die nur Bilder enthalten.";
      auswahlEl.appendChild(leer);
    } else {
      ordner.forEach(function (o) {
        var anzeige = o.pfad || o.name || ("Ordner " + o.id);
        auswahlEl.appendChild(auswahlEintrag(anzeige, anzeige, function () {
          schliesseAuswahl();
          galerieLinkEinfuegen(knopf, o.id);
        }));
      });
    }

    auswahlEl.appendChild(auswahlEintrag(
      "Ordner-ID von Hand einfügen …", "", function () {
        schliesseAuswahl();
        aufKnopf(knopf);
      }
    ));

    setzeAuswahlPosition(auswahlEl, knopf);
    knopf.setAttribute("aria-expanded", "true");
    var erster = auswahlEl.querySelector("button");
    if (erster) erster.focus({ preventScroll: true });
  }

  function oeffneOrdnerListe(knopf) {
    if (auswahlKnopf === knopf && auswahlEl && auswahlEl.classList.contains("active")) {
      schliesseAuswahl();
      return;
    }
    schliesseAuswahl();
    var anfrage = auswahlAnfrage;
    fetch(knopf.dataset.auswahlUrl, { credentials: "same-origin" })
      .then(function (antwort) {
        if (!antwort.ok) throw new Error(antwort.status);
        return antwort.json();
      })
      .then(function (ordner) {
        if (anfrage === auswahlAnfrage) zeigeOrdnerListe(knopf, ordner);
      })
      .catch(function () {
        if (anfrage === auswahlAnfrage) zeigeOrdnerListe(knopf, null);
      });
  }

  document.addEventListener("click", function (e) {
    var knopf = e.target.closest(".ae-cheat");
    if (knopf) {
      if (knopf.dataset.auswahlUrl) {
        oeffneOrdnerListe(knopf);
      } else {
        schliesseAuswahl();
        aufKnopf(knopf);
      }
      return;
    }
    if (auswahlEl && !auswahlEl.contains(e.target)) schliesseAuswahl();
  });

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape" || !auswahlEl || !auswahlEl.classList.contains("active")) return;
    e.preventDefault();
    var knopf = auswahlKnopf;
    schliesseAuswahl();
    if (knopf) knopf.focus();
  });

  window.addEventListener("scroll", function (e) {
    if (auswahlEl && auswahlEl.contains(e.target)) return;
    schliesseAuswahl();
  }, true);
  window.addEventListener("resize", schliesseAuswahl);
})();
