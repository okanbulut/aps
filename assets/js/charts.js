// Shared chart helpers built on Observable Plot (global `Plot`, loaded from assets/js/vendor).
import { PROFILES, SHORT } from "./profiles.js";

const PIDS = PROFILES.map((p) => p.id);
export const profileColour = { domain: PIDS, range: PROFILES.map((p) => p.colour), tickFormat: (d) => SHORT[d] ?? d };
const FONT = "Archivo, Helvetica Neue, Arial, sans-serif";

export const fmtPct = (v, digits = 1) => (v == null ? "–" : `${(+v).toFixed(digits)}%`);

export function legend() {
  const div = document.createElement("div");
  div.className = "legend";
  div.setAttribute("aria-hidden", "true");
  div.innerHTML = PROFILES.map((p) => `<span class="chip" data-p="${p.id}">${p.short}</span>`).join("");
  return div;
}

export function width(el, max = 1100) {
  return Math.max(300, Math.min(max, el.clientWidth || 700));
}

const base = (el, extra = {}) => ({
  width: width(el),
  style: { fontFamily: FONT, fontSize: "13px", color: "#111417", background: "transparent", overflow: "visible" },
  ...extra,
});

function toCSV(columns, rows) {
  const esc = (v) => {
    const s = v == null ? "" : String(v);
    return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  return [columns.map((c) => esc(c.label)).join(","), ...rows.map((r) => columns.map((c) => esc(c.csv ? c.csv(r) : r[c.key])).join(","))].join("\n");
}
export { toCSV };

// Render a chart plus a "show as table" toggle and a CSV download.
// spec: { draw: (el) => SVG node, columns: [{key,label,format?,csv?,num?}], rows, name, legend? }
export function figure(el, spec) {
  el.innerHTML = "";
  if (spec.legend) el.append(legend());
  const chart = document.createElement("div");
  chart.className = "chart";
  el.append(chart);
  const draw = () => {
    chart.innerHTML = "";
    const node = spec.draw(chart);
    if (spec.label) node.setAttribute("aria-label", spec.label);
    node.setAttribute("role", "img");
    // Plot labels its inner groups; inside role="img" those labels are not allowed and not read.
    node.querySelectorAll("g[aria-label], g[aria-description]").forEach((g) => { g.removeAttribute("aria-label"); g.removeAttribute("aria-description"); });
    chart.append(node);
    // Let keyboard users scroll a chart that is wider than the screen.
    if (chart.scrollWidth > chart.clientWidth + 1) { chart.tabIndex = 0; chart.setAttribute("aria-label", "Chart, scrolls sideways"); } else chart.removeAttribute("tabindex");
  };
  draw();
  let last = chart.clientWidth;
  new ResizeObserver(() => {
    if (Math.abs(chart.clientWidth - last) > 30) { last = chart.clientWidth; draw(); }
  }).observe(chart);

  const tableWrap = document.createElement("div");
  tableWrap.className = "table-scroll";
  tableWrap.hidden = true;
  const t = document.createElement("table");
  t.innerHTML = `<thead><tr>${spec.columns.map((c) => `<th scope="col"${c.num ? ' class="num"' : ""}>${c.label}</th>`).join("")}</tr></thead>
    <tbody>${spec.rows.map((r) => `<tr>${spec.columns.map((c) => `<td${c.num ? ' class="num"' : ""}>${c.format ? c.format(r) : r[c.key] ?? "–"}</td>`).join("")}</tr>`).join("")}</tbody>`;
  tableWrap.append(t);

  const tools = document.createElement("div");
  tools.className = "chart-tools";
  const btn = document.createElement("button");
  btn.type = "button";
  btn.textContent = "Show as table";
  btn.setAttribute("aria-expanded", "false");
  btn.addEventListener("click", () => {
    tableWrap.hidden = !tableWrap.hidden;
    btn.textContent = tableWrap.hidden ? "Show as table" : "Hide table";
    btn.setAttribute("aria-expanded", String(!tableWrap.hidden));
  });
  const a = document.createElement("a");
  a.textContent = "Download CSV";
  a.download = `aps-${spec.name}.csv`;
  a.href = URL.createObjectURL(new Blob([toCSV(spec.columns, spec.rows)], { type: "text/csv" }));
  tools.append(btn, a);
  el.append(tools, tableWrap);
}

// 100% stacked horizontal bars of profile shares. rows: {y, profile, value (0-100), label?}
export function stackedProfiles(el, rows, { y = "y", yDomain, highlight, valueLabel = "Share of adults (%)", marginLeft = 120, tip = (d) => `${SHORT[d.profile]}: ${fmtPct(d.value)}` } = {}) {
  return Plot.plot(base(el, {
    marginLeft, marginRight: 12, height: 54 + (yDomain?.length ?? new Set(rows.map((r) => r[y])).size) * 38,
    x: { label: valueLabel, labelAnchor: "center", labelArrow: "none", domain: [0, 100], grid: true, ticks: 5 }, marginBottom: 40,
    y: { label: null, domain: yDomain, tickFormat: (d) => (d === highlight ? `${d} ●` : d) },
    color: profileColour,
    marks: [
      Plot.barX(rows, Plot.stackX({ x: "value", y, fill: "profile", order: PIDS, stroke: "#fff", strokeWidth: 1, inset: 0.5, tip: true, title: tip })),
      Plot.textX(rows.filter((r) => r.value >= 8), Plot.stackX({ x: "value", y, z: "profile", order: PIDS, text: (d) => Math.round(d.value), fill: (d) => (d.profile === "P2" ? "#111417" : "#fff"), fontSize: 12, fontWeight: 600 })),
      Plot.ruleX([0]),
    ],
  }));
}

// Simple horizontal bars. rows: {label, value}
export function hbars(el, rows, { xLabel = "Job postings requiring APS (%)", marginLeft = 300, sort = true, colour = "#0d5c63", approx = false } = {}) {
  const data = sort ? [...rows].sort((a, b) => b.value - a.value) : rows;
  return Plot.plot(base(el, {
    marginLeft: width(el) < 560 ? 170 : marginLeft, marginRight: 50, marginBottom: 40, height: 40 + data.length * 32,
    x: { label: xLabel, labelAnchor: "center", labelArrow: "none", grid: true, domain: [0, Math.max(60, ...data.map((d) => d.value))] },
    y: { label: null, domain: data.map((d) => d.label), tickFormat: (d) => (width(el) < 560 && d.length > 26 ? d.slice(0, 24) + "…" : d) },
    marks: [
      Plot.barX(data, { x: "value", y: "label", fill: colour, tip: true, title: (d) => `${d.label}: ${approx && d.approx ? "≈ " : ""}${fmtPct(d.value)}` }),
      Plot.textX(data, { x: "value", y: "label", text: (d) => `${d.approx ? "≈" : ""}${d.value.toFixed(1)}`, dx: 4, textAnchor: "start", fontSize: 12 }),
      Plot.ruleX([0]),
    ],
  }));
}
