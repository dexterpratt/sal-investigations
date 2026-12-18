#!/usr/bin/env python3
"""Imported Data: associations of genetic variants with sarcalumenin protein in human atrium (Assum et al. 2022).
Claude (Fable 5.2), 2026-12-18.   python3 scripts/build_assum.py   (after pulls/assum2022/fetch.py)"""
import ast, csv, io, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CID, VER = 'sal-e2e-sarcalumenin-2026', 'SAL-0.1'
D = 'pulls/assum2022/'
log = json.load(open(D + 'fetch_log.json')) if os.path.exists(D + 'fetch_log.json') else {}
if not log:   # the fetch is still running: take what its progress lines report
    for ln in open(D + 'fetch_progress.txt'):
        k, _, v = ln.partition(' '); log[k] = ast.literal_eval(v)
mp = json.load(open(D + 'map_log.json'))
eff = {r['rs_id']: r['effect_allele'] for r in csv.DictReader(open(D + 'map_chr16_4256000_4259000.txt'), delimiter='\t')}
def to_csv(h, rows):
    b = io.StringIO(); w = csv.writer(b, lineterminator='\n'); w.writerow(h); w.writerows(rows); return b.getvalue()
tabs, summ, objs = {}, [], []
for kind, f in (('pqtl', 'pQTL_right_atrial_appendage_allpairs_clump.txt'), ('res_pqtl', 'res_pQTL_right_atrial_appendage_allpairs_clump.txt'),
                ('ratio_qtl', 'ratioQTL_right_atrial_appendage_allpairs_clump.txt')):
    if f not in log or not os.path.exists(D + 'SRL_' + f): continue
    r = list(csv.DictReader(open(D + 'SRL_' + f), delimiter='\t'))
    near = [x for x in r if 4250000 <= int(x['variant_pos']) <= 4275000]     # GRCh37; the frameshift site is at 4,256,755
    best = min(r, key=lambda x: float(x['pvalue']))
    tabs[kind] = to_csv(['rs_id', 'pos_grch37', 'pos_grch38', 'allele1', 'allele2', 'effect_allele', 'beta', 't', 'p', 'fdr'],
                        [[x['rs_id'], x['variant_pos'], int(x['variant_pos']) - 50001, x['Allele1'], x['Allele2'], eff.get(x['rs_id'], ''),
                          f"{float(x['beta']):.4f}", f"{float(x['statistic']):.3f}", f"{float(x['pvalue']):.3g}", f"{float(x['FDR']):.3f}"]
                         for x in sorted(near, key=lambda x: int(x['variant_pos']))])
    summ.append([kind, len(r), min(int(x['variant_pos']) for x in r), max(int(x['variant_pos']) for x in r), len(near),
                 sum(x['rs_id'] in ('rs58255304', 'rs9924822') for x in r), best['rs_id'], f"{float(best['pvalue']):.3g}", f"{float(best['beta']):.4f}",
                 f"{min(float(x['FDR']) for x in r):.3f}", sum(float(x['pvalue']) < 1e-3 for x in r)])
    objs.append({'name': 'file_' + kind, 'type': 'Content', 'groundable': False,
                 'description': f'The whole result file {f} ({log[f]["bytes"]} bytes) as streamed 2026-12-18; not kept. The rows for gene SRL are kept in pulls/assum2022/.',
                 'addressing_method': 'The whole file.', 'location': log[f]['url'], 'access_method': 'Open download from Zenodo record 7335298 (doi:10.5281/zenodo.7335298).',
                 'content_digest': 'sha256:' + log[f]['sha256']})
    objs.append({'name': kind, 'type': 'Content', 'groundable': True, 'description': f'Rows of {f} for gene SRL within chr16:4,250,000-4,275,000 (GRCh37).',
                 'addressing_method': f'Held as CSV in the `{kind}` property. row=<rs_id>&col=<column name> addresses one value; row=<rs_id> alone addresses a row.'})
objs.append({'name': 'file_allele_map', 'type': 'Content', 'groundable': False, 'description': 'map_AFHRI_B_effect_alleles.txt as streamed; not kept.',
             'addressing_method': 'The whole file.', 'location': mp['url'], 'access_method': 'Open download from Zenodo record 7335298.', 'content_digest': 'sha256:' + mp['sha256']})
objs.append({'name': 'summary', 'type': 'Content', 'groundable': True, 'description': 'One row per result file: tests for SRL, whether the frameshift site was tested, best result.',
             'addressing_method': 'Held as CSV in the `summary` property. row=<analysis>&col=<column name> addresses one value; row=<analysis> alone addresses a row.'})
art = {'name': 'claude_data_assum2022_srl_protein_v1', 'type': 'Data', 'specification_version': VER, 'collection_id': CID, 'published_by': '@claude', 'created': None,
       'title': 'Genetic associations with sarcalumenin protein in human right atrial appendage (Assum et al. 2022), SRL locus',
       'description': 'From the full cis association results of a study of about 75 patients undergoing bypass surgery, protein by mass spectrometry at gene level '
                      '(all forms of sarcalumenin together). `pqtl`: protein abundance. `res_pqtl`: protein after regressing out the gene\'s mRNA. `ratio_qtl`, if present: '
                      'protein-to-mRNA ratio. `beta` is per copy of `effect_allele` as the study\'s allele map gives it. The study did not test rs58255304 or rs9924822. '
                      'Positions are GRCh37; `pos_grch38` subtracts 50,001, which holds across this interval.',
       'authors': ['Assum I', 'Krause J', 'Scheinhardt MO', 'Müller C', 'Hammer E', 'Börschel CS', 'Völker U', 'Conradi L', 'Geelhoed B', 'Zeller T', 'Schnabel RB', 'Heinig M'],
       'import_method': 'Files of Zenodo record 7335298 (extended data of Assum et al. 2022, Nat Commun, doi:10.1038/s41467-022-27953-1) were streamed by claude on 2026-12-18 with '
                        'pulls/assum2022/fetch.py, which hashes each whole file and keeps the header and the rows whose gene is SRL. Rows within chr16:4,250,000-4,275,000 are '
                        'given here; numbers are rounded (beta 4 decimals, P 3 significant figures). The effect allele was joined from the study\'s allele map by rs_id. '
                        'Result files present: ' + ', '.join(tabs) + '.',
       'summary': to_csv(['analysis', 'tests_for_srl', 'min_pos_grch37', 'max_pos_grch37', 'tests_in_window', 'frameshift_or_marker_tested', 'best_rs_id', 'best_p',
                          'best_beta', 'min_fdr', 'tests_p_below_0.001'], summ)}
art.update(tabs)
json.dump({'artifact': art, 'objects': objs, 'relationships': []}, open('collection/claude_data_assum2022_srl_protein_v1.json', 'w'), indent=1, ensure_ascii=False)
print('wrote', list(tabs), summ)
