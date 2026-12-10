const json = (body, status = 200) => Response.json(body, {
  status,
  headers: { "Cache-Control": "no-store" }
});

const fields = {
  l: value => typeof value === "boolean",
  c: value => ["A", "B", "C", "X"].includes(value),
  p: value => typeof value === "number" && Number.isFinite(value) && value > 0 && value <= 1e9,
  n: value => typeof value === "string" && value.length <= 120,
  o: value => typeof value === "string" && value.length <= 4000
};

function valid(row) {
  if (!Array.isArray(row) || row.length !== 3) return false;
  const [code, field, value] = row;
  if (code === "__setari") return field === "prefix" && typeof value === "string" && /^[A-Z0-9]{1,4}$/.test(value);
  return typeof code === "string" && code.length > 0 && code.length <= 120 &&
    Object.hasOwn(fields, field) && (value === null || fields[field](value));
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith("/api/")) return env.ASSETS.fetch(request);
    const email = request.headers.get("oai-authenticated-user-email")?.trim().toLowerCase();
    const editor = env.LISTARE_EDITOR_EMAIL?.trim().toLowerCase();
    const editable = Boolean(request.headers.get("oai-authenticated-user-id") && editor && email === editor);
    const zone = /^\/api\/alegeri\/(exterior|interior)$/.exec(url.pathname)?.[1];
    if (!zone) return json({ error: "Pagină inexistentă" }, 404);

    if (request.method === "GET") {
      const { results } = await env.DB.prepare(
        "SELECT cod, camp, valoare FROM alegeri WHERE zona = ? AND (? = 1 OR camp <> 'o')"
      ).bind(zone, Number(editable)).all();
      return json({ editable, rows: results.map(row => [row.cod, row.camp, JSON.parse(row.valoare)]) });
    }

    if (request.method !== "PATCH") return json({ error: "Metodă neacceptată" }, 405);
    if (!editable) return json({ error: "Editează doar proprietarul" }, 403);
    if (request.headers.get("Origin") !== url.origin) return json({ error: "Origine neacceptată" }, 403);
    const body = await request.text();
    if (body.length > 250_000) return json({ error: "Cerere prea mare" }, 413);
    let rows;
    try { rows = JSON.parse(body); } catch { return json({ error: "JSON invalid" }, 400); }
    if (!Array.isArray(rows) || rows.length < 1 || rows.length > 500 || !rows.every(valid)) {
      return json({ error: "Valori invalide" }, 400);
    }
    await env.DB.prepare(`
      INSERT INTO alegeri (zona, cod, camp, valoare)
      SELECT ?, value ->> '$[0]', value ->> '$[1]', value -> '$[2]'
      FROM json_each(?) WHERE true
      ON CONFLICT (zona, cod, camp) DO UPDATE SET valoare = excluded.valoare
    `).bind(zone, JSON.stringify(rows)).run();
    return new Response(null, { status: 204 });
  }
};
