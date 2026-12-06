// Comparative Dashboard. Data: data/*.json built by scripts/build_data.py.
import { PROFILES, SHORT } from "./profiles.js";
import { figure, stackedProfiles, fmtPct, profileColour, width } from "./charts.js";

const FONT = "Archivo, Helvetica Neue, Arial, sans-serif";
const style = { fontFamily: FONT, fontSize: "13px", color: "#111417", background: "transparent", overflow: "visible" };
const COUNTRIES = ["Canada", "Finland", "Germany", "Japan", "Norway", "United Kingdom"];
const DOMAINS = { aps: "Adaptive problem solving", literacy: "Literacy", numeracy: "Numeracy" };
const ci = (share, se) => (se == null ? "" : ` (95% CI ${fmtPct(100 * Math.max(0, share - 1.96 * se))} to ${fmtPct(100 * Math.min(1, share + 1.96 * se))})`);
const pct = (v) => (v == null ? null : 100 * v);

function select(id, options, value) {
  const s = document.getElementById(id);
  s.innerHTML = options.map(([v, l]) => `<option value="${v}"${v === value ? " selected" : ""}>${l}</option>`).join("");
  return s;
}

const load = (n) => fetch(`data/${n}.json`).then((r) => r.json());
const [shares, indicators, groups, skills] = await Promise.all(["shares_country", "indicators", "groups", "skills"].map(load));

// 1. Profiles across countries
export function viewCountries(el) {
  const rows = shares.rows.map((r) => ({ ...r, value: pct(r.share) }));
  const order = [...COUNTRIES].sort((a, b) => (a === "Canada" ? -1 : b === "Canada" ? 1 : 0));
  const wideRows = order.map((c) => Object.fromEntries([["country", c], ["n", rows.find((r) => r.country === c).n], ...rows.filter((r) => r.country === c).map((r) => [r.profile, r])]));
  figure(el, {
    name: "profiles-by-country", legend: true, label: "Stacked bars of APS profile shares in six countries",
    draw: (c) => stackedProfiles(c, rows, { y: "country", yDomain: order, highlight: "Canada", tip: (d) => `${d.country}, ${SHORT[d.profile]}: ${fmtPct(d.value)}${ci(d.share, d.se)}` }),
    columns: [{ key: "country", label: "Country" }, { key: "n", label: "Respondents", num: true },
      ...PROFILES.map((p) => ({ key: p.id, label: `${p.short} (%)`, num: true, format: (r) => `${fmtPct(r[p.id].value)} <span class="small">±${(196 * r[p.id].se).toFixed(1)}</span>`, csv: (r) => r[p.id].value.toFixed(2) })),
      ...PROFILES.map((p) => ({ key: `${p.id}se`, label: `${p.short} SE`, csv: (r) => (100 * r[p.id].se).toFixed(2), format: (r) => (100 * r[p.id].se).toFixed(2), num: true }))],
    rows: wideRows,
  });
}

// 2. What each profile looks like
export function viewIndicators(el, country) {
  const rows = indicators.rows.filter((r) => r.country === country);
  const order = [...new Set(rows.map((r) => r.indicator))];
  const table = order.map((i) => Object.fromEntries([["indicator", i], ...rows.filter((r) => r.indicator === i).map((r) => [r.profile, r.mean])]));
  figure(el, {
    name: `indicators-${country.toLowerCase().replace(/ /g, "-")}`, legend: true, label: `Dot plot of mean APS indicator scores by profile, ${country}`,
    draw: (c) => Plot.plot({
      width: width(c), style, marginLeft: width(c) < 560 ? 172 : 290, marginRight: 16, marginBottom: 40, height: 50 + order.length * 34,
      x: { label: width(c) < 560 ? "Mean indicator score" : "Mean indicator score (common international metric)", labelAnchor: "center", labelArrow: "none", grid: true },
      y: { label: null, domain: order, tickFormat: (d) => (width(c) < 560 ? d.replace("Metacognitive", "Metacog.").replace("Cognitive", "Cog.").replace(" information environment", " info. env.").replace("searching for", "finding").replace("defining the problem", "defining") : d) },
      color: profileColour,
      marks: [
        Plot.ruleX([0], { stroke: "#9aa3ab" }),
        Plot.ruleY(order, { stroke: "#eef0f2" }),
        Plot.dot(rows, { x: "mean", y: "indicator", fill: "profile", r: 6, stroke: "#fff", tip: true, title: (d) => `${SHORT[d.profile]}\n${d.indicator}: ${d.mean.toFixed(2)}` }),
      ],
    }),
    columns: [{ key: "indicator", label: "Indicator" }, ...PROFILES.map((p) => ({ key: p.id, label: p.short, num: true, format: (r) => r[p.id].toFixed(2) }))],
    rows: table,
  });
}

