#!/usr/bin/env python3
"""Stream three result files of Zenodo record 7335298 (Assum et al. 2022), keep the header and the rows for gene SRL,
and record the SHA-256 and size of each whole file as streamed. The whole files are not kept.
Claude (Fable 5.2), 2026-12-18.   python3 pulls/assum2022/fetch.py"""
import hashlib, json, os, urllib.request
d = os.path.dirname(os.path.abspath(__file__)); out = {}
for f in ['pQTL_right_atrial_appendage_allpairs_clump.txt', 'res_pQTL_right_atrial_appendage_allpairs_clump.txt', 'ratioQTL_right_atrial_appendage_allpairs_clump.txt']:
    u = f'https://zenodo.org/api/records/7335298/files/{f}/content'
    h = hashlib.sha256(); n = 0; buf = b''; keep = []; first = True; genes = 0; last = None
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script'}), timeout=120) as r:
        while True:
            c = r.read(1 << 20)
            if not c: break
            h.update(c); n += len(c); buf += c
            lines = buf.split(b'\n'); buf = lines.pop()
            for ln in lines:
                if first: keep.append(ln); first = False; continue
                g = ln.split(b'\t', 1)[0]
                if g != last: genes += 1; last = g
                if g == b'SRL': keep.append(ln)
    open(f'{d}/SRL_{f}', 'wb').write(b'\n'.join(keep) + b'\n')
    out[f] = {'url': u, 'bytes': n, 'sha256': h.hexdigest(), 'gene_blocks': genes, 'srl_rows': len(keep) - 1}
    print(f, out[f], flush=True)
json.dump(out, open(f'{d}/fetch_log.json', 'w'), indent=1)
