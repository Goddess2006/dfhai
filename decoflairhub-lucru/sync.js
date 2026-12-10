window.syncListare = function (zone, update, status) {
  const localKey = "dfh-hub-state-" + zone;
  const queueKey = localKey + "-queue";
  function read(key) {
    try { return JSON.parse((key === queueKey ? sessionStorage : localStorage).getItem(key)) || []; } catch { return []; }
  }
  function save(key, rows) {
    try { (key === queueKey ? sessionStorage : localStorage).setItem(key, JSON.stringify(rows)); return true; } catch { return false; }
  }
  const id = row => JSON.stringify(row.slice(0, 2));
  const map = rows => new Map(rows.map(row => [id(row), row]));
  let remote = map(read(localKey));
  const pending = map(read(queueKey));
  let running = false;
  let timer;
  let online = false;
  const local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
  const endpoint = "/api/alegeri/" + zone;
  function show() {
    const merged = new Map([...remote, ...pending]);
    const state = { prefix: "DF", it: Object.create(null) };
    for (const [code, field, value] of merged.values()) {
      if (code === "__setari") state.prefix = value;
      else if (value !== null) (state.it[code] ||= {})[field] = value;
    }
    update(state);
  }
  async function exchange() {
    if (running || local) return;
    running = true;
    try {
      while (pending.size) {
        const batch = [...pending.entries()].slice(0, 40);
        const response = await fetch(endpoint, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(batch.map(([, row]) => row))
        });
        if (!response.ok) throw new Error(response.status);
        for (const [key, row] of batch) {
          remote.set(key, row);
          if (pending.get(key) === row) pending.delete(key);
        }
        save(localKey, [...remote.values()]);
        save(queueKey, [...pending.values()]);
      }
      const response = await fetch(endpoint, { cache: "no-store" });
      if (!response.ok) throw new Error(response.status);
      remote = map(await response.json());
      save(localKey, [...remote.values()]);
      online = true;
      status(pending.size ? "Se sincronizează…" : "Sincronizat");
      show();
    } catch {
      online = false;
      status(pending.size ? "În așteptare. Se va reîncerca." : "Sincronizare indisponibilă");
    } finally {
      running = false;
      clearTimeout(timer);
      timer = setTimeout(exchange, online && pending.size ? 150 : 4000);
    }
  }
  window.addEventListener("storage", event => {
    if (event.key === localKey) {
      remote = map(read(localKey));
      show();
    }
  });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) exchange(); });
  window.addEventListener("online", exchange);
  show();
  if (local) status("Salvare în acest browser");
  else exchange();
  return rows => {
    if (local) {
      remote = new Map([...remote, ...map(read(localKey)), ...map(rows)]);
      status(save(localKey, [...remote.values()]) ? "Salvat în acest browser" : "Browserul nu a putut salva");
      return;
    }
    for (const row of rows) pending.set(id(row), row);
    status(save(queueKey, [...pending.values()]) ? "Se sincronizează…" : "Modificare în așteptare pe această pagină");
    clearTimeout(timer);
    timer = setTimeout(exchange, 150);
  };
};
