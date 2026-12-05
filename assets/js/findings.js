// Findings page charts. Data: data/findings.json (report chart data) and data/indicators.json.
import { PROFILES, SHORT } from "./profiles.js";
import { figure, stackedProfiles, hbars, fmtPct, profileColour, width } from "./charts.js";

const FONT = "Archivo, Helvetica Neue, Arial, sans-serif";
const style = { fontFamily: FONT, fontSize: "13px", color: "#111417", background: "transparent", overflow: "visible" };
// Values read from the report's figures rather than printed in its text or tables.
const APPROX = {
  teer: (r) => /^[234]/.test(r.category),
  occupation: (r) => /^[56]/.test(r.category),
  by_year: (r) => r.year > 2021 && r.year < 2025,
};
const PROFILE_COLS = PROFILES.map((p) => ({ key: p.id, label: p.short, num: true, format: (r) => fmtPct(r[p.id]) }));

function wide(rows, key) {
  const out = new Map();
  for (const r of rows) {
    const k = r[key];
    if (!out.has(k)) out.set(k, { [key]: k });
    out.get(k)[r.profile ?? r.series] = r.value;
  }
  return [...out.values()];
}

const renderers = {
  country_shares(el, f) {
    const order = ["Canada", "United Kingdom", "Germany", "Japan", "Norway", "Finland"];
    const rows = f.country_shares.rows;
    figure(el, {
      name: "profiles-by-country", legend: true, label: "Stacked bars of APS profile shares in six countries",
      draw: (c) => stackedProfiles(c, rows, { y: "country", yDomain: order, highlight: "Canada" }),
      columns: [{ key: "country", label: "Country" }, ...PROFILE_COLS], rows: wide(rows, "country"),
    });
  },
  profile_means(el, f, ind) {
    const rows = ind.rows.filter((r) => r.country === "All");
    const order = [...new Set(rows.map((r) => r.indicator))];
    figure(el, {
      name: "profile-indicator-means", legend: true, label: "Dot plot of mean scores on eleven APS indicators for each profile",
      draw: (c) => Plot.plot({
        width: width(c), style, marginLeft: width(c) < 560 ? 170 : 290, marginRight: 16, height: 40 + order.length * 34,
        x: { label: "Mean indicator score (international metric, 0 = average)", labelAnchor: "center", labelArrow: "none", grid: true }, marginBottom: 40,
        y: { label: null, domain: order },
        color: profileColour,
        marks: [
          Plot.ruleX([0], { stroke: "#9aa3ab" }),
          Plot.ruleY(order, { stroke: "#eef0f2" }),
          Plot.dot(rows, { x: "mean", y: "indicator", fill: "profile", r: 6, stroke: "#fff", tip: true, title: (d) => `${SHORT[d.profile]}\n${d.indicator}: ${d.mean.toFixed(2)}` }),
        ],
      }),
      columns: [{ key: "indicator", label: "Indicator" }, ...PROFILES.map((p) => ({ key: p.id, label: p.short, num: true, format: (r) => r[p.id].toFixed(2) }))],
      rows: (() => { const m = new Map(); rows.forEach((r) => { if (!m.has(r.indicator)) m.set(r.indicator, { indicator: r.indicator }); m.get(r.indicator)[r.profile] = r.mean; }); return [...m.values()]; })(),
    });
  },
  canada_groups(el, f) {
    const rows = f.canada_groups.rows.map((r) => ({ ...r, y: r.group }));
    const order = [...new Set(rows.map((r) => r.y))];
    figure(el, {
      name: "canada-groups", legend: true, label: "Stacked bars of APS profile shares by gender, country of birth and Indigenous identity in Canada",
      draw: (c) => stackedProfiles(c, rows, { y: "y", yDomain: order, marginLeft: 120 }),
      columns: [{ key: "group", label: "Group" }, ...PROFILE_COLS], rows: wide(rows, "group"),
    });
  },
  gini(el, f) {
    const short = (p) => p.replace("Foreign-born or foreign-language indicator", "Foreign-born or foreign-language").replace("Birthplace and language background", "Birthplace and language");
    const rows = f.gini.rows.map((r) => ({ ...r, predictor: short(r.predictor) }));
    const outcomes = [...new Set(rows.map((r) => r.series))];
    const max = Math.max(...rows.map((r) => r.value));
    figure(el, {
      name: "gini-importance", label: "Bar charts of predictor importance for four work outcomes, with APS profile highlighted",
      draw: (c) => {
        const wrap = document.createElement("div");
        const two = c.clientWidth > 760;
        wrap.style.cssText = `display:grid;grid-template-columns:${two ? "1fr 1fr" : "1fr"};gap:1.2rem 2rem`;
        const w = two ? (c.clientWidth - 34) / 2 : c.clientWidth;
        for (const o of outcomes) {
          const data = rows.filter((r) => r.series === o && r.value > 0).sort((a, b) => b.value - a.value);
          const box = document.createElement("div");
          box.innerHTML = `<p style="font-weight:650;margin:0 0 .3rem">${o}</p>`;
          box.append(Plot.plot({
            width: Math.max(300, w), style, marginLeft: 200, marginRight: 36, marginBottom: 36, height: 50 + data.length * 26,
            x: { label: "Gini importance", labelAnchor: "center", labelArrow: "none", domain: [0, max], grid: true, ticks: 4 },
            y: { label: null, domain: data.map((d) => d.predictor) },
            marks: [
              Plot.barX(data, { x: "value", y: "predictor", fill: (d) => (d.predictor === "APS profile membership" ? "#0d5c63" : "#b9c3cb"), tip: true, title: (d) => `${d.predictor}: ${d.value.toFixed(1)}` }),
              Plot.textX(data, { x: "value", y: "predictor", text: (d) => d.value.toFixed(0), dx: 4, textAnchor: "start", fontSize: 11.5 }),
              Plot.ruleX([0]),
            ],
          }));
          wrap.append(box);
        }
        return wrap;
      },
      columns: [{ key: "predictor", label: "Predictor" }, ...outcomes.map((o) => ({ key: o, label: o, num: true, format: (r) => (r[o] ?? 0).toFixed(1) }))],
      rows: (() => { const m = new Map(); rows.forEach((r) => { if (!m.has(r.predictor)) m.set(r.predictor, { predictor: r.predictor }); m.get(r.predictor)[r.series] = r.value; }); return [...m.values()]; })(),
    });
  },
  teer(el, f) { bars(el, f, "teer", "category", "aps-by-teer", false); },
  occupation(el, f) { bars(el, f, "occupation", "category", "aps-by-occupation", true); },
  by_year(el, f) {
    const rows = f.by_year.rows.map((r) => ({ ...r, approx: APPROX.by_year(r) }));
    figure(el, {
      name: "aps-by-year", label: "Line chart of job postings requiring APS from 2021 to 2025",
      draw: (c) => Plot.plot({
        width: width(c, 720), style, height: 260, marginRight: 30,
        x: { label: null, tickFormat: "d", ticks: rows.map((d) => d.year) },
        y: { label: "Job postings requiring APS (%)", domain: [0, 40], grid: true },
        marks: [
          Plot.lineY(rows, { x: "year", y: "value", stroke: "#0d5c63", strokeWidth: 2.5 }),
          Plot.dot(rows, { x: "year", y: "value", fill: "#0d5c63", r: 4.5, tip: true, title: (d) => `${d.year}: ${d.approx ? "≈ " : ""}${fmtPct(d.value)}` }),
          Plot.text(rows, { x: "year", y: "value", text: (d) => `${d.approx ? "≈" : ""}${d.value.toFixed(1)}%`, dy: -14, fontWeight: 600 }),
          Plot.ruleY([0]),
        ],
      }),
      columns: [{ key: "year", label: "Year" }, { key: "value", label: "Postings requiring APS (%)", num: true, format: (r) => `${r.approx ? "≈ " : ""}${r.value.toFixed(1)}` }],
      rows,
    });
  },
  teer_profiles(el, f) {
    const rows = f.teer_profiles.rows.filter((r) => r.profile);
    const cats = [...new Set(rows.map((r) => r.category))];
    const shortTeer = (c) => `TEER ${c[0]}`;
    figure(el, {
      name: "teer-by-profile", label: "Stacked bars of TEER categories within each APS profile",
      draw: (c) => Plot.plot({
        width: width(c), style, marginLeft: 110, marginRight: 12, height: 230,
        x: { label: "Share of workers in the profile (%)", labelAnchor: "center", labelArrow: "none", domain: [0, 100], grid: true }, marginBottom: 40,
        y: { label: null, domain: PROFILES.map((p) => p.id), tickFormat: (d) => SHORT[d] },
        color: { legend: true, domain: cats, tickFormat: shortTeer, range: ["#08306b", "#2171b5", "#4292c6", "#6baed6", "#9ecae1", "#c6dbef"] },
        marks: [
          Plot.barX(rows, Plot.stackX({ x: "value", y: "profile", fill: "category", order: cats, stroke: "#fff", tip: true, title: (d) => `${SHORT[d.profile]}\n${d.category}: ${fmtPct(d.value)}` })),
          Plot.ruleX([0]),
        ],
      }),
      columns: [{ key: "category", label: "TEER category" }, { key: "All workers", label: "All workers", num: true, format: (r) => fmtPct(r["All workers"]) }, ...PROFILE_COLS],
      rows: wide(f.teer_profiles.rows, "category"),
    });
  },
};

