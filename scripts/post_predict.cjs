const https = require('https');
const fs = require('fs');
const data = fs.readFileSync('body.json');
const options = {
  method: 'POST',
  hostname: 'python-predict-api-juiw.onrender.com',
  path: '/api/predict',
  headers: {
    'Content-Type': 'application/json',
    'Content-Length': Buffer.byteLength(data)
  },
  agent: new https.Agent({ rejectUnauthorized: false })
};

const req = https.request(options, (res) => {
  let out = '';
  res.on('data', (d) => out += d);
  res.on('end', () => {
    try { console.log(out); } catch (e) { console.error(e); }
  });
});
req.on('error', (e) => { console.error('request error', e); });
req.write(data);
req.end();
