#!/usr/bin/env python3
"""Write the Analysis Artifact and its derived Data Artifact.  Claude (Fable 5.2), 2026-12-18.
    python3 scripts/build_derived.py      (run from the test folder, after build_data.py)"""
import csv, hashlib, io, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'scripts')
import locus_analysis as LA
CID, VER = 'sal-e2e-sarcalumenin-2026', 'SAL-0.1'
INPUTS = ['claude_data_gnomad_rs58255304_v1', 'claude_data_ot_credible_sets_srl_v1']
sha = lambda p: 'sha256:' + hashlib.sha256(open(p, 'rb').read()).hexdigest()

def to_csv(h, rows):
    b = io.StringIO(); w = csv.writer(b, lineterminator='\n'); w.writerow(h); w.writerows(rows); return b.getvalue()

src = open('scripts/locus_analysis.py').read()
refs = [{'name': n, 'type': 'Reference', 'target_name': n, 'digest': sha(f'collection/{n}.json'),
         'locations': [f'{n}.json']} for n in INPUTS]
analysis = {'artifact': {
    'name': 'claude_analysis_srl_locus_v1', 'type': 'Analysis', 'specification_version': VER, 'collection_id': CID,
    'published_by': '@claude', 'created': None, 'groundable': False,
    'title': 'Reference-homozygote frequencies, and where fine-mapping places the cardiac signals at SRL',
    'description': 'From gnomAD counts: the share of participants homozygous for the frameshifted reference allele, by ancestry '
                   'group, against Hardy-Weinberg expectation. From twelve Open Targets credible sets: the posterior probability '
                   'of the frameshift site in each, the probability mass in two position clusters, colocalisation of each trait '
                   'signal with the long-form-exon QTLs, and the overlap of the GWAS sets.',
    'procedure': 'Performed by claude (Claude Fable 5.2) on 2026-12-18 with scripts/locus_analysis.py (Python 3, standard '
                 'library only), whose source as run is in `text`. It reads the two input Artifacts named in `inputs`, pinned '
                 'by the Reference Objects of this Artifact, and nothing else. The two position clusters (constant CLUSTERS) '
                 'were fixed by claude after seeing the QRS credible set and before tabulating the other traits; that choice is '
                 'a judgment of the analyst, not a property of the data. No statistical test is performed: every probability '
                 'reported is Open Targets\' own, re-tabulated.',
    'inputs': [f'@{n}' for n in INPUTS], 'verification_inputs': [], 'text': src},
    'objects': refs + [{'name': 'script', 'type': 'Content', 'groundable': False,
                        'description': 'Source of locus_analysis.py as run, held in `text`. Not groundable (CONT-5).',
                        'addressing_method': 'line=<n> or lines=<n>-<m>, counting from 1.'}],
    'relationships': []}
json.dump(analysis, open('collection/claude_analysis_srl_locus_v1.json', 'w'), indent=1, ensure_ascii=False)

out = LA.run()
desc = {'refhom': ('key', 'Participants homozygous for the reference (frameshifted) allele, by gnomAD dataset and ancestry group, with the percentage expected under Hardy-Weinberg proportions.'),
        'signals': ('study_locus_id', 'One row per credible set: size, posterior probability of the frameshift site (rs58255304) and of the linked missense marker (rs9924822), top variant, and probability mass in the exon and downstream clusters.'),
        'coloc': ('key', 'Colocalisation (h4) of each GWAS or plasma-protein signal with each long-form-exon QTL set.'),
        'overlap': ('key', 'Shared and total variants for each pair of GWAS credible sets.')}
art = {'name': 'claude_data_srl_locus_summary_v1', 'type': 'Data', 'specification_version': VER, 'collection_id': CID,
       'published_by': '@claude', 'created': None, 'authors': ['claude'],
       'produced_by': '@claude_analysis_srl_locus_v1',
       'title': 'SRL locus: reference-homozygote frequencies and fine-mapping summary of the cardiac signals',
       'description': 'Derived values computed by [the Analysis](@claude_analysis_srl_locus_v1) from '
                      '[gnomAD counts](@claude_data_gnomad_rs58255304_v1) and [Open Targets credible sets](@claude_data_ot_credible_sets_srl_v1). '
                      'Exon cluster = chr16:4,205,200-4,208,104; downstream cluster = chr16:4,208,105-4,225,000 (GRCh38).'}
objs = []
for k, (h, rows) in out.items():
    art[k] = to_csv(h, rows)
    objs.append({'name': k, 'type': 'Content', 'groundable': True, 'description': desc[k][1],
                 'addressing_method': f'Held as CSV in the `{k}` property. row=<{desc[k][0]}>&col=<column name> addresses one value; row=<{desc[k][0]}> alone addresses a row.'})
json.dump({'artifact': art, 'objects': objs, 'relationships': []},
          open('collection/claude_data_srl_locus_summary_v1.json', 'w'), indent=1, ensure_ascii=False)
print('wrote analysis and summary')
