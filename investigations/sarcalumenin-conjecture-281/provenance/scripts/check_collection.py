#!/usr/bin/env python3
"""Check the collection against the checkable parts of SAL-0.1 that this test exercises.
Claude (Fable 5.2), 2026-12-18.   python3 scripts/check_collection.py
Not a conformance checker: it covers names, addresses, Ground targets, Claim bases, digests and cycles."""
import csv, glob, hashlib, io, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sha = lambda p: 'sha256:' + hashlib.sha256(open(p, 'rb').read()).hexdigest()
man = json.load(open('collection/manifest.json'))
mem = {o['name']: o for o in man['objects'] if o['type'] == 'Member'}
pubs = {o['name'] for o in man['objects'] if o['type'] == 'Publisher'}
arts = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob('collection/*_v1.json')}
err, n = [], dict(addr=0, ground=0, quote=0, cell=0, argcite=0, digest=0)
E = lambda *a: err.append(' '.join(str(x) for x in a))

for m, o in mem.items():
    if m not in arts: E('MAN-8 member without file', m); continue
    if sha(f'collection/{m}.json') != o['digest']: E('MAN-11 digest mismatch', m)
    if arts[m]['artifact']['name'] != o['target_name']: E('MAN-11 target_name', m)
    n['digest'] += 1
for m in arts:
    if m not in mem: E('file not in Manifest', m)
if man['artifact']['published_by'][1:] not in pubs: E('MAN-10')

def resolve(citing, addr):
    """Return (artifact dict, rest, schema) or None."""
    n['addr'] += 1
    body, _, schema = addr[1:].partition('#')
    segs = body.split('.')
    a = arts[citing]
    refs = {o['name']: o for o in a['objects'] if o['type'] == 'Reference'}
    first = segs[0]
    if first in refs:
        r = refs[first]; t = r.get('target_name', first)
        if t not in arts: E('REF unresolved', citing, addr); return None
        if r.get('digest') and r['digest'] != sha(f'collection/{t}.json'): E('RES-4 digest mismatch', citing, addr); return None
        n['digest'] += 1
        return arts[t], segs[1:], schema
    if first in pubs:
        if len(segs) > 1 or schema: E('ADDR-3', citing, addr)
        return 'publisher', [], ''
    if first in mem and first in arts: return arts[first], segs[1:], schema
    E('ADDR-8 unresolved', citing, addr); return None

def check_ground(citing, addr):
    n['ground'] += 1
    r = resolve(citing, addr)
    if not r: return
    if r[0] == 'publisher': E('GRD-3 cites publisher', citing, addr); return
    t, segs, schema = r; ta = t['artifact']
    if ta.get('groundable') is False: E('CONT-4', citing, addr); return
    if ta['type'] == 'Argument':
        n['argcite'] += 1
        if schema: E('GRD-3 schema ref on Argument', citing, addr)
        if not segs or segs == ['verdict']: return
        if len(segs) == 1 and any(o['name'] == segs[0] and o['type'] == 'Claim' for o in t['objects']): return
        E('GRD-3 not a Claim/verdict', citing, addr); return
    if not schema: E('GRD-3 no schema reference', citing, addr); return
    oname, _, refstr = schema.partition('.')
    co = next((o for o in t['objects'] if o['name'] == oname and o['type'] == 'Content'), None)
    if not co or not co['groundable']: E('GRD-3 not groundable content', citing, addr); return
    prop = segs[0] if segs else None
    if refstr.startswith('quote="'):
        n['quote'] += 1
        mm = re.fullmatch(r'quote="(.*)"(?:&nth=(\d+))?', refstr, re.S)
        if not mm or ta[prop].count(mm.group(1)) < int(mm.group(2) or 1): E('quote not found', citing, addr[:120])
        elif not mm.group(2) and ta[prop].count(mm.group(1)) != 1: E('quote ambiguous', citing, addr[:120])
    elif refstr.startswith(('row=','col=')):
        n['cell'] += 1
        kv = dict(x.split('=', 1) for x in refstr.split('&'))
        rows = list(csv.DictReader(io.StringIO(ta[prop])))
        key = list(rows[0].keys())[0]
        if 'row' not in kv: hit = rows[:1]
        else: hit = [x for x in rows if x[key] == kv['row']]
        if len(hit) != 1 or ('col' in kv and kv['col'] not in hit[0]): E('cell not found', citing, addr)
    elif refstr.startswith('edge='):
        cx = json.loads(ta[prop]); ids = [e['id'] for asp in cx if 'edges' in asp for e in asp['edges']]
        if int(refstr[5:]) not in ids: E('edge not found', citing, addr)
    else: E('unknown reference string', citing, addr)

