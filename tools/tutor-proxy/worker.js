// Minimaler Proxy für den KI-Tutor (Cloudflare Worker). Der API-Schlüssel liegt als Secret ANTHROPIC_API_KEY im Worker,
// nicht im Browser. Eingestellt wird die Adresse des Workers in assets/tutor/config.json ("proxyUrl").
// Bereitstellung: npx wrangler deploy; npx wrangler secret put ANTHROPIC_API_KEY
const ERLAUBTE_HERKUNFT = ["https://htapken.github.io"];      // anpassen
const ERLAUBTE_MODELLE = ["claude-sonnet-5-5", "claude-haiku-5-5"];
const MAX_TOKENS = 1500, MAX_ZEICHEN = 200000;                // Kostenbremse je Anfrage

export default {
  async fetch(req, env) {
    const origin = req.headers.get("Origin") || "";
    const cors = { "Access-Control-Allow-Origin": ERLAUBTE_HERKUNFT.includes(origin) ? origin : ERLAUBTE_HERKUNFT[0],
                   "Access-Control-Allow-Headers": "content-type", "Access-Control-Allow-Methods": "POST, OPTIONS", "Vary": "Origin" };
    if (req.method === "OPTIONS") return new Response(null, { headers: cors });
    if (req.method !== "POST" || !ERLAUBTE_HERKUNFT.includes(origin)) return new Response("forbidden", { status: 403, headers: cors });
    const text = await req.text();
    if (text.length > MAX_ZEICHEN) return new Response("too large", { status: 413, headers: cors });
    let body; try { body = JSON.parse(text); } catch { return new Response("bad json", { status: 400, headers: cors }); }
    if (!ERLAUBTE_MODELLE.includes(body.model)) return new Response("model not allowed", { status: 400, headers: cors });
    body.max_tokens = Math.min(body.max_tokens || MAX_TOKENS, MAX_TOKENS);
    const r = await fetch("https://api.anthropic.com/v1/messages", { method: "POST",
      headers: { "content-type": "application/json", "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01" }, body: JSON.stringify(body) });
    return new Response(r.body, { status: r.status, headers: { ...cors, "content-type": r.headers.get("content-type") || "application/json" } });
  },
};
// Hinweis: Für den Einsatz mit Studierenden zusätzlich Rate-Limit (Cloudflare Rules) und ein Ausgabenlimit im Anthropic-Konto setzen.
