// The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
// What's new popup: after an update, the page shows what changed once, then remembers it was seen.
(async function () {
  let rows = [];
  try { rows = await (await fetch("/api/whatsnew")).json(); } catch (e) { return; }
  if (!rows || !rows.length) return;
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));   // (security report 1, H-04: ' too)
  const css = `#wnBg{position:fixed;inset:0;background:rgba(0,0,0,.72);z-index:999;display:flex;align-items:center;justify-content:center;padding:20px}
  #wnBox{width:min(760px,100%);max-height:88vh;overflow:auto;background:var(--panel,#10131b);border:1px solid var(--nd4,#2b3245);border-radius:20px;padding:26px;color:var(--tx,#f2f4f9);
    font:15px/1.55 "Segoe UI",system-ui,sans-serif;box-shadow:0 30px 90px rgba(0,0,0,.6)}
  #wnBox h2{margin:0 0 4px;font-size:26px} #wnBox h2 span{color:var(--acc,#ffd23f)} #wnBox .s{color:var(--mut,#8f99ad);margin-bottom:14px}
  #wnBox h3{margin:18px 0 6px;font-size:17px} #wnBox li{margin:4px 0} #wnBox .t{color:var(--acc,#ffd23f);font-size:13px;margin-top:4px}
  #wnBox button{margin-top:18px;font:inherit;font-weight:700;border:0;border-radius:12px;padding:11px 20px;cursor:pointer;background:var(--acc,#ffd23f);color:#1b1400}`;
  const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
  const bg = document.createElement("div"); bg.id = "wnBg";
  bg.innerHTML = `<div id="wnBox"><h2>${th("whatsnew.title_html")}</h2><div class="s">${th("whatsnew.sub")}</div>
    ${rows.map(r => `<h3>${esc(r.title)}</h3><ul>${r.items.map(i => `<li>${esc(i)}</li>`).join("")}</ul>${r.try ? `<div class="t">${th("whatsnew.try", {text: r.try})}</div>` : ""}`).join("")}
    <button id="wnOk">${th("whatsnew.ok")}</button></div>`;
  document.body.appendChild(bg);
  const close = () => { bg.remove(); fetch("/api/whatsnew/seen", { method: "POST" }); };
  document.getElementById("wnOk").onclick = close;
  bg.onclick = e => { if (e.target === bg) close(); };
})();