LINK = re.compile(r'\]\(<?(@[^)>\s]+)>?\)')
deps = {}
for name, d in arts.items():
    a = d['artifact']
    for k in ('name', 'type', 'published_by', 'specification_version'):
        if not a.get(k): E('ART missing', k, name)
    if a['created'] is None: n.setdefault('created_null', 0); n['created_null'] += 1
    names = [o['name'] for o in d['objects']]
    if len(names) != len(set(names)): E('NAME duplicate object', name)
    addrs = [a['published_by']] + [a[k] for k in ('extracted_from', 'produced_by') if a.get(k)]
    for k in ('inputs', 'verification_inputs', 'justifying_arguments', 'supersedes'): addrs += a.get(k, [])
    for v in list(a.values()) + [x for o in d['objects'] for x in o.values()]:
        if isinstance(v, str): addrs += LINK.findall(v)
    out = set()
    for ad in addrs:
        r = resolve(name, ad)
        if r and r[0] != 'publisher': out.add(r[0]['artifact']['name'])
    if a['type'] == 'Model':
        cx = json.loads(a['network'])
        emb = {e['v']['justified_by'] for asp in cx if 'edges' in asp for e in asp['edges'] if e['v']['justified_by']}
        if emb != set(a['justifying_arguments']): E('MOD-7 embedded references not all listed', name)
    if a['type'] == 'Analysis' and 'inputs' not in a: E('ANA-4', name)
    for c in d['objects']:
        if c['type'] == 'Content' and c.get('content_digest'):
            if c['location'].startswith('http'): n.setdefault('remote_digest_not_rechecked', 0); n['remote_digest_not_rechecked'] += 1; continue
            n['digest'] += 1
            if sha(c['location']) != c['content_digest']: E('ATTR-10 content digest mismatch', name, c['name'])
    if a['type'] == 'Argument':
        typ = {o['name']: o['type'] for o in d['objects']}
        R = d['relationships']
        if typ.get(a['primary_claim']) != 'Claim': E('ARG primary_claim', name)
        for r in R:
            want = {'depends_on': 'Claim', 'grounded_by': 'Ground', 'assumes': 'Assumption'}[r['rel']]
            if typ.get(r['source']) != 'Claim' or typ.get(r['target']) != want: E('ARG-12', name, r)
            if r['rel'] == 'depends_on' and r['target'] == a['primary_claim']: E('ARG-4', name)
        for o in d['objects']:
            if o['type'] == 'Claim':
                if not any(r['source'] == o['name'] for r in R): E('CLM-2 no basis', name, o['name'])
                if not o.get('scope'): E('CLM-3 no scope', name, o['name'])
            if o['type'] in ('Ground', 'Assumption'):
                if sum(r['target'] == o['name'] for r in R) != 1: E('GRD-2/ASM-2', name, o['name'])
            if o['type'] == 'Ground':
                check_ground(name, o['citation'])
                r = resolve(name, o['citation']); n['addr'] -= 1
                if r and r[0] != 'publisher':
                    out.add(r[0]['artifact']['name'])
                    if r[0]['artifact']['name'] == name: E('GRD-4', name, o['name'])
            if o['type'] == 'Assumption' and 'citation' in o: E('ASM-5', name)
        if a.get('extracted_from') and not a.get('extraction_method'): E('ARG-15', name)
    deps[name] = out - {name}

# ARG-27 and build order: no cycle among Artifacts
state = {}
def visit(x, path):
    if state.get(x) == 1: E('ARG-27 cycle', ' -> '.join(path + [x])); return
    if state.get(x) == 2: return
    state[x] = 1
    for y in deps[x]: visit(y, path + [x])
    state[x] = 2
for x in deps: visit(x, [])

print('artifacts', len(arts), {t: sum(d['artifact']['type'] == t for d in arts.values()) for t in sorted({d['artifact']['type'] for d in arts.values()})})
print('checked', n)
print('\n'.join(err) if err else 'PASS: no errors')
sys.exit(1 if err else 0)
