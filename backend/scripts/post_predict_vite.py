import csv, json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

path = r"c:\Users\lashm\Downloads\ethanol_test.csv"
vals = []
with open(path, 'r', newline='') as f:
    r = csv.reader(f)
    header = next(r, None)
    for row in r:
        if not row: continue
        try:
            intensity = float(row[1])
            vals.append(intensity)
        except Exception:
            pass

payload = {'signal': vals, 'max': max(vals) if vals else None, 'avg': sum(vals)/len(vals) if vals else None}
url = 'http://127.0.0.1:5178/api/predict'
req = Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type':'application/json'})
print('Posting to', url, 'payload length', len(vals))
try:
    resp = urlopen(req, timeout=30)
    data = resp.read().decode('utf-8')
    print('Status', resp.getcode())
    print(data)
except HTTPError as e:
    print('HTTPError', e.code, e.read().decode('utf-8'))
except URLError as e:
    print('URLError', e.reason)
except Exception as e:
    print('Error', e)
