#!/usr/bin/env python3
"""Stage the sarcalumenin test in the SAX layout: per-source collections in sax-library,
one investigation in sal-investigations. Claude (Fable 5.2, thesis session), 2026-12-18.

    python3 scripts/migrate_to_sax.py [<sax-workspace>]

Reads collection/ here. Writes submissions only (`created` stays null); commits nothing.
Conventions (decided by Dexter Pratt 2026-12-18): one library collection per source; collection_id a
urn:uuid kept across releases; every member carries manifest_uri "manifest.json"; no article text in
our repositories (abstract and short quoted passages only); an extracted Claim is the authors' own;
the publisher of a library file is the agent that made it. Inside a collection names resolve through
the Manifest; across collections through a pinned Reference whose alias is the old member name, so no
address is rewritten. Cross-repository locations are draft relative paths until the library is published."""
import glob, hashlib, json, os, re, shutil, sys, uuid
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE)
WS = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/Documents/GitHub/sax-workspace')
LIB, SLUG = f'{WS}/sax-library/collections', 'sarcalumenin-conjecture-281'
INV = f'{WS}/sal-investigations/investigations/{SLUG}'
sha = lambda p: 'sha256:' + hashlib.sha256(open(p, 'rb').read()).hexdigest()

SOURCES = {   # folder: (title, description, members by old name)
 'claude-conjectures-281': ('Claude Conjectures 281: a common human frameshift may reduce and shorten long-form sarcalumenin',
     'The conjecture page (https://conjectures.claude.com/genome-gazing/281) as quoted passages, and two Arguments extracted from it.',
     ['claude_pub_conjecture_281_v1', 'claude_arg_conjecture_281_v1', 'claude_arg_conjecture_281_cardiac_v1']),
 'pmid-15569689': ('Yoshida et al. 2005, J Biol Chem: sarcalumenin-deficient mice', 'Abstract and quoted passages, and one extracted Argument.',
     ['opus_pub_pmid_15569689_v1', 'opus_arg_pmid_15569689_v1']),
 'pmid-18006473': ('Shimura et al. 2008, Cardiovasc Res: sarcalumenin under pressure overload', 'Abstract and quoted passages, and one extracted Argument.',
     ['opus_pub_pmid_18006473_v1', 'opus_arg_pmid_18006473_v1']),
 'pmid-19502553': ('Jiao et al. 2009, Am J Physiol Heart Circ Physiol: sarcalumenin and endurance exercise', 'Abstract and quoted passages, and one extracted Argument.',
     ['opus_pub_pmid_19502553_v1', 'opus_arg_pmid_19502553_v1']),
}
RENAME = {'opus_pub_pmid_18006473_v1': 'claude_pub_pmid_18006473_v1', 'opus_arg_pmid_18006473_v1': 'claude_arg_pmid_18006473_v1'}   # extracted by claude
PUBLISHERS = {'claude': 'Claude Fable 5.2, thesis session (Anthropic model; operated for Dexter Pratt)',
              'opus': 'Claude Opus 5.5 reader subagents of the thesis session'}
REMOTE = {'sources/supp/PMC8782899/MOESM4_ESM.xlsx': 'https://pmc-oa-opendata.s3.amazonaws.com/PMC8782899.1/41467_2022_27953_MOESM4_ESM.xlsx',
          'sources/supp/PMC12824914/mmc1.xlsx': 'https://pmc-oa-opendata.s3.amazonaws.com/PMC12824914.1/mmc1.xlsx'}

idf = 'scripts/collection_ids.json'       # UUIDs are made once and kept
IDS = json.load(open(idf)) if os.path.exists(idf) else {}
for k in list(SOURCES) + [SLUG]: IDS.setdefault(k, uuid.uuid4().urn)
json.dump(IDS, open(idf, 'w'), indent=1)

arts = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob('collection/*_v1.json'))}
where = {m: k for k, (_, _, ms) in SOURCES.items() for m in ms}
for n in arts: where.setdefault(n, SLUG)
new = lambda n: RENAME.get(n, n)
QUOTE = re.compile(r'@(\w+)\.text#text_span\.quote="(.*)"(?:&nth=\d+)?$', re.S)

# ---- 1. publications: keep the abstract and only the passages that some Ground quotes
quoted = {}
for d in arts.values():
    for o in d['objects']:
        m = o['type'] == 'Ground' and QUOTE.match(o['citation'])
        if m: quoted.setdefault(m.group(1), [])
        if m and m.group(2) not in quoted[m.group(1)]: quoted[m.group(1)].append(m.group(2))
MARK = '\n\n[Passages quoted from the body. Each line below is one passage; the source itself is not reproduced.]\n\n'
stats = {}
for p, qs in quoted.items():
    a = arts[p]['artifact']; t = a['text']
    for q in qs: assert q in t, (p, q[:50])
    if '[Passages quoted from the body' in t: head = t.split('\n\n[Passages quoted')[0]
    elif t.startswith('ABSTRACT\n\n'): head = t[:t.index('\n\nINTRODUCTION\n')]
    else: head = a['title']                       # the conjecture page: no abstract; title only
    body = []
    for q in sorted(qs, key=len, reverse=True):
        if q not in head and not any(q in b for b in body): body.append(q)
    body.sort(key=t.index)
    a['text'] = head + MARK + '\n\n'.join(body)
    stats[p] = (len(t.split()), len(a['text'].split()), len(body))
    kind = 'the title' if head == a['title'] else 'the abstract'
    note = (f'Held here: {kind} and the {len(body)} passages that Grounds quote ({sum(len(b.split()) for b in body)} words), each on its own line, in the order '
            'of the source. A passage that lies inside the abstract or inside another passage is not repeated. The source itself is not reproduced, so absence '
            'from `text` does not show absence from the source. `text` was cut to this on 2026-12-18 for the shared library. ')
    im = re.sub(r' \(sources/papers/\d+\.pdf\)', '', a['import_method'])
    if im.startswith('Full text. '): im = 'How the source was first rendered, before the cut: ' + im[len('Full text. '):]
    if not im.startswith('Held here'): a['import_method'] = note + im
