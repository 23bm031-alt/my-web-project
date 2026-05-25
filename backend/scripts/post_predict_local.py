import json
import urllib.request as ur
p='backend/uploads/local-1778681372995.json'
with open(p) as f:
    j=json.load(f)

s=[]
for x in j.get('parsedData',[]):
    v = x.get('value') if x.get('value') is not None else x.get('intensity')
    try:
        s.append(float(v))
    except:
        pass

req=ur.Request('http://127.0.0.1:5003/api/predict',data=json.dumps({'signal':s}).encode('utf8'),headers={'Content-Type':'application/json'})
try:
    resp=ur.urlopen(req,timeout=30)
    print(resp.read().decode())
except Exception as e:
    print('ERROR',e)
