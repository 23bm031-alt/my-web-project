// Simple Vercel serverless proxy for /api/predict
// Forwards requests to the Python backend defined by PY_API_URL or VITE_PY_API_URL.

const BACKEND = process.env.PY_API_URL || process.env.VITE_PY_API_URL || 'https://python-predict-api-juiw.onrender.com';

export default async function handler(req, res) {
  // Allow preflight
  if (req.method === 'OPTIONS') {
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET,POST,OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
    res.status(200).send('');
    return;
  }

  const target = new URL('/api/predict', BACKEND).toString();

  try {
    const forwarded = await fetch(target, {
      method: req.method,
      headers: {
        // Forward content-type if present
        'Content-Type': req.headers['content-type'] || 'application/json',
      },
      body: ['GET', 'HEAD'].includes(req.method) ? undefined : JSON.stringify(req.body),
    });

    const text = await forwarded.text();

    // Relay status and body
    res.status(forwarded.status);
    // Copy some headers
    const ct = forwarded.headers.get('content-type');
    if (ct) res.setHeader('Content-Type', ct);
    res.send(text);
  } catch (err) {
    console.error('[api/predict] proxy error', err);
    res.status(502).json({ error: 'Proxy error', detail: String(err) });
  }
}
