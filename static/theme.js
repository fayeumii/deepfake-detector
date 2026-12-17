/* Light/dark theme: follows the system until the person picks one; the choice is remembered. */
(() => {
  const KEY = "veriface.theme", root = document.documentElement;
  let stored = null;
  try { const v = localStorage.getItem(KEY); if (v === "light" || v === "dark") stored = v; } catch {}
  const mq = window.matchMedia("(prefers-color-scheme: dark)");
  const current = () => root.getAttribute("data-theme");
  const apply = (t) => {
    root.setAttribute("data-theme", t);
    const b = document.getElementById("theme-toggle");
    if (b) { b.setAttribute("aria-label", t === "dark" ? "Switch to light mode" : "Switch to dark mode"); b.setAttribute("title", b.getAttribute("aria-label")); }
  };
  apply(stored || (mq.matches ? "dark" : "light"));
  (mq.addEventListener ? mq.addEventListener.bind(mq, "change") : mq.addListener.bind(mq))((e) => { if (!stored) apply(e.matches ? "dark" : "light"); });
  document.addEventListener("DOMContentLoaded", () => {
    apply(current());
    const b = document.getElementById("theme-toggle");
    if (b) b.addEventListener("click", () => {
      stored = current() === "dark" ? "light" : "dark"; apply(stored);
      try { localStorage.setItem(KEY, stored); } catch {}
    });
  });
})();
