(() => {
  const $ = (id) => document.getElementById(id);
  const svg = (p) => `<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
  const ICON = {
    sparkles: svg('<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8L12 3z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8L19 15z"/>'),
    check: svg('<path d="M5 12l4.5 4.5L19 7"/>'),
    info: svg('<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 8h.01"/>'),
    alert: svg('<path d="M12 4l9 16H3L12 4z"/><path d="M12 10v4"/><path d="M12 17h.01"/>'),
    image: svg('<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M21 16l-5-5-9 9"/>'),
  };
  const TYPES = /^image\/(jpeg|png|webp)$/, MAX_BYTES = 10 * 1024 * 1024;

  const input = $("file"), drop = $("drop"), left = $("left"), stage = $("stage");
  const report = $("report"), runBtn = $("run"), runLabel = $("run-label");
  let current = null;     // { blob, name }
  let result = null;
  let objectUrl = null;

  /* ---------- choosing an image ---------- */
  input.addEventListener("change", () => { if (input.files[0]) pick(input.files[0], input.files[0].name); input.value = ""; });
  $("again").addEventListener("click", () => input.click());

  // Drag and drop anywhere on the left column; stop the browser from opening dropped files itself.
  ["dragenter", "dragover"].forEach((t) => left.addEventListener(t, (e) => { e.preventDefault(); drop.classList.add("over"); }));
  ["dragleave", "drop"].forEach((t) => left.addEventListener(t, (e) => { e.preventDefault(); drop.classList.remove("over"); }));
  left.addEventListener("drop", (e) => { const f = e.dataTransfer && e.dataTransfer.files[0]; if (f) pick(f, f.name); });
  ["dragover", "drop"].forEach((t) => window.addEventListener(t, (e) => e.preventDefault()));

  function pick(blob, name, sampleBtn) {
    document.querySelectorAll(".sample").forEach((b) => b.setAttribute("aria-pressed", String(b === sampleBtn)));
    if (!TYPES.test(blob.type)) return showError("That file type isn't supported. Use a JPG, PNG or WebP image.");
    if (blob.size > MAX_BYTES) return showError("That image is larger than 10 MB. Choose a smaller file.");
    current = { blob, name }; result = null;
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    objectUrl = URL.createObjectURL(blob);
    $("preview").src = objectUrl; $("preview").alt = "Selected image: " + name;
    $("filename").textContent = name;
    $("facebox").hidden = true; $("face-tag").hidden = true; $("crop-tag").textContent = "";
    drop.hidden = true; stage.hidden = false; $("actions").hidden = false;
    runBtn.disabled = false;
    showEmpty("Ready to check", "Choose Run detection to analyze this image.");
    setSpeed(null);
  }

  /* ---------- report states ---------- */
  function showEmpty(title = "Your report will appear here", text = "Upload an image or choose a sample to begin.") {
    report.innerHTML = `<div class="empty"><div class="ic">${ICON.sparkles}</div><strong></strong><span></span></div>`;
    report.querySelector("strong").textContent = title; report.querySelector("span").textContent = text;
  }
  function showError(msg) {
    stage.classList.remove("busy"); runBtn.disabled = !current; runLabel.textContent = "Run detection";
    report.innerHTML = `<div class="note err" role="alert">${ICON.alert}<div><strong>Couldn't analyze this image.</strong> <span></span></div></div>`;
    report.querySelector("span").textContent = msg + " Choose another image to try again.";
  }
  function setSpeed(ms) { $("speed").textContent = ms == null ? "~43 ms" : Math.round(ms) + " ms"; }

  /* ---------- detection ---------- */
  runBtn.addEventListener("click", async () => {
    if (!current) return;
    runBtn.disabled = true; runBtn.querySelector(".ico").innerHTML = '<span class="spin"></span>'; runLabel.textContent = "Analyzing…";
    stage.classList.add("busy");
    const body = new FormData(); body.append("file", current.blob, current.name);
    try {
      const r = await fetch("/predict", { method: "POST", body });
      const j = await r.json().catch(() => ({}));
      if (!r.ok) return showError(j.detail || "The server couldn't analyze this image.");
      render(j);
    } catch {
      showError("Couldn't reach the server. Check that the app is still running.");
    } finally {
      stage.classList.remove("busy"); runBtn.disabled = false;
      runBtn.querySelector(".ico").innerHTML = $("scan-icon").innerHTML; runLabel.textContent = "Run detection";
    }
  });

  function render(j) {
    result = j;
    const fake = j.label === "Fake", p = j.p_fake, pctN = Math.round(p * 100);
    const pctText = pctN === 0 ? "<1%" : pctN === 100 ? ">99%" : pctN + "%";
    const near = Math.abs(p - j.threshold) < 0.15;
    let sentence = fake
      ? (p >= 0.8 ? "Strong signs of AI generation or manipulation were found." : "Some signs of AI generation or manipulation were found.")
      : (p <= 0.2 ? "No strong signs of AI generation or manipulation were found." : "Few signs of manipulation were found.");
    if (near) sentence += " The score is close to the 50% threshold, so treat it as inconclusive.";

    const src = j.similar_source;
    const srcCard = src ? `
      <div class="card">
        <div class="cap">Most similar source</div>
        <div class="src"><div class="ic">${ICON.sparkles}</div><div><strong id="src-name"></strong><small>k-NN feature similarity</small></div><span class="chip">${Math.round(src.match * 100)}% match</span></div>
        <hr><p>This image's learned features are closest to known images from this source. It suggests a likely origin but does not identify the exact tool used.</p>
      </div>` : "";
    const noFace = j.face_found ? "" : `<div class="note warn">${ICON.alert}<div>No face was detected, so the whole image was analyzed. The model was trained on face crops, so this result is less reliable.</div></div>`;

    report.innerHTML = `
      <div class="stack">
        <div class="tone ${fake ? "fake" : "real"}">
          <div class="tone-head">
            <div><span class="pill">${fake ? ICON.sparkles : ICON.check}${fake ? "Likely manipulated" : "Likely authentic"}</span><p></p></div>
            <div class="pct"><b>${pctText}</b><small>Fake probability</small></div>
          </div>
          <div class="meter" id="meter" role="img" aria-label="Fake probability ${pctText}, threshold 50 percent"><div class="fill" id="fill"></div><div class="tick"></div></div>
          <div class="scale"><span>Likely real</span><span>50% threshold</span><span>Likely fake</span></div>
        </div>
        ${noFace}${srcCard}
        <div class="note info">${ICON.info}<div><strong>Keep in mind:</strong> Compression, beauty filters, and re-shared images can produce similar signals. Treat this as evidence, not a final verdict.</div></div>
        <div class="save-row" id="save-row"><button class="btn btn-outline" id="save" type="button">${ICON.image}<span>Save this result</span></button></div>
      </div>`;
    report.querySelector(".tone p").textContent = sentence;
    if (src) $("src-name").textContent = src.name;
    requestAnimationFrame(() => requestAnimationFrame(() => { $("meter").classList.add("go"); $("fill").style.width = Math.max(p * 100, 1.5) + "%"; }));
    $("save").addEventListener("click", save);
    setSpeed(j.inference_ms);

    // face overlay on the photo
    const [W, H] = j.image_size;
    $("face-tag").hidden = false;
    $("face-text").textContent = j.face_found ? "1 face detected" : "No face detected";
    $("face-dot").className = "dot" + (j.face_found ? "" : " warn");
    $("crop-tag").textContent = j.face_found ? "Face crop" : "Full image";
    const b = $("facebox");
    if (j.face_found) {
      const [x, y, w, h] = j.crop_box;
      Object.assign(b.style, { left: (x / W) * 100 + "%", top: (y / H) * 100 + "%", width: (w / W) * 100 + "%", height: (h / H) * 100 + "%" });
      b.hidden = false;
    } else b.hidden = true;
  }

  /* ---------- save result (this browser tab only) ---------- */
  function save() {
    if (!result) return;
    const img = new Image();
    img.onload = () => {
      const c = document.createElement("canvas"); c.width = 320; c.height = 200;
      const g = c.getContext("2d"), s = Math.max(c.width / img.width, c.height / img.height);
      g.drawImage(img, (c.width - img.width * s) / 2, (c.height - img.height * s) / 2, img.width * s, img.height * s);
      const ok = Store.add({
        id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6),
        name: current.name, label: result.label, p_fake: result.p_fake,
        source: result.similar_source ? result.similar_source.name : null,
        thumb: c.toDataURL("image/jpeg", 0.7), at: new Date().toISOString(),
      });
      const row = $("save-row");
      row.innerHTML = ok
        ? `<button class="btn btn-outline" type="button" disabled>${ICON.check}<span>Saved</span></button><a href="/saved">View saved results</a>`
        : `<div class="note err">${ICON.alert}<div>Couldn't save in this browser. Your browser may block session storage.</div></div>`;
    };
    img.src = result.crop_png;
  }

  /* ---------- optional sample images (static/samples/samples.json) ---------- */
  fetch("/samples").then((r) => (r.ok ? r.json() : [])).then((items) => {
    if (!items.length) return;
    const wrap = $("samples");
    items.forEach((it) => {
      const b = document.createElement("button");
      b.type = "button"; b.className = "sample"; b.setAttribute("aria-pressed", "false");
      b.innerHTML = '<img alt=""><div class="m"><strong></strong><span></span></div>';
      b.querySelector("img").src = it.url;
      b.querySelector("strong").textContent = it.title; b.querySelector("span").textContent = it.subtitle;
      b.addEventListener("click", async () => {
        try { const blob = await (await fetch(it.url)).blob(); pick(blob, it.url.split("/").pop(), b); }
        catch { showError("Couldn't load the sample image."); }
      });
      wrap.appendChild(b);
    });
    $("samples-block").hidden = false;
  }).catch(() => {});
})();
