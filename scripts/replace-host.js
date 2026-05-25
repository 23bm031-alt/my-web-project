const fs = require('fs');
const path = 'dist/assets/index-DFRiK3dB.js';
if (!fs.existsSync(path)) { console.error('file not found:', path); process.exit(2); }
let s = fs.readFileSync(path, 'utf8');
const oldHost = 'https://spectral-api-jji3.onrender.com';
const newHost = 'https://python-predict-api-juiw.onrender.com';
const count = (s.split(oldHost).length - 1);
if (count === 0) { console.log('no occurrences found'); process.exit(0); }
s = s.split(oldHost).join(newHost);
fs.writeFileSync(path, s, 'utf8');
console.log('replaced', count, 'occurrence(s) in', path);