// 3. Who is in each profile
export function viewGroups(el, country, variable, note) {
  const meta = groups.variables.find((v) => v.id === variable);
  const rows = groups.rows.filter((r) => r.country === country && r.variable === variable);
  if (rows.every((r) => r.status === "not_released")) {
    el.innerHTML = `<div class="callout grey"><p><strong>${meta.label}: Not released by this country.</strong> ${country}'s public-use PIAAC file does not include this variable. Choose another country or variable.</p></div>`;
    note.textContent = "";
    return;
  }
  const cats = meta.categories;
  const ok = rows.filter((r) => r.status === "ok").map((r) => ({ ...r, y: r.category, value: pct(r.share) }));
  const few = cats.filter((c) => rows.some((r) => r.category === c && r.status === "too_few"));
  const tableRows = cats.map((c) => {
    const rs = rows.filter((r) => r.category === c);
    return Object.fromEntries([["category", c], ["n", rs[0]?.n ?? 0], ["status", rs[0]?.status], ...rs.map((r) => [r.profile, r])]);
  });
  figure(el, {
    name: `groups-${country.toLowerCase().replace(/ /g, "-")}-${variable}`, legend: true, label: `Stacked bars of APS profile shares by ${meta.label.toLowerCase()}, ${country}`,
    draw: (c) => {
      const svg = stackedProfiles(c, ok, {
        y: "y", yDomain: cats, marginLeft: width(c) < 560 ? 150 : 260,
        tip: (d) => `${d.category} (n = ${d.n})\n${SHORT[d.profile]}: ${fmtPct(d.value)}${ci(d.share, d.se)}`,
      });
      return few.length ? Plot.plot({
        width: width(c), style, marginLeft: width(c) < 560 ? 150 : 260, marginRight: 12, marginBottom: 40, height: 54 + cats.length * 38,
        x: { label: "Share of adults (%)", labelAnchor: "center", labelArrow: "none", domain: [0, 100], grid: true, ticks: 5 },
        y: { label: null, domain: cats, tickFormat: (d) => (width(c) < 560 && d.length > 22 ? d.slice(0, 20) + "…" : d) },
        color: profileColour,
        marks: [
          Plot.barX(ok, Plot.stackX({ x: "value", y: "y", fill: "profile", order: PROFILES.map((p) => p.id), stroke: "#fff", inset: 0.5, tip: true, title: (d) => `${d.category} (n = ${d.n})\n${SHORT[d.profile]}: ${fmtPct(d.value)}${ci(d.share, d.se)}` })),
          Plot.barX(few, { x1: 0, x2: 100, y: (d) => d, fill: "#f1f2f3", stroke: "#c9ced3", strokeDasharray: "3,3" }),
          Plot.text(few, { x: 50, y: (d) => d, text: () => "too few respondents to report", fill: "#5f6770", fontStyle: "italic" }),
          Plot.ruleX([0]),
        ],
      }) : svg;
    },
    columns: [{ key: "category", label: meta.label }, { key: "n", label: "Respondents", num: true },
      ...PROFILES.map((p) => ({ key: p.id, label: `${p.short} (%)`, num: true,
        format: (r) => (r.status === "ok" ? fmtPct(pct(r[p.id].share)) : "too few"),
        csv: (r) => (r.status === "ok" ? pct(r[p.id].share).toFixed(2) : "") }))],
    rows: tableRows,
  });
  note.textContent = few.length ? `Groups with fewer than ${groups.min_n} respondents are not shown.` : "";
}

// 4. Skills by profile
export function viewSkills(el, domain) {
  const rows = skills.rows.filter((r) => r.domain === domain).map((r) => ({ ...r, lo: r.mean - 1.96 * r.se, hi: r.mean + 1.96 * r.se }));
  const table = COUNTRIES.map((c) => Object.fromEntries([["country", c], ...rows.filter((r) => r.country === c).map((r) => [r.profile, r])]));
  figure(el, {
    name: `skills-${domain}`, legend: true, label: `Mean ${DOMAINS[domain].toLowerCase()} scores by APS profile and country`,
    draw: (c) => Plot.plot({
      width: width(c), style, marginLeft: 120, marginRight: 16, marginBottom: 40, height: 60 + COUNTRIES.length * 46,
      x: { label: width(c) < 560 ? "Mean score (PIAAC scale)" : `Mean ${DOMAINS[domain].toLowerCase()} score (PIAAC scale)`, labelAnchor: "center", labelArrow: "none", grid: true, nice: true },
      y: { label: null, domain: COUNTRIES },
      color: profileColour,
      marks: [
        Plot.ruleY(COUNTRIES, { stroke: "#eef0f2" }),
        Plot.ruleY(rows, { y: "country", x1: "lo", x2: "hi", stroke: "profile", strokeWidth: 2, strokeOpacity: 0.5 }),
        Plot.dot(rows, { x: "mean", y: "country", fill: "profile", r: 6, stroke: "#fff", tip: true, title: (d) => `${d.country}, ${SHORT[d.profile]}\nMean ${d.mean.toFixed(0)} (95% CI ${d.lo.toFixed(0)} to ${d.hi.toFixed(0)})` }),
      ],
    }),
    columns: [{ key: "country", label: "Country" }, ...PROFILES.map((p) => ({ key: p.id, label: p.short, num: true, format: (r) => `${r[p.id].mean.toFixed(0)} <span class="small">±${(1.96 * r[p.id].se).toFixed(0)}</span>`, csv: (r) => r[p.id].mean.toFixed(1) }))],
    rows: table,
  });
}

// Wire up controls
viewCountries(document.getElementById("v-countries"));

const indCountry = select("ind-country", [["All", "All six countries"], ...COUNTRIES.map((c) => [c, c])], "All");
const drawInd = () => viewIndicators(document.getElementById("v-indicators"), indCountry.value);
indCountry.addEventListener("change", drawInd); drawInd();

const grpCountry = select("grp-country", COUNTRIES.map((c) => [c, c]), "Canada");
const grpVar = select("grp-variable", groups.variables.map((v) => [v.id, v.label]), "age");
const drawGrp = () => viewGroups(document.getElementById("v-groups"), grpCountry.value, grpVar.value, document.getElementById("grp-note"));
grpCountry.addEventListener("change", drawGrp); grpVar.addEventListener("change", drawGrp); drawGrp();

const skDomain = select("sk-domain", Object.entries(DOMAINS), "aps");
const drawSk = () => viewSkills(document.getElementById("v-skills"), skDomain.value);
skDomain.addEventListener("change", drawSk); drawSk();
