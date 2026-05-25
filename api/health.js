// Simple Vercel serverless proxy for /api/health
const BACKEND = process.env.PY_API_URL || process.env.VITE_PY_API_URL || 'https://python-predict-api-juiw.onrender.com';

export default async function handler(req, res) {
  if (req.method === 'OPTIONS') {
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET,POST,OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
    res.status(200).send('');
    return;
  }

  const target = new URL('/api/health', BACKEND).toString();
  try {
    const forwarded = await fetch(target, { method: 'GET' });
    const text = await forwarded.text();
    res.status(forwarded.status);
    const ct = forwarded.headers.get('content-type');
    if (ct) res.setHeader('Content-Type', ct);
    res.send(text);
  } catch (err) {
    console.error('[api/health] proxy error', err);
    res.status(502).json({ error: 'Proxy error', detail: String(err) });
  }
}
