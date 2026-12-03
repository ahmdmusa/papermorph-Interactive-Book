/* Papermorph — generic interactive components.
   Every component is driven by data attributes in the HTML, so a new
   book needs no custom JavaScript: write the markup, Papermorph wires it.
   Components: progress checkboxes, lab view switcher, logic-gate
   simulator, binary converter, Ohm's-law calculator, quiz, glossary. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---- Reading progress (saved on this device, best effort) ---- */
  var store = null;
  try { store = window.localStorage; } catch (e) { store = null; }
  var KEY = "papermorph-progress-" + (document.body.getAttribute("data-book") || "book");
  function loadProgress() {
    try { return JSON.parse(store.getItem(KEY) || "{}"); } catch (e) { return {}; }
  }
  function saveProgress(p) { try { store.setItem(KEY, JSON.stringify(p)); } catch (e) {} }
  var progress = loadProgress();
  function renderProgress() {
    var boxes = $$(".done-toggle");
    if (!boxes.length) return;
    var done = boxes.filter(function (b) { return b.checked; }).length;
    var bar = $("#progress-bar"), label = $("#progress-label");
    if (bar) bar.style.width = Math.round(100 * done / boxes.length) + "%";
    if (label) label.textContent = done + " / " + boxes.length + " lessons done";
  }
  $$(".done-toggle").forEach(function (box) {
    var id = box.getAttribute("data-lesson");
    if (id && progress[id]) box.checked = true;
    box.addEventListener("change", function () {
      progress[id] = box.checked; saveProgress(progress); renderProgress();
    });
  });
  renderProgress();

  /* ---- Lab view switcher: Schematic <-> Breadboard ---- */
  $$(".lab").forEach(function (lab) {
    var buttons = $$(".views button", lab);
    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        buttons.forEach(function (b) { b.classList.remove("on"); });
        btn.classList.add("on");
        var view = btn.getAttribute("data-view");
        $$(".pane", lab).forEach(function (pane) {
          pane.hidden = pane.getAttribute("data-pane") !== view;
        });
      });
    });
  });

  /* ---- Logic-gate simulator ----
     Markup: <div class="gate" data-gate="AND">
       <button data-in="a">A</button><button data-in="b">B</button>
       <span class="led" data-out></span><span data-y></span>
       <table data-truth> rows carry data-a data-b data-y </table>
     Supported gates: AND OR NAND NOR XOR XNOR NOT (NOT uses only A). */
  var GATES = {
    AND: function (a, b) { return a && b; },
    OR: function (a, b) { return a || b; },
    NAND: function (a, b) { return !(a && b); },
    NOR: function (a, b) { return !(a || b); },
    XOR: function (a, b) { return a !== b; },
    XNOR: function (a, b) { return a === b; },
    NOT: function (a) { return !a; }
  };
  $$(".gate").forEach(function (g) {
    var type = (g.getAttribute("data-gate") || "AND").toUpperCase();
    var fn = GATES[type] || GATES.AND;
    var state = { a: false, b: false };
    function render() {
      var y = fn(state.a, state.b) ? 1 : 0;
      $$("[data-in]", g).forEach(function (btn) {
        var k = btn.getAttribute("data-in");
        btn.classList.toggle("on", !!state[k]);
        btn.textContent = (k === "a" ? "A" : "B") + " = " + (state[k] ? 1 : 0);
      });
      var led = $("[data-out]", g);
      if (led) led.classList.toggle("on", y === 1);
      var yEl = $("[data-y]", g);
      if (yEl) yEl.textContent = "Y = " + y;
      $$("[data-truth] tr[data-a]", g).forEach(function (row) {
        var ra = row.getAttribute("data-a") === "1";
        var rb = row.getAttribute("data-b") === "1";
        row.classList.toggle("hl", ra === state.a && (type === "NOT" || rb === state.b));
      });
      var flow = $("[data-flow]", g);
      if (flow) flow.style.opacity = y === 1 ? "1" : ".25";
    }
    $$("[data-in]", g).forEach(function (btn) {
      btn.addEventListener("click", function () {
        var k = btn.getAttribute("data-in");
        state[k] = !state[k]; render();
      });
    });
    render();
  });

  /* ---- Binary converter: decimal <-> binary <-> hex, live ---- */
  $$(".converter").forEach(function (c) {
    var dec = $("[data-dec]", c), bin = $("[data-bin]", c), hex = $("[data-hex]", c);
    var out = $("[data-out]", c);
    function show(n) {
      if (isNaN(n)) { if (out) out.textContent = "Enter a number."; return; }
      if (dec) dec.value = n;
      if (bin) bin.value = n.toString(2);
      if (hex) hex.value = n.toString(16).toUpperCase();
      if (out) out.textContent = n + "₁₀ = " + n.toString(2) + "₂ = " + n.toString(16).toUpperCase() + "₁₆";
    }
    if (dec) dec.addEventListener("input", function () { show(parseInt(dec.value, 10)); });
    if (bin) bin.addEventListener("input", function () { show(parseInt(bin.value, 2)); });
    if (hex) hex.addEventListener("input", function () { show(parseInt(hex.value, 16)); });
    show(13);
  });

  /* ---- Ohm's-law calculator: sliders for V and R -> I and P ---- */
  $$(".ohm").forEach(function (o) {
    var v = $("[data-v]", o), r = $("[data-r]", o);
    var out = $("[data-out]", o);
    function render() {
      var V = parseFloat(v.value), R = parseFloat(r.value);
      var I = V / R, P = V * I;
      if (out) out.textContent = "V = " + V + " V · R = " + R + " Ω  →  I = V/R = " + I.toFixed(3) +
        " A (" + (I * 1000).toFixed(1) + " mA) · P = V×I = " + P.toFixed(3) + " W";
      var vl = $("[data-v-label]", o); if (vl) vl.textContent = V + " V";
      var rl = $("[data-r-label]", o); if (rl) rl.textContent = R + " Ω";
    }
    v.addEventListener("input", render); r.addEventListener("input", render);
    render();
  });

  /* ---- Quiz: instant feedback + per-lesson score ---- */
  $$(".quiz").forEach(function (quiz) {
    var total = $$(".q", quiz).length, answered = 0, correct = 0;
    var scoreEl = $("[data-score]", quiz);
    function renderScore() {
      if (scoreEl) scoreEl.textContent = correct + " / " + total + " correct (" + answered + " answered)";
    }
    $$(".q", quiz).forEach(function (q) {
      var done = false;
      $$(".opts button", q).forEach(function (btn) {
        btn.addEventListener("click", function () {
          if (done) return; done = true; answered++;
          var ok = btn.getAttribute("data-correct") === "1";
          btn.classList.add(ok ? "right" : "wrong");
          if (!ok) {
            var right = $(".opts button[data-correct='1']", q);
            if (right) right.classList.add("right");
          } else { correct++; }
          var fb = $(".fb", q);
          if (fb) {
            fb.textContent = ok ? "✓ Correct!" : "✗ Not quite — the highlighted answer is correct.";
            fb.className = "fb " + (ok ? "ok" : "no");
          }
          renderScore();
        });
      });
    });
    renderScore();
  });

  /* ---- Glossary search ---- */
  $$(".glossary").forEach(function (g) {
    var input = $("input", g);
    if (!input) return;
    input.addEventListener("input", function () {
      var needle = input.value.trim().toLowerCase();
      $$("dt", g).forEach(function (dt) {
        var dd = dt.nextElementSibling;
        var show = !needle || dt.textContent.toLowerCase().indexOf(needle) !== -1 ||
          (dd && dd.textContent.toLowerCase().indexOf(needle) !== -1);
        dt.style.display = show ? "" : "none";
        if (dd) dd.style.display = show ? "" : "none";
      });
    });
  });
})();
