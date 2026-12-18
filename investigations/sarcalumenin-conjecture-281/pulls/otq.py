"""Run one GraphQL query against the Open Targets Platform API and save the exact response bytes.
usage: python3 otq.py query.graphql '{"vars":...}' out.json     (Claude, Fable 5.2, 2026-12-18)"""
import json,sys,urllib.request,urllib.error
q=open(sys.argv[1]).read(); v=json.loads(sys.argv[2])
req=urllib.request.Request('https://api.platform.opentargets.org/api/v4/graphql',data=json.dumps({'query':q,'variables':v}).encode(),headers={'Content-Type':'application/json','User-Agent':'research-client'})
try: b=urllib.request.urlopen(req,timeout=120).read()
except urllib.error.HTTPError as e: print(e.read()[:1500].decode()); sys.exit(1)
open(sys.argv[3],'wb').write(b); d=json.loads(b); print(len(b),'bytes', str(d.get('errors'))[:600])