def fix_quote(cit):
    m = QUOTE.match(cit)
    if not m: return cit
    old = {v: k for k, v in RENAME.items()}.get(m.group(1), m.group(1))
    c = arts[old]['artifact']['text'].count(m.group(2)); assert c >= 1
    return f'@{m.group(1)}.text#text_span.quote="{m.group(2)}"' + ('&nth=1' if c > 1 else '')

# ---- 2. write each collection
def prepare(name, d, cid):
    s = json.dumps(d, ensure_ascii=False)
    if name in RENAME:
        for o, n_ in RENAME.items(): s = s.replace(o, n_)
        s = s.replace('"published_by": "@opus"', '"published_by": "@claude"')
    d = json.loads(s); a = d['artifact']; out = {}
    for k, v in a.items():
        out[k] = cid if k == 'collection_id' else v
        if k == 'collection_id': out['manifest_uri'] = 'manifest.json'
    d['artifact'] = out
    for o in d['objects']:
        if o['type'] == 'Ground': o['citation'] = fix_quote(o['citation'])
        if o.get('location') in REMOTE: o['location'] = REMOTE[o['location']]
    return d
def dump(d, path): json.dump(d, open(path, 'w'), indent=1, ensure_ascii=False); open(path, 'a').write('\n')
def manifest(folder, key, title, desc, names):
    pubs = sorted({json.load(open(f'{folder}/{n}.json'))['artifact']['published_by'][1:] for n in names})
    dump({'artifact': {'name': 'manifest', 'type': 'Manifest', 'specification_version': 'SAL-0.1', 'collection_id': IDS[key], 'published_by': '@claude',
                       'created': None, 'groundable': False, 'profiles': [], 'title': title, 'description': desc},
          'objects': [{'name': p, 'type': 'Publisher', 'title': PUBLISHERS[p]} for p in sorted(set(pubs) | {'claude'})] +
                     [{'name': n, 'type': 'Member', 'target_name': n, 'locations': [f'{n}.json'], 'digest': sha(f'{folder}/{n}.json')} for n in sorted(names)],
          'relationships': []}, f'{folder}/manifest.json')

for key, (title, desc, ms) in SOURCES.items():
    folder = f'{LIB}/{key}'; os.makedirs(folder, exist_ok=True)
    for old in glob.glob(f'{folder}/*.json'): os.remove(old)
    for m in ms: dump(prepare(m, arts[m], IDS[key]), f'{folder}/{new(m)}.json')
    manifest(folder, key, title, desc, [new(m) for m in ms])

os.makedirs(INV, exist_ok=True)
for old in glob.glob(f'{INV}/*.json'): os.remove(old)
shutil.rmtree(f'{INV}/pulls', ignore_errors=True); shutil.copytree('pulls', f'{INV}/pulls')
mine = [n for n in arts if where[n] == SLUG]
ADDR = re.compile(r'@(\w+)')
out = {}
for n in mine:                                   # pass 1: everything but pins
    d = prepare(n, arts[n], IDS[SLUG])
    used = {x for x in ADDR.findall(json.dumps(d, ensure_ascii=False)) if x in arts and where[x] != SLUG}
    d['objects'] = [o for o in d['objects'] if not (o['type'] == 'Reference' and o['name'] in used)]
    for x in sorted(used):
        d['objects'].append({'name': x, 'type': 'Reference', 'target_name': new(x),
                             'locations': [f'../../../sax-library/collections/{where[x]}/{new(x)}.json'],
                             'digest': sha(f'{LIB}/{where[x]}/{new(x)}.json')})
    out[n] = d
pinned_inside = {n: [o for o in d['objects'] if o['type'] == 'Reference' and o.get('target_name') in mine] for n, d in out.items()}
order = [n for n in mine if not pinned_inside[n]] + [n for n in mine if pinned_inside[n]]
for n in order:                                  # pass 2: targets of inside pins are written first
    for o in pinned_inside[n]:
        assert not pinned_inside[o['target_name']]; o['digest'] = sha(f"{INV}/{o['target_name']}.json")
    dump(out[n], f'{INV}/{n}.json')
manifest(INV, SLUG, 'Investigation: conjecture 281 (sarcalumenin) tested against public data',
         'Data, analyses, Arguments, a pathway Model and an assessment bearing on Claude Conjectures 281. Sources are cited from the SAX library.', mine)
print('collection ids:', json.dumps(IDS, indent=1))
for p, (a, b, c) in stats.items(): print(f'{new(p)}: text {a} -> {b} words, {c} passages beside the head')
print('library:', {k: len(v[2]) for k, v in SOURCES.items()}, '| investigation:', len(mine),
      '| cross-repository References:', sum(1 for d in out.values() for o in d['objects'] if o['type'] == 'Reference' and '../' in o['locations'][0]))
