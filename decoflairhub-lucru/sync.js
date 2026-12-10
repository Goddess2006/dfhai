window.syncListare = function (zone, update, status, access) {
  const local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
  const localKey = "dfh-hub-state-" + zone;
  const queueKey = localKey + "-queue";
  function read(storage, key) {
    try { return JSON.parse(window[storage].getItem(key)) || []; } catch { return []; }
  }
  function save(storage, key, rows) {
    try { window[storage].setItem(key, JSON.stringify(rows)); return true; } catch { return false; }
  }
  const id = row => JSON.stringify(row.slice(0, 2));
  const map = rows => new Map(rows.map(row => [id(row), row]));
  let remote = map(local ? read("localStorage", localKey) : []);
  const pending = map(local ? [] : read("sessionStorage", queueKey));
  let editable = local;
  let running = false;
  let timer;
  let online = false;
  const endpoint = "/api/alegeri/" + zone;

  function show() {
    const merged = editable ? new Map([...remote, ...pending]) : remote;
    const state = { prefix: "DF", it: Object.create(null) };
    for (const [code, field, value] of merged.values()) {
      if (code === "__setari") state.prefix = value;
      else if (value !== null) (state.it[code] ||= {})[field] = value;
    }
    update(state);
  }

  async function refresh() {
    const response = await fetch(endpoint, { cache: "no-store" });
    if (!response.ok) throw new Error(response.status);
    const result = await response.json();
    editable = result.editable === true;
    remote = map(result.rows);
    access(editable);
  }

  async function exchange() {
    if (running || local) return;
    running = true;
    try {
      await refresh();
      const scheduled = editable && pending.size > 0;
      while (editable && pending.size) {
        const batch = [...pending.entries()].slice(0, 40);
        const response = await fetch(endpoint, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(batch.map(([, row]) => row))
        });
        if (!response.ok) throw new Error(response.status);
        for (const [key, row] of batch) {
          if (pending.get(key) === row) pending.delete(key);
        }
        save("sessionStorage", queueKey, [...pending.values()]);
      }
      if (scheduled) await refresh();
      online = true;
      status(editable ? (pending.size ? "Se sincronizează…" : "Sincronizat") : "Actualizat · doar citire");
      show();
    } catch {
      online = false;
      status(editable && pending.size ? "În așteptare. Se va reîncerca." : "Sincronizare indisponibilă");
    } finally {
      running = false;
      clearTimeout(timer);
      timer = setTimeout(exchange, online && editable && pending.size ? 150 : 4000);
    }
  }

  if (local) {
    window.addEventListener("storage", event => {
      if (event.key === localKey) {
        remote = map(read("localStorage", localKey));
        show();
      }
    });
    access(true);
    status("Salvare în acest browser");
    show();
  } else {
    document.addEventListener("visibilitychange", () => { if (!document.hidden) exchange(); });
    window.addEventListener("online", exchange);
    exchange();
  }

  return rows => {
    if (!editable) return;
    if (local) {
      remote = new Map([...remote, ...map(read("localStorage", localKey)), ...map(rows)]);
      status(save("localStorage", localKey, [...remote.values()]) ? "Salvat în acest browser" : "Browserul nu a putut salva");
      return;
    }
    for (const row of rows) pending.set(id(row), row);
    status(save("sessionStorage", queueKey, [...pending.values()]) ? "Se sincronizează…" : "Modificare în așteptare pe această pagină");
    clearTimeout(timer);
    timer = setTimeout(exchange, 150);
  };
};
