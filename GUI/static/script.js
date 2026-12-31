const $ = id => document.getElementById(id);
const keys = ["country", "capital", "population"];
let data = [], sortKey = null, asc = true;
 
function render() {
  const q = $("search").value.toLowerCase();
  const list = data.filter(d => (d.country + " " + d.capital).toLowerCase().includes(q));
  if (sortKey) list.sort((a, b) => {
    const r = sortKey === "population"
      ? Number(a[sortKey]) - Number(b[sortKey])
      : a[sortKey].localeCompare(b[sortKey]);
    return asc ? r : -r;
  });
  $("rows").replaceChildren();
  for (const item of list) {
    const tr = $("rows").insertRow();
    for (const k of keys)
      tr.insertCell().textContent = k === "population" ? Number(item[k]).toLocaleString() : item[k];
  }
}
 
function show(s) {
  const running = s.state === "running", done = s.state === "done";
  $("run").disabled = running;
  $("csv").classList.toggle("off", !done);
  $("status").textContent = s.message;
  $("status").className = running ? "spin" : done ? "ok" : s.state === "error" ? "bad" : "";
  $("file").textContent = done ? `${s.filename} saved at ${s.path}` : "";
  if (!done) return;
  data = s.rows;
  render();
  $("total").textContent = data.length;
  $("pop").textContent = new Intl.NumberFormat("en", { notation: "compact" })
    .format(data.reduce((sum, d) => sum + Number(d.population), 0));
  $("time").textContent = s.seconds + " s";
}
 
async function poll() {
  try {
    const s = await (await fetch("/api/status")).json();
    show(s);
    if (s.state === "running") setTimeout(poll, 800);
  } catch {
    show({ state: "error", message: "Cannot reach the server. Check that app.py is running, then reload." });
  }
}
 
$("run").onclick = async () => {
  show({ state: "running", message: "Starting the scraper..." });
  try {
    const res = await fetch("/api/run", { method: "POST", headers: { "X-Requested-With": "scraper-ui" } });
    if (!res.ok && res.status !== 409) throw new Error((await res.json()).message);
    poll();
  } catch (e) {
    show({ state: "error", message: e.message });
  }
};
 
$("search").oninput = render;
document.querySelectorAll("th").forEach(th => th.onclick = () => {
  asc = sortKey === th.dataset.key ? !asc : true;
  sortKey = th.dataset.key;
  render();
});
poll();