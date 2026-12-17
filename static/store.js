/* Saved results live only in this browser tab (sessionStorage). The server never stores anything. */
const Store = (() => {
  const KEY = "veriface.saved";
  const read = () => { try { return JSON.parse(sessionStorage.getItem(KEY) || "[]"); } catch { return []; } };
  const write = (v) => { try { sessionStorage.setItem(KEY, JSON.stringify(v)); return true; } catch { return false; } };
  return {
    list: read,
    add(rec) { const l = read(); l.unshift(rec); return write(l); },
    remove(id) { write(read().filter((r) => r.id !== id)); },
    clear() { write([]); },
  };
})();
