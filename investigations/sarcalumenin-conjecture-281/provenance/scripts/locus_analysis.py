#!/usr/bin/env python3
"""Analysis of the SRL locus from the imported Data Artifacts.

Claude (Fable 5.2, thesis session), 2026-12-18. Standard library only.
    python3 scripts/locus_analysis.py            (run from the test folder)

Reads three Data Artifacts of the collection and writes the tables of the
derived Data Artifact as CSV on standard output sections; build_derived.py
wraps them. Nothing is read from the network.

1. refhom: for each gnomAD dataset and ancestry group, the number and
   percentage of participants homozygous for the reference (frameshifted)
   allele, and the percentage expected under Hardy-Weinberg proportions.
2. signals: for each of the twelve credible sets, its size, the posterior
   probability (PIP) of the frameshift site rs58255304 and of the linked
   missense marker rs9924822, the top variant, and the PIP mass that falls
   in each of two position clusters (see CLUSTERS).
3. coloc: for each GWAS or pQTL set, its colocalisation (h4) with each of the
   five long-form-exon QTL sets, where Open Targets reports one.
4. overlap: for each pair of GWAS sets, shared and total variants.
"""
import csv, io, json, sys

FS, MS = '16_4206754_TC_T', '16_4207285_T_C'
# Two clusters by GRCh38 position on chr16, fixed before looking at traits other than QRS:
# 'exon' = within 1.5 kb of the long-form exon (chr16:4,206,727-4,208,104) on its 5' side, where the frameshift
# and the linked marker lie; 'downstream' = 4,208,105 and beyond (toward and past the next exons).
CLUSTERS = {'exon': (4205200, 4208104), 'downstream': (4208105, 4225000)}


def tab(art, prop):
    return list(csv.DictReader(io.StringIO(art['artifact'][prop])))


def load(name):
    return json.load(open(f'collection/{name}.json'))


def run():
    out = {}
    g = tab(load('claude_data_gnomad_rs58255304_v1'), 'counts')
    rows = []
    for r in g:
        ac, an, hom = int(r['ac']), int(r['an']), int(r['hom_alt'])
        n = an // 2
        het = ac - 2 * hom
        refhom = n - het - hom
        q = 1 - ac / an                     # reference (frameshift) allele frequency
        rows.append([r['key'], r['dataset'], r['group'], n, refhom, f'{100 * refhom / n:.1f}', f'{q:.3f}', f'{100 * q * q:.1f}'])
    out['refhom'] = (['key', 'dataset', 'group', 'participants', 'ref_homozygotes', 'ref_hom_pct', 'ref_allele_freq',
                      'hwe_expected_pct'], rows)

    cs = load('claude_data_ot_credible_sets_srl_v1')
    sets, mem, col = tab(cs, 'sets'), tab(cs, 'members'), tab(cs, 'colocalisations')
    bymem = {}
    for m in mem:
        bymem.setdefault(m['study_locus_id'], []).append(m)
    rows = []
    for s in sets:
        ms = bymem[s['study_locus_id']]
        pip = {m['variant']: float(m['pip']) for m in ms}
        top = max(ms, key=lambda m: float(m['pip']))
        mass = {}
        for k, (a, b) in CLUSTERS.items():
            mass[k] = sum(p for v, p in pip.items() if a <= int(v.split('_')[1]) <= b)
        rank = 1 + sum(1 for p in pip.values() if p > pip.get(FS, -1)) if FS in pip else ''
        rows.append([s['study_locus_id'], s['study_type'], s['trait'], s['tissue'], s['finemapping_method'], len(ms),
                     f'{pip[FS]:.3f}' if FS in pip else 'absent', rank, f'{pip[MS]:.3f}' if MS in pip else 'absent',
                     top['variant'], top['rsid'], top['pip'], f'{mass["exon"]:.2f}', f'{mass["downstream"]:.2f}',
                     f'{sum(pip.values()):.2f}'])
    out['signals'] = (['study_locus_id', 'study_type', 'trait', 'tissue', 'finemapping_method', 'n_variants', 'pip_frameshift',
                       'rank_frameshift', 'pip_missense_marker', 'top_variant', 'top_rsid', 'top_pip', 'pip_mass_exon_cluster',
                       'pip_mass_downstream_cluster', 'pip_mass_total'], rows)

    qtl = {s['study_locus_id']: f"{s['study_type']} {s['trait']} / {s['tissue']}" for s in sets
           if s['study_type'] in ('eqtl', 'sqtl')}
    rows = []
    for s in sets:
        if s['study_type'] not in ('gwas', 'pqtl'):
            continue
        for c in col:
            if c['study_locus_id'] == s['study_locus_id'] and c['other_study_locus_id'] in qtl:
                rows.append([c['key'], s['trait'], qtl[c['other_study_locus_id']], c['h4'], c['clpp'], c['n_coloc_variants'],
                             c['beta_sign']])
    out['coloc'] = (['key', 'trait', 'long_form_exon_qtl', 'h4', 'clpp', 'n_coloc_variants', 'beta_sign'], rows)

    gw = [s for s in sets if s['study_type'] == 'gwas']
    rows = []
    for i, a in enumerate(gw):
        for b in gw[i + 1:]:
            A = {m['variant'] for m in bymem[a['study_locus_id']]}
            B = {m['variant'] for m in bymem[b['study_locus_id']]}
            rows.append([f"{a['study_locus_id']}:{b['study_locus_id']}", a['trait'], b['trait'], len(A & B), len(A | B)])
    out['overlap'] = (['key', 'trait_a', 'trait_b', 'shared_variants', 'union_variants'], rows)
    return out


if __name__ == '__main__':
    for k, (h, rows) in run().items():
        print(f'## {k}')
        w = csv.writer(sys.stdout, lineterminator='\n')
        w.writerow(h)
        w.writerows(rows)