const SHORT_LABELS = {
  "1 – University degree (bachelor's, master's or doctorate)": "1 – University degree",
  "2 – Post-secondary education or apprenticeship program of 2 to 3 years": "2 – College or apprenticeship, 2 to 3 years",
  "3 – Post-secondary education or apprenticeship program of less than 2 years": "3 – College or apprenticeship, under 2 years",
  "5 – Work demonstration and no formal education requirements": "5 – No formal education required",
  "4 – Education, law, social/community/government services": "4 – Education, law, social and government",
  "8 – Natural resources, agriculture and related production": "8 – Natural resources and agriculture",
};
const shortLabel = (l) => SHORT_LABELS[l] ?? l;

function bars(el, f, key, field, name, sort) {
  const rows = f[key].rows.map((r) => ({ label: shortLabel(r[field]), value: r.value, approx: APPROX[key]?.(r) ?? false }));
  figure(el, {
    name, label: `Bar chart: ${f[key].title}`,
    draw: (c) => hbars(c, rows, { sort, approx: true }),
    columns: [{ key: "label", label: "Category" }, { key: "value", label: "Postings requiring APS (%)", num: true, format: (r) => `${r.approx ? "≈ " : ""}${r.value.toFixed(1)}` }],
    rows,
  });
}

const [findings, indicators] = await Promise.all([
  fetch("data/findings.json").then((r) => r.json()),
  fetch("data/indicators.json").then((r) => r.json()),
]);
for (const el of document.querySelectorAll("[data-figure]")) {
  try { renderers[el.dataset.figure](el, findings, indicators); }
  catch (e) { el.textContent = "This chart could not be drawn."; console.error(e); }
}
