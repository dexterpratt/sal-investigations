#!/usr/bin/env python3
"""Offline check of this investigation and of every library collection it cites.
Claude (Fable 5.2, thesis session), 2026-12-18.   python3 -I verify.py   (from anywhere; reads only)

Not a SAL conformance checker. For each collection it checks: every member's digest and name against
the Manifest; that each member's manifest_uri leads to a Manifest with the same collection_id; that
every address resolves (own name, pinned Reference with matching digest and target_name, or Manifest
member); that each Ground's target exists (a Claim or verdict of an Argument, a quoted passage, a table
cell, a Model edge); the basic shape of each Argument; and the digest of content held beside the files.
It does not check that a cited passage or cell says what the Ground's rationale says."""
import csv, hashlib, io, json, os, re, sys
sha = lambda p: 'sha256:' + hashlib.sha256(open(p, 'rb').read()).hexdigest()
err, n, done = [], dict(collections=0, artifacts=0, addresses=0, grounds=0, quotes=0, cells=0, cross_collection=0, digests=0, remote_not_rechecked=0, submissions=0), set()
E = lambda *a: err.append(' '.join(str(x) for x in a))
load = lambda p: json.load(open(p))

def collection(folder):
    folder = os.path.realpath(folder)
    if folder in done: return
    done.add(folder); n['collections'] += 1
    man = load(f'{folder}/manifest.json'); cid = man['artifact']['collection_id']
    mem = {o['name']: o for o in man['objects'] if o['type'] == 'Member'}
    pubs = {o['name'] for o in man['objects'] if o['type'] == 'Publisher'}
    if not re.fullmatch(r'urn:uuid:[0-9a-f-]{36}', cid): E('collection_id is not a urn:uuid', folder)
    if man['artifact']['published_by'][1:] not in pubs: E('MAN-10', folder)
    arts = {}
    for m, o in mem.items():
        p = os.path.join(folder, o['locations'][0])
        if not os.path.exists(p): E('MAN-8 member without file', m); continue
        if sha(p) != o['digest']: E('MAN-11 digest mismatch', m)
        d = load(p); a = d['artifact']; arts[m] = d; n['artifacts'] += 1; n['digests'] += 1
        if a['name'] != o['target_name']: E('MAN-11 target_name', m)
        if a.get('manifest_uri') != 'manifest.json' or a.get('collection_id') != cid: E('MAN-4 manifest_uri or collection_id', m)
        if a['published_by'][1:] not in pubs: E('publisher not in roster', m)
        if a['created'] is None: n['submissions'] += 1

    def resolve(citing, addr):
        n['addresses'] += 1
        body, _, schema = addr[1:].partition('#'); segs = body.split('.'); first = segs[0]
        refs = {o['name']: o for o in arts[citing]['objects'] if o['type'] == 'Reference'}
        if first in refs:
            r = refs[first]; p = os.path.join(folder, r['locations'][0].replace('https://raw.githubusercontent.com/dexterpratt/sax-library/6573b19b51c7821779b907b731d497fa513d1897/', '../../../sax-library/'))
            if not os.path.exists(p): E('REF location not found', citing, addr[:80]); return None
            if r.get('digest') and r['digest'] != sha(p): E('RES-4 digest mismatch', citing, first); return None
            t = load(p); n['digests'] += 1
            if r.get('target_name') and t['artifact']['name'] != r['target_name']: E('REF-5 target_name', citing, first); return None
            tf = os.path.dirname(os.path.realpath(p))
            if tf != folder:
                n['cross_collection'] += 1
                tm = load(os.path.join(tf, t['artifact']['manifest_uri']))
                if tm['artifact']['collection_id'] != t['artifact']['collection_id']: E('MAN-4 target Manifest', citing, first)
                collection(tf)
            return t, segs[1:], schema
        if first in pubs: return 'publisher', [], ''
        if first in arts: return arts[first], segs[1:], schema
        E('ADDR-8 unresolved', citing, addr[:100]); return None

    def ground(citing, addr):
        n['grounds'] += 1; r = resolve(citing, addr)
        if not r: return
        if r[0] == 'publisher': E('GRD-3 cites a publisher', citing); return
        t, segs, schema = r; ta = t['artifact']
        if ta['name'] == arts[citing]['artifact']['name']: E('GRD-4 cites itself', citing)
        if ta['type'] == 'Argument':
            if schema or not (not segs or segs == ['verdict'] or (len(segs) == 1 and any(o['name'] == segs[0] and o['type'] == 'Claim' for o in t['objects']))):
                E('GRD-3 not a Claim, verdict or whole Argument', citing, addr[:100])
            return
        oname, _, refstr = schema.partition('.')
        co = next((o for o in t['objects'] if o['name'] == oname and o['type'] == 'Content'), None)
        if not co or not co['groundable']: E('GRD-3 not groundable content', citing, addr[:100]); return
        prop = segs[0] if segs else None
        if refstr.startswith('quote="'):
            n['quotes'] += 1
            m = re.fullmatch(r'quote="(.*)"(?:&nth=(\d+))?', refstr, re.S); c = ta[prop].count(m.group(1)) if m else 0
            if c < int(m.group(2) or 1) if m else True: E('quote not found', citing, addr[:100])
            elif not m.group(2) and c != 1: E('quote ambiguous', citing, addr[:100])
        elif refstr.startswith(('row=', 'col=')):
            n['cells'] += 1
            kv = dict(x.split('=', 1) for x in refstr.split('&')); rows = list(csv.DictReader(io.StringIO(ta[prop]))); key = list(rows[0])[0]
            hit = rows[:1] if 'row' not in kv else [x for x in rows if x[key] == kv['row']]
            if len(hit) != 1 or ('col' in kv and kv['col'] not in hit[0]): E('cell not found', citing, addr[:120])
        elif refstr.startswith('edge='):
            if int(refstr[5:]) not in [e['id'] for asp in json.loads(ta[prop]) if 'edges' in asp for e in asp['edges']]: E('edge not found', citing, addr)
        else: E('unknown reference string', citing, addr[:100])

    for name, d in arts.items():
        a = d['artifact']
        names = [o['name'] for o in d['objects']]
        if len(names) != len(set(names)): E('duplicate Object name', name)
        addrs = [a[k] for k in ('extracted_from', 'produced_by') if a.get(k)]
        for k in ('inputs', 'justifying_arguments'): addrs += a.get(k, [])
        if a['type'] == 'Model':
            emb = {e['v']['justified_by'] for asp in json.loads(a['network']) if 'edges' in asp for e in asp['edges'] if e['v'].get('justified_by')}
            if emb != set(a['justifying_arguments']): E('MOD-7', name)
            if any(not e['v'].get('justified_by') for asp in json.loads(a['network']) if 'edges' in asp for e in asp['edges']): E('MOD-8 edge without justification', name)
        for ad in addrs: resolve(name, ad)
        for c in d['objects']:
            if c['type'] == 'Content' and c.get('content_digest'):
                if c['location'].startswith('http'): n['remote_not_rechecked'] += 1; continue
                p = os.path.join(folder, c['location'])
                if not os.path.exists(p) or sha(p) != c['content_digest']: E('ATTR-10 content digest', name, c['name'])
                n['digests'] += 1
        if a['type'] != 'Argument': continue
        typ = {o['name']: o['type'] for o in d['objects']}; R = d['relationships']; pc = a['primary_claim']
        if typ.get(pc) != 'Claim': E('primary_claim', name)
        for r in R:
            if typ.get(r['source']) != 'Claim' or typ.get(r['target']) != {'depends_on': 'Claim', 'grounded_by': 'Ground', 'assumes': 'Assumption'}[r['rel']]: E('ARG-12', name, r)
            if r['rel'] == 'depends_on' and r['target'] == pc: E('ARG-4', name)
        reach, stack = {pc}, [pc]
        while stack:
            x = stack.pop()
            for r in R:
                if r['rel'] == 'depends_on' and r['source'] == x and r['target'] not in reach: reach.add(r['target']); stack.append(r['target'])
        for o in d['objects']:
            if o['type'] == 'Claim':
                if not any(r['source'] == o['name'] for r in R): E('CLM-2 no basis', name, o['name'])
                if not o.get('scope'): E('CLM-3 no scope', name, o['name'])
                if o['name'] not in reach: E('Claim not reachable from the primary Claim', name, o['name'])
            if o['type'] in ('Ground', 'Assumption') and sum(r['target'] == o['name'] for r in R) != 1: E('GRD-2/ASM-2', name, o['name'])
            if o['type'] == 'Ground': ground(name, o['citation'])
        if a.get('extracted_from') and not a.get('extraction_method'): E('ARG-15', name)

collection(os.path.dirname(os.path.abspath(__file__)))
print('checked', n)
for f in sorted(done): print('  collection', os.sep.join(f.split(os.sep)[-3:]))
print('\n'.join(err) if err else 'PASS: no errors. Remote content and the sources themselves were not opened.')
sys.exit(1 if err else 0)
