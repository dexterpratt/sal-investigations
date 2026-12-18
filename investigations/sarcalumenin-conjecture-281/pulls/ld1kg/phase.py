#!/usr/bin/env python3
"""Phased haplotype counts at the SRL locus from the 1000 Genomes 30x phased panel (3,202 samples).
Claude (Fable 5.2), 2026-12-18. Reads the tabix index and only the compressed blocks covering the region.
Writes region VCF lines (genotypes kept) to region.vcf, haplotype counts to haplotypes.json."""
import gzip, json, struct, urllib.request, zlib, hashlib, collections, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/'
VCF = BASE + '1kGP_high_coverage_Illumina.chr16.filtered.SNV_INDEL_SV_phased_panel.vcf.gz'
PANEL = 'https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/20130606_g1k_3202_samples_ped_population.txt'
BEG, END = 4206700, 4208600          # GRCh38, 1-based
def get(u, rng=None):
    r = urllib.request.Request(u, headers={'User-Agent': 'research-script'})
    if rng: r.add_header('Range', 'bytes=%d-%d' % rng)
    return urllib.request.urlopen(r, timeout=120).read()
tbi = gzip.decompress(get(VCF + '.tbi'))
n_ref, = struct.unpack_from('<i', tbi, 4); l_nm, = struct.unpack_from('<i', tbi, 32)
names = tbi[36:36 + l_nm].split(b'\0')[:-1]; off = 36 + l_nm; lo = None
for i in range(n_ref):
    n_bin, = struct.unpack_from('<i', tbi, off); off += 4
    for _ in range(n_bin):
        b, n_chunk = struct.unpack_from('<Ii', tbi, off); off += 8 + 16 * n_chunk
    n_intv, = struct.unpack_from('<i', tbi, off); off += 4
    if names[i] == b'chr16':
        iv = struct.unpack_from('<%dQ' % n_intv, tbi, off); lo = iv[(BEG - 1) >> 14]; hi = iv[min(((END) >> 14) + 1, n_intv - 1)]
    off += 8 * n_intv
c0, u0 = lo >> 16, lo & 0xFFFF; c1 = (hi >> 16) + 70000
def blocks(buf):
    p = 0; out = b''
    while p + 18 <= len(buf):
        bsize = struct.unpack_from('<H', buf, p + 16)[0] + 1
        if p + bsize > len(buf): break
        out += zlib.decompress(buf[p + 18:p + bsize - 8], -15); p += bsize
    return out
head = blocks(get(VCF, (0, 400000)))
samples = [l for l in head.split(b'\n') if l.startswith(b'#CHROM')][0].decode().split('\t')[9:]
data = blocks(get(VCF, (c0, c1)))[u0:]
rows = {}
with open('region.vcf', 'w') as f:
    for ln in data.split(b'\n'):
        x = ln.decode().split('\t')
        if len(x) < 10 or x[0] != 'chr16': continue
        pos = int(x[1])
        if pos > END: break
        if pos >= BEG: f.write(ln.decode() + '\n'); rows[(pos, x[3], x[4])] = x[9:]
pop = {}
for ln in get(PANEL).decode().split('\n')[1:]:
    x = ln.split()
    if len(x) >= 7: pop[x[1]] = x[6]
A = (4206754, 'TC', 'T'); out = {'source': VCF, 'panel': PANEL, 'region': [BEG, END], 'frameshift_site_present': A in rows, 'pairs': {}}
print(len(samples), 'samples;', len(rows), 'variants in region;', 'frameshift site present:', A in rows)
print([k for k in rows if 4206740 <= k[0] <= 4206770])
if A in rows:
    for B in [(4208172, 'T', 'C'), (4208512, 'T', 'C'), (4207285, 'T', 'C')]:
        if B not in rows: print('missing', B); continue
        for grp in ('ALL', 'EUR', 'AFR', 'EAS', 'SAS', 'AMR'):
            c = collections.Counter()
            for s, ga, gb in zip(samples, rows[A], rows[B]):
                if grp != 'ALL' and pop.get(s) != grp: continue
                ga, gb = ga.split(':')[0], gb.split(':')[0]
                if '|' not in ga or '|' not in gb: continue
                for a, b in zip(ga.split('|'), gb.split('|')): c[('del' if a == '1' else 'ref') + '_' + (B[2] if b == '1' else B[1])] += 1
            out['pairs'].setdefault('%d_%s_%s' % B, {})[grp] = dict(c)
            if grp in ('ALL', 'EUR'): print(B, grp, dict(c))
json.dump(out, open('haplotypes.json', 'w'), indent=1)
