// Renders content/publications.json. To add an output, edit that file only.
const TYPES = { report: "Report", slides: "Slides", brief: "Policy briefs", article: "Article", talk: "Talk", dataset: "Data", video: "Video" };
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const fmtDate = (d) => new Date(`${d}T12:00:00`).toLocaleDateString("en-CA", { year: "numeric", month: "long", day: "numeric" });

export async function renderPublications(el, { limit, root = "" } = {}) {
  const items = await fetch(`${root}content/publications.json`).then((r) => r.json());
  items.sort((a, b) => b.date.localeCompare(a.date));
  const list = (limit ? items.slice(0, limit) : items).map((p) => {
    const soon = p.status === "coming_soon";
    const href = /^https?:/.test(p.url) ? p.url : root + p.url;
    return `<li><span class="type">${esc(TYPES[p.type] ?? p.type)}</span><div>
      <a class="title" href="${esc(href)}">${esc(p.title)}</a>${soon ? '<span class="badge">Coming soon</span>' : ""}
      <div class="small">${p.authors ? esc(p.authors) + " · " : ""}${fmtDate(p.date)}${p.note ? " · " + esc(p.note) : ""}</div></div></li>`;
  });
  el.innerHTML = `<ul class="outputs">${list.join("")}</ul>`;
}

for (const el of document.querySelectorAll("[data-publications]")) {
  renderPublications(el, { limit: Number(el.dataset.limit) || undefined }).catch(() => {
    el.innerHTML = '<p>See <a href="team.html#deliverables">deliverables</a>.</p>';
  });
}
