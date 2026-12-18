#!/usr/bin/env python3
"""Imported Data: phased haplotype counts at the SRL locus, 1000 Genomes 30x panel.
Claude (Fable 5.2), 2026-12-18.   python3 scripts/build_ld.py   (after pulls/ld1kg/phase.py)"""
import csv, hashlib, io, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
h = json.load(open('pulls/ld1kg/haplotypes.json'))
RS = {'4208172_T_C': 'rs889807', '4208512_T_C': 'rs889805', '4207285_T_C': 'rs9924822'}
rows = []
for k, groups in h['pairs'].items():
    for g, c in groups.items():
        a, b = k.split('_')[1], k.split('_')[2]
        rr, dd, rd, dr = c.get('ref_' + a, 0), c.get('del_' + b, 0), c.get('ref_' + b, 0), c.get('del_' + a, 0)
        n = rr + dd + rd + dr; pA, pB = (dd + dr) / n, (dd + rd) / n; D = dd / n - pA * pB
        r2 = D * D / (pA * (1 - pA) * pB * (1 - pB)) if 0 < pA < 1 and 0 < pB < 1 else ''
        rows.append([f'{RS[k]}_{g}', RS[k], f'chr16:{k.split("_")[0]}', a, b, g, n, rr, dd, rd, dr,
                     f'{dd / (dd + dr):.4f}', f'{rr / (rr + rd):.4f}', f'{r2:.4f}' if r2 != '' else ''])
buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n')
w.writerow(['pair', 'rs_id', 'position_grch38', 'other_allele', 'alt_allele', 'group', 'haplotypes', 'frameshift_ref_with_other', 'deletion_with_alt',
            'frameshift_ref_with_alt', 'deletion_with_other', 'share_of_deletion_haplotypes_with_alt', 'share_of_ref_haplotypes_with_other', 'r2']); w.writerows(rows)
art = {'name': 'claude_data_1kg_srl_haplotypes_v1', 'type': 'Data', 'specification_version': 'SAL-0.1', 'collection_id': 'sal-e2e-sarcalumenin-2026',
       'published_by': '@claude', 'created': None,
       'title': 'Phased haplotype counts between the SRL frameshift site and three linked variants, 1000 Genomes',
       'description': 'For each linked variant and each superpopulation group, the number of phased haplotypes carrying each combination of allele at rs58255304 '
                      '(frameshifted reference TC, or frame-restoring deletion T) and allele at the linked variant. Answers which alleles travel together.',
       'authors': ['1000 Genomes Project Consortium; New York Genome Center (30x phased panel, Byrska-Bishop et al. 2022)'],
       'import_method': 'Read by claude on 2026-12-18 with pulls/ld1kg/phase.py from the phased panel of 3,202 samples (chr16 file, URL in `location` of file_region), using its tabix '
                        'index to fetch only the compressed blocks covering chr16:4,206,700-4,208,600 (GRCh38). The lines of that region, genotypes included, are kept as '
                        'pulls/ld1kg/region.vcf. Groups are the superpopulation column of the project sample table. The panel includes related samples (602 trios); counts are '
                        'of all haplotypes, not of unrelated ones. Phasing is statistical. r2 computed here from the counts.',
       'haplotypes': buf.getvalue()}
objs = [{'name': 'haplotypes', 'type': 'Content', 'groundable': True, 'description': 'One row per linked variant and group.',
         'addressing_method': 'Held as CSV in the `haplotypes` property. row=<pair>&col=<column name> addresses one value; row=<pair> alone addresses a row.'},
        {'name': 'file_region', 'type': 'Content', 'groundable': False, 'description': 'The VCF lines of the region as read.', 'addressing_method': 'The whole file.',
         'location': 'pulls/ld1kg/region.vcf', 'access_method': 'Source: ' + h['source'],
         'content_digest': 'sha256:' + hashlib.sha256(open('pulls/ld1kg/region.vcf', 'rb').read()).hexdigest()}]
json.dump({'artifact': art, 'objects': objs, 'relationships': []}, open('collection/claude_data_1kg_srl_haplotypes_v1.json', 'w'), indent=1, ensure_ascii=False)
for r in rows:
    if r[5] in ('EUR', 'ALL'): print(r[0], r[6:])
