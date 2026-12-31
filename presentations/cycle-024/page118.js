// Reading 118, the page: ice that crosses nothing but answers late, the chance rates on monthly sea ice, what each sentence calls irreversible, and the last three predictions.
(function () {
  "use strict";
  const D = window.DATA118, { $, el, put, buttons, narrow, f, r0 } = window.DRAW, TAUS = [0, 10, 30, 100, 300], NAME = { west: "West Antarctica", greenland: "Greenland" };
  const WORDS = "none one two three four five six seven eight nine".split(" "), word = (n) => WORDS[n] || String(n), cap = (s) => s[0].toUpperCase() + s.slice(1);
  const row = (s, stop, d) => D.late[s].cases.find((c) => c[0] === stop && c[1] === d), W = row("west", 2026, 100), G = row("greenland", 2026, 100);

  // ---------- how long to wait, by how late harmless ice answers ----------
  let pace = 100;
  const years = (s, t) => { const c = row(s, 2026, pace); return TAUS[t] === 0 ? c[2] : c[4][t] && c[4][t][0]; };
  function drawWait() {
    const thin = narrow(), w = thin ? 390 : 1000, L = thin ? 8 : 210, R = thin ? 34 : 90, ROW = thin ? 64 : 46, TOP = 40, H = TOP + TAUS.length * ROW + 30, MAX = thin ? 460 : 430, svg = $("wait"); svg.replaceChildren(); svg.setAttribute("viewBox", `0 0 ${w} ${H}`);
    const X = (v) => L + v / MAX * (w - L - R), end = TOP + TAUS.length * ROW;
    el(svg, "text", { x: 4, y: 14 }, thin ? "years after the warming stops" : "harmless ice answers"); if (!thin) el(svg, "text", { x: L, y: 14 }, "years after the warming stops until the record can tell");
    for (let v = 0; v <= 400; v += 100) { el(svg, "line", { class: v ? "grid" : "zero", x1: X(v), x2: X(v), y1: TOP - 8, y2: end }); el(svg, "text", { x: X(v), y: end + 18, "text-anchor": v ? "middle" : "start" }, v); }
    el(svg, "line", { class: "stopline", x1: X(80), x2: X(80), y1: TOP - 8, y2: end }); el(svg, "text", { x: X(80) + 5, y: TOP - 10 }, "a lifetime, 80 years");
    TAUS.forEach((tau, t) => {
      const y = TOP + t * ROW, label = tau ? `in ${tau} years` : "at once, as drawn first"; el(svg, "text", { class: "strong", x: thin ? L : L - 14, y: thin ? y + 14 : y + 27, "text-anchor": thin ? "start" : "end" }, label);
      ["west", "greenland"].forEach((s, j) => {
        const v = years(s, t), at = y + (thin ? 28 : 14) + j * (thin ? 18 : 17), c = s === "west" ? "var(--fg)" : "var(--follows)", g = el(svg, "g", { "data-s": s, "data-tau": tau, "data-years": v === null ? "never" : v });
        el(g, "line", { x1: X(0), x2: v === null ? w - R : X(v), y1: at, y2: at, stroke: c, "stroke-width": 3, "stroke-dasharray": v === null ? "2 6" : "none" });
        const ends = pace === 100 && tau && v !== null ? D.spread[s][tau] : null;                          // both programs, seven runs
        if (ends) { el(g, "rect", { x: X(ends[0]), y: at - 6, width: Math.max(X(ends[1]) - X(ends[0]), 1), height: 12, fill: c, opacity: .3 }); g.dataset.ends = ends.join(); }
        if (v !== null) el(g, "circle", { cx: X(v), cy: at, r: 5, fill: c });
        el(g, "text", { class: "strong", x: v === null ? w - R + (thin ? -4 : 6) : X(Math.max(v, ends ? ends[1] : 0)) + 10, y: v === null && thin ? at - 4 : at + 4, "text-anchor": v === null && thin ? "end" : "start" }, v === null ? "over 600" : v);
        el(g, "title", {}, `${NAME[s]}, harmless ice answers ${tau ? "in " + tau + " years" : "at once"}: ${v === null ? "not within 600 years" : v + " years"}`);
      });
    });
  }
  buttons($("wt-pace"), [["50", "50"], ["100", "100"], ["200", "200 years"]], "100", (k) => { pace = +k; drawWait(); });

  // ---------- figures in the text ----------
  const better = ["west", "greenland"].flatMap((s) => TAUS.slice(1).map((t) => -D.fits[s][t])), all = (s, t) => D.late[s].cases.map((c) => c[3][t]);
  const SE = "standard_errors_above_where_2_are_needed", KEEP = "first years keep their slope", BOTH = "slope taken off the first years", STRICT = "stricter", A = D.sea["antarctic 2015"], N = D.sea["arctic 2025"], under = (v) => (v < 1 ? "fewer than 1" : r0(v));
  const text = {
    "lt-w10": r0(W[3][1]), "lt-g10": r0(G[3][1]), "lt-w30": D.spread.west[30].join(" to "), "lt-g30": D.spread.greenland[30].join(" to "), "lt-w10b": r0(W[3][1]), "lt-g10b": r0(G[3][1]), "lt-w30s": W[4][2][1], "lt-g30s": G[4][2][1], "lt-w30n": W[4][2][2], "lt-g30n": G[4][2][2],
    "lt-worse": `${f(Math.min(...better), 1)} to ${f(Math.max(...better), 1)}`, "lt-lo": r0(Math.min(...all("west", 1), ...all("greenland", 1))), "lt-hi": r0(Math.max(...all("west", 1), ...all("greenland", 1))),
    "sc-se": f(A.means[STRICT][SE][0], 2), "sc-se2": f(A.means[STRICT][SE][0], 2), "sc-arc": f(N.means[BOTH][SE][0], 2), "sc-arc2": f(N.means[BOTH][SE][0], 2), "sc-ar4": f(N.lines[BOTH][SE][0], 2), "sc-ar5": f(N.lines[BOTH][SE][0], 2),
    "sc-any": r0(A.means[KEEP].any), "sc-three": r0(A.means[KEEP].as_many_or_more), "sc-anys": r0(A.means[STRICT].any), "sc-two": r0(A.means[STRICT].as_many_or_more), "sc-anyn": r0(N.means[KEEP].any), "sc-anyb": r0(N.means[BOTH].any), "sc-anyl": r0(N.lines[KEEP].any), "sc-lines": r0(A.lines[KEEP].as_many_or_more),
    "kd-move": D.kinds.both_readers.movement, "kd-change": D.kinds.both_readers.change, "kd-loss": D.kinds.both_readers.loss, "kd-follows": D.kinds.both_readers.follows };
  for (const k in text) if ($(k)) put(k, text[k]);

  // ---------- the last predictions ----------
  const V = D.verdicts, P = [["P232", "On both long records ice that answers in 10, 30, 100 or 300 years fits as well as ice that answers at once, within 1.92 log-likelihood units.", `All eight fit, each by ${f(Math.min(...better), 1)} to ${f(Math.max(...better), 1)} units better than ice that answers at once.`],
    ["P233", "If harmless ice answers in ten years, the alarm read 57 and 84 years after the stop is false in at least 20 of 100 cases, for both sheets.", `${f(W[3][1], 1)} of 100 in West Antarctica, ${f(G[3][1], 1)} in Greenland.`],
    ["P234", "If it answers in thirty years, telling it from the runaway takes more than a hundred years after the stop, in the best case, for both sheets.", `${W[4][2][0]} years in West Antarctica, ${G[4][2][0]} in Greenland. Over seven runs of two programs ${D.spread.west[30].join(" to ")} and ${D.spread.greenland[30].join(" to ")}.`]];
  for (const [id, said, found] of P) {
    const tr = document.createElement("tr"); tr.dataset.pred = id; tr.dataset.held = V[id];
    [id, said, V[id], found].forEach((v, i) => { const td = document.createElement("td"); td.textContent = v; if (i === 2) td.className = V[id]; tr.appendChild(td); }); $("ptable").appendChild(tr);
  }
  drawWait(); let was = narrow(); window.addEventListener("resize", () => { if (narrow() !== was) { was = narrow(); drawWait(); } });
})();
