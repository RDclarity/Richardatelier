/* ============================================================
   RICHARD ATELIER — Projektinfos vorab
   Klickbare Chip-Fragen, Datei-Vorschau, Absenden an Web3Forms.
   Vanilla JS, keine Abhängigkeiten.
   ============================================================ */
(function () {
  "use strict";

  /* Chip-Gruppen: data-multi="true" erlaubt Mehrfachauswahl,
     sonst wirkt die Gruppe wie Radiobuttons. Auswahl landet als
     kommagetrennter Text im begleitenden Hidden-Input. */
  var groups = Array.prototype.slice.call(document.querySelectorAll(".qgroup"));
  groups.forEach(function (group) {
    var multi = group.getAttribute("data-multi") === "true";
    var hidden = group.querySelector("input[type='hidden']");
    var chips = Array.prototype.slice.call(group.querySelectorAll(".chip"));
    var selected = [];
    chips.forEach(function (chip) {
      chip.setAttribute("aria-pressed", "false");
      chip.addEventListener("click", function () {
        var val = chip.getAttribute("data-value");
        if (multi) {
          var i = selected.indexOf(val);
          if (i > -1) {
            selected.splice(i, 1);
            chip.setAttribute("aria-pressed", "false");
          } else {
            selected.push(val);
            chip.setAttribute("aria-pressed", "true");
          }
        } else {
          selected = [val];
          chips.forEach(function (c) {
            c.setAttribute("aria-pressed", c === chip ? "true" : "false");
          });
        }
        if (hidden) hidden.value = selected.join(", ");
      });
    });
  });

  /* Dateiname(n) unter dem Upload-Feld anzeigen */
  var fileInputs = Array.prototype.slice.call(document.querySelectorAll("input[type='file']"));
  fileInputs.forEach(function (input) {
    input.addEventListener("change", function () {
      var field = input.closest(".file-field");
      var label = field ? field.querySelector(".file-name") : null;
      if (!label) return;
      label.textContent = input.files.length
        ? Array.prototype.map.call(input.files, function (f) { return f.name; }).join(", ")
        : (field.getAttribute("data-empty-text") || "Keine Datei ausgewählt");
    });
  });

  /* E-Mail aus dem Link vorbefüllen (?email=…), falls von der
     Danke-Seite / Bestätigungsmail mitgegeben */
  var params = new URLSearchParams(window.location.search);
  var emailParam = params.get("email");
  if (!emailParam) { try { emailParam = sessionStorage.getItem("ra-prefill-email"); } catch (e) {} }
  if (emailParam) {
    var emailInput = document.getElementById("qemail");
    if (emailInput) emailInput.value = emailParam;
  }

  /* Position aus dem Link vorbefüllen (?position=…) — Karriere:
     Kurzformular auf der Stellenseite gibt die Position an das
     tiefergehende Bewerbungsformular weiter. */
  var positionParam = params.get("position");
  if (positionParam) {
    var positionInput = document.getElementById("position");
    if (positionInput) positionInput.value = positionParam;
  }

  /* Lead-ID: aus dem Link übernehmen (?lead=…), damit dieser
     Fragebogen im künftigen CRM derselben Anfrage zugeordnet
     werden kann. Fehlt der Parameter (z. B. Direktaufruf ohne
     E-Mail-Link), wird eine neue ID erzeugt, damit trotzdem ein
     eindeutiger Datensatz entsteht. */
  function generateLeadId() {
    if (window.crypto && typeof window.crypto.randomUUID === "function") return window.crypto.randomUUID();
    return Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
  }
  var leadInput = document.getElementById("lead_id");
  if (leadInput) leadInput.value = params.get("lead") || generateLeadId();

  /* Absenden — gleiches Muster wie das Kontaktformular:
     progressive enhancement, Web3Forms per fetch, bei Erfolg
     Weiterleitung zur Danke-Seite. */
  var form = document.querySelector(".questionnaire-form");
  if (form) {
    var endpoint = form.getAttribute("data-endpoint") || "https://api.web3forms.com/submit";
    var successBase = form.getAttribute("data-success-url") || "../danke/";
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var note = form.querySelector(".form-note");
      var btn = form.querySelector("button[type='submit']");
      var emailInput = form.querySelector("input[type='email']");
      if (!emailInput || !emailInput.value || !emailInput.checkValidity()) {
        if (note) note.textContent = form.getAttribute("data-msg-invalid") || "";
        return;
      }
      if (note) note.textContent = form.getAttribute("data-msg-sending") || "";
      if (btn) btn.disabled = true;

      var data = new FormData(form);
      data.append("marketing_consent", window.raConsent || "");
      var controller = ("AbortController" in window) ? new AbortController() : null;
      var timeoutMsg = "Das Absenden dauert ungewöhnlich lange (große Dateien?). Bitte prüfen Sie Ihre Internetverbindung und versuchen Sie es erneut, notfalls mit kleineren oder weniger Dateien.";
      var timeoutId = controller ? setTimeout(function () { controller.abort(); }, 90000) : null;

      fetch(endpoint, {
        method: "POST",
        body: data,
        headers: { "Accept": "application/json" },
        signal: controller ? controller.signal : undefined
      })
        .then(function (r) { if (timeoutId) clearTimeout(timeoutId); return r.json().catch(function () { return { success: false }; }); })
        .then(function (res) {
          if (res && res.success) {
            var successType = form.getAttribute("data-success-type") || "projektinfos";
            var q = new URLSearchParams();
            q.set("type", successType);
            if (leadInput && leadInput.value) q.set("lead", leadInput.value);
            if (res.skipped && res.skipped.length) q.set("skipped", String(res.skipped.length));
            /* Karriere-Kurzformular: E-Mail und Position an die Danke-Seite
               weitergeben, damit die CTA zum tiefergehenden Bewerbungs-
               formular beides vorausfüllen kann. */
            if (successType === "job-contact") {
              if (emailInput && emailInput.value) { try { sessionStorage.setItem("ra-prefill-email", emailInput.value); } catch (e) {} }
              var positionField = form.querySelector("[name='position']");
              if (positionField && positionField.value) q.set("position", positionField.value);
            }
            window.location.href = successBase + "?" + q.toString();
          } else {
            if (note) note.textContent = form.getAttribute("data-msg-error") || "";
            if (btn) btn.disabled = false;
          }
        })
        .catch(function (err) {
          if (timeoutId) clearTimeout(timeoutId);
          if (note) note.textContent = (err && err.name === "AbortError") ? timeoutMsg : (form.getAttribute("data-msg-error") || "");
          if (btn) btn.disabled = false;
        });
    });
  }
})();
