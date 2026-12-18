#!/usr/bin/env python3
"""Run each query in queries.json against Europe PMC and save the exact response bytes.
Claude (Fable 5.2), 2026-12-18.   python3 pulls/survey/epmc.py"""
import json, os, urllib.parse, urllib.request
d = os.path.dirname(os.path.abspath(__file__)); q = json.load(open(f'{d}/queries.json'))
for k, v in q['queries'].items():
    u = q['endpoint'] + '?' + urllib.parse.urlencode({'query': v, 'format': 'json', 'resultType': 'lite', 'pageSize': 200})
    b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script'}), timeout=60).read()
    open(f'{d}/epmc_{k}.json', 'wb').write(b)
    j = json.loads(b); print(k, j['hitCount'], len(j['resultList']['result']))
