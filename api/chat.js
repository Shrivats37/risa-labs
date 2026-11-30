// Vercel serverless function — keeps the Gemini API key off the client.
//
// Deploy:  put GEMINI_API_KEY in the project's Environment Variables.
// The browser posts {model, payload} where payload is a full Gemini
// generateContent body; this forwards it and returns the response as-is,
// so the whole tool-calling loop stays in the page.

const ALLOWED = new Set([
  'gemini-2.5-flash',
  'gemini-2.5-pro',
  'gemini-2.0-flash',
]);

export default async function handler(req, res) {
  const key = process.env.GEMINI_API_KEY;

  // The page probes with GET to find out whether a proxy is configured.
  if (req.method === 'GET') {
    return res.status(200).json({ ready: Boolean(key) });
  }
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }
  if (!key) {
    return res.status(500).json({ error: 'GEMINI_API_KEY is not set on the server' });
  }

  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
    const model = ALLOWED.has(body.model) ? body.model : 'gemini-2.5-flash';
    const payload = body.payload;
    if (!payload || !Array.isArray(payload.contents)) {
      return res.status(400).json({ error: 'Missing payload.contents' });
    }

    const upstream = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'x-goog-api-key': key },
        body: JSON.stringify(payload),
      }
    );

    const text = await upstream.text();
    res.status(upstream.status);
    res.setHeader('Content-Type', 'application/json');
    return res.send(text);
  } catch (err) {
    return res.status(500).json({ error: String((err && err.message) || err) });
  }
}
