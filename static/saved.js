(() => {
  const $ = (id) => document.getElementById(id);
  const arrow = '<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="M13 6l6 6-6 6"/></svg>';

  function draw() {
    const list = Store.list(), grid = $("grid"), empty = $("empty");
    grid.innerHTML = ""; empty.hidden = list.length > 0; grid.hidden = list.length === 0; $("clear").hidden = list.length === 0;
    list.forEach((r) => {
      const fake = r.label === "Fake", n = Math.round(r.p_fake * 100), pct = n === 0 ? "<1%" : n === 100 ? ">99%" : n + "%";
      const el = document.createElement("article"); el.className = "saved-item";
      el.innerHTML = `<img alt=""><div class="saved-body">
        <div class="saved-top"><span class="pill ${fake ? "" : "real"}"></span><div class="pct"><b></b><small>Fake probability</small></div></div>
        <div class="saved-meta name"></div><div class="saved-meta when"></div>
        <button class="btn btn-outline" type="button">Remove</button></div>`;
      el.querySelector("img").src = r.thumb; el.querySelector("img").alt = "Face crop from " + r.name;
      el.querySelector(".pill").textContent = fake ? "Likely manipulated" : "Likely authentic";
      el.querySelector(".pct b").textContent = pct;
      el.querySelector(".name").textContent = r.name + (r.source ? " · " + r.source : "");
      el.querySelector(".when").textContent = new Date(r.at).toLocaleString();
      el.querySelector("button").addEventListener("click", () => { Store.remove(r.id); draw(); });
      grid.appendChild(el);
    });
  }
  $("clear").addEventListener("click", () => { Store.clear(); draw(); });
  draw();
})();
