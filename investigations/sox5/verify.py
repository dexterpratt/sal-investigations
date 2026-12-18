"""Offline release checks for the SOX5 trial, not a general SAL validator."""
import json, hashlib, uuid, re
from pathlib import Path
if not __debug__: raise RuntimeError('Assertions required')
root=Path(__file__).resolve().parents[3]
def read(p):
    assert root in p.resolve().parents
    return json.loads(p.read_text())
def target(base,o):
    loc=o['locations'][0]
    p=(base/loc.replace('https://raw.githubusercontent.com/dexterpratt/sax-library/6573b19b51c7821779b907b731d497fa513d1897/', '../../../sax-library/')).resolve()
    d=read(p)
    assert d['artifact']['name']==o['target_name']
    assert 'sha256:'+hashlib.sha256(p.read_bytes()).hexdigest()==o['digest']
    return p
seen=set()
def trace(p):
    if p in seen:return
    seen.add(p)
    d=read(p)
    a=d['artifact']
    m=read(p.parent/a['manifest_uri'])
    assert uuid.UUID(a['collection_id']).urn==a['collection_id']==m['artifact']['collection_id']
    assert a['created'] and m['artifact']['created']
    assert next(target(p.parent,x) for x in m['objects'] if x['name']==a['name'])==p
    refs={x['name']:target(p.parent,x) for x in d['objects'] if x['type']=='Reference'}
    for x in d['objects']:
        if x['type']!='Ground':continue
        assert any(r==dict(rel='grounded_by',source=a['primary_claim'],target=x['name']) for r in d['relationships'])
        name,key=re.fullmatch(r'@(\w+)[.#](\w+)',x['citation']).groups()
        q=refs.get(name) or next(target(p.parent,o) for o in m['objects'] if o['name']==name)
        obj=read(q)
        if key=='verdict':assert obj['artifact']['verdict']
        else:assert any(y['name']==key and y['groundable'] and y['excerpt'] for y in obj['objects'])
        print(a['name'],x['citation'])
        trace(q)
trace(root/'sal-investigations/investigations/sox5/assessment.json')
assert len(seen)==3 and len({read(p)['artifact']['collection_id'] for p in seen})==2
print('Offline trace passed. External figure and publication URLs untested.')
