#!/usr/bin/env python3
"""The search for tissue protein data on sarcalumenin by genotype, recorded as an Analysis and its Data.
Claude (Fable 5.2), 2026-12-18.   python3 scripts/build_survey.py   (after pulls/survey/epmc.py has been run)"""
import csv, hashlib, io, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CID, VER = 'sal-e2e-sarcalumenin-2026', 'SAL-0.1'
sha = lambda p: 'sha256:' + hashlib.sha256(open(p, 'rb').read()).hexdigest()
def to_csv(h, rows):
    b = io.StringIO(); w = csv.writer(b, lineterminator='\n'); w.writerow(h); w.writerows(rows); return b.getvalue()
Q = json.load(open('pulls/survey/queries.json'))
CRITERION = ('A hit qualifies if it reports the amount of sarcalumenin protein, of any form, in human heart or skeletal muscle '
             'in relation to genotype at the SRL locus (rs58255304, rs9924822 or any other cis variant).')
# screening decisions, made by claude on 2026-12-18
role = {'control_frameshift': ('control', 'FAILED: PMID 39488654, which reports the SRL frameshift, was not retrieved; it names SRL only in a supplementary table'),
        'control_abstract': ('control', 'passed: retrieved PMID 18006473 and PMID 19502553, known to be relevant'),
        'q1_pqtl': ('search', 'none qualifies; 16 of 32 are conference abstract books; PMID 42064289 names SRL among genes associated with cardiac imaging traits, from plasma pQTLs'),
        'q2_variant_ids': ('search', 'no hits: variant identifiers are not found in indexed text'),
        'q3_isoform_genotype': ('search', 'none qualifies; PMID 38456420 quantifies the long form in human heart, not by genotype'),
        'q4_tissue_pqtl_heart': ('dataset discovery', 'one tissue pQTL study found: PMID 35064145 (atrial appendage)'),
        'q5_tissue_pqtl_muscle': ('dataset discovery', 'one tissue pQTL study found: PMID 41456820 (skeletal muscle, liver, arteries)'),
        'q6_gtex_proteome': ('dataset discovery', 'PMID 32916130: proteomes of 32 tissues from 14 genotyped GTEx donors'),
        'q7_sar_human_protein': ('search', 'none qualifies; human studies of sarcalumenin protein concern ageing, tubular aggregates and ACTN3 genotype, none SRL genotype')}
qrows, objs, tot = [], [], 0
for k, v in Q['queries'].items():
    j = json.load(open(f'pulls/survey/epmc_{k}.json')); n = j['hitCount']
    if role[k][0] == 'search': tot += n
    qrows.append([k, role[k][0], v, n, len(j['resultList']['result']), 'titles' if n else 'none', 0, role[k][1]])
    objs.append({'name': f'response_{k}', 'type': 'Content', 'groundable': False, 'description': f'Europe PMC response for query {k}, as received. Stored outside the Artifact.',
                 'addressing_method': 'The whole file.', 'location': f'pulls/survey/epmc_{k}.json',
                 'access_method': 'python3 pulls/survey/epmc.py reruns every query in pulls/survey/queries.json; results change as the index grows.',
                 'content_digest': sha(f'pulls/survey/epmc_{k}.json')})
qrows.append(['all_searches', 'total', 'q1, q2, q3 and q7 together (not de-duplicated)', tot, tot, 'titles', 0, 'no hit meets the criterion'])
cand = [
 ['pmid_35064145', 'Assum et al. 2022, Nat Commun, 10.1038/s41467-022-27953-1', 'human atrial appendage; mass spectrometry; cis-pQTLs for 1,337 proteins', 'full text (PubMed Central)', 0, 'no', 'examined (MOESM4, all 41 sheets)', 'Sarcalumenin protein WAS measured, at gene level (all forms together), in about 73 people. It is absent from the list of significant cis-pQTLs (FDR 0.05) and has no significant cis-eQTL in this cohort; protein and mRNA are uncorrelated (r = 0.09, P = 0.44). Statistics for non-significant pairs are not in the workbook but in a Zenodo deposit, examined afterwards and held as claude_data_assum2022_srl_protein_v1: a nominal association at linked variants is there. A gene-level null in 73 people does not test a long-form-specific effect: an effect of 0.47 SD per allele would give P near 0.006, short of the study\'s threshold.'],
 ['pmid_41456820', 'Mol Metab 2026, 10.1016/j.molmet.2025.102314', 'human skeletal muscle, liver, aorta, mammary artery; Olink affinity panels; 284 patients (STARNET)', 'full text (PubMed Central)', 0, 'no', 'examined (mmc1, all 16 sheets)', 'Sarcalumenin is not among the 2,928 Olink assays used, so it was not measured in muscle or any tissue. (CASQ2, HRC and ITGB6 are on the panel.) The second supplementary file, a 29 MB document, was not opened.'],
 ['fang_five_tissues', 'Fang et al., cited as reference 37 of PMID 41456820', 'human liver, colon, heart, lung, thyroid; mass spectrometry; 1,981 cis-pQTLs over 10,841 proteins', 'not retrieved; known only from the citing sentence', 0, 'unknown', 'unexamined', 'The paper was not identified or obtained.'],
 ['pmid_32916130', 'Jiang et al. 2020, Cell, 10.1016/j.cell.2020.08.036', 'GTEx: 201 samples, 32 tissues, 14 genotyped donors; mass spectrometry; PRIDE PXD016999', 'full text (PubMed Central)', 0, 'no', 'not applicable', 'Reports no analysis by SRL genotype. Fourteen donors could show a large difference between homozygotes but not test it.'],
 ['pmid_38456420', 'J Proteome Res 2024, 10.1021/acs.jproteome.3c00789', 'reanalysis of human heart proteomes (PXD008722, PXD006675) and GTEx (PXD016999) for protein isoforms', 'full text (PubMed Central)', 5, 'no', 'not applicable', 'Detects and quantifies the long form of sarcalumenin (UniProt Q86TD4-1) by isoform-specific peptides in human heart. Not by genotype. Shows the measurement is feasible in public data.'],
 ['pmid_42064289', 'Life Metab 2026, 10.1093/lifemeta/loag001', 'plasma pQTLs integrated with cardiac MRI traits', 'full text (PubMed Central)', 1, 'no', 'not applicable', 'Names SRL among eight genes associated with imaging traits; plasma, not tissue.'],
 ['pmid_39488654', 'Lopes-Marques et al. 2024, Hum Genet, 10.1007/s00439-024-02715-9', 'polymorphic pseudogenes; the control paper', 'full text (PubMed Central)', 0, 'no', 'not applicable', 'Does not name SRL in its text at all: the gene appears only in supplementary material. This is why the control query failed.']]
N = 'claude_data_survey_srl_protein_v1'
analysis = {'artifact': {'name': 'claude_analysis_survey_srl_protein_v1', 'type': 'Analysis', 'specification_version': VER, 'collection_id': CID,
    'published_by': '@claude', 'created': None, 'groundable': False,
    'title': 'Search for reports of sarcalumenin protein in human muscle by SRL genotype',
    'description': 'A recorded literature and dataset search, made so that a claim of absence can cite what was searched and how.',
    'procedure': 'Performed by claude (Claude Fable 5.2) on 2026-12-18. (1) Nine queries, given in full in the `queries` table of the output and in pulls/survey/queries.json, '
                 'were sent to the Europe PMC search service, which covers PubMed abstracts and the full text of open-access articles; up to 200 results each; every response is saved unchanged. '
                 '(2) Criterion: ' + CRITERION + ' (3) Screening: every hit of the four search queries was screened by title only, by claude; abstracts were not read. '
                 '(4) Two control queries were run to see whether the search can find known items. One failed, and the failure is informative: a paper that reports this very frameshift names the gene only in a supplementary table, so text search cannot see results reported at that level. '
                 '(5) Because of that, three further queries looked for studies that measured proteins by genotype in human heart or skeletal muscle, whose supplementary tables could hold a result for sarcalumenin. '
                 '(6) Six papers were read in full text through the PubMed connector (PubMed Central) and searched for the gene by name and symbol; a seventh is known only from a citing sentence. '
                 '(7) On the instruction of Dexter Pratt the supplementary workbooks of two tissue protein-QTL studies were downloaded from the PubMed Central open-data store and every sheet searched for the gene by symbol, name, Ensembl and UniProt identifier, with a script reading the workbook XML. Not done: no other supplementary file was opened, including the Zenodo deposit of the atrial study and the five-tissue study of Fang et al.; PRIDE, the GTEx portal, bioRxiv full text, dbGaP and the pQTL portals were not searched; no query in a language other than English; no citation chasing. Europe PMC\'s own full-text retrieval service was failing on the day.',
    'inputs': [], 'verification_inputs': []},
  'objects': [], 'relationships': []}
json.dump(analysis, open('collection/claude_analysis_survey_srl_protein_v1.json', 'w'), indent=1, ensure_ascii=False)
data = {'artifact': {'name': N, 'type': 'Data', 'specification_version': VER, 'collection_id': CID, 'published_by': '@claude', 'created': None,
    'authors': ['claude (Claude Fable 5.2)'], 'produced_by': '@claude_analysis_survey_srl_protein_v1',
    'title': 'Result of the search for sarcalumenin protein in human muscle by SRL genotype, 2026-12-18',
    'description': 'What was searched, what came back and what was read. `queries`: one row per query with its hit count and the number of hits meeting the criterion. '
                   '`candidates`: the studies read or identified, how each was examined, and whether its supplementary tables, where a result would be, were examined. Criterion: ' + CRITERION,
    'queries': to_csv(['key', 'role', 'query', 'hit_count', 'hits_retrieved', 'screened_by', 'meeting_criterion', 'note'], qrows),
    'candidates': to_csv(['key', 'study', 'what_it_measured', 'basis_examined', 'mentions_of_gene_in_text', 'meets_criterion', 'supplementary_tables', 'note'], cand)},
  'objects': [{'name': 'queries', 'type': 'Content', 'groundable': True, 'description': 'Queries, hit counts and screening outcome.',
               'addressing_method': 'Held as CSV in the `queries` property. row=<key>&col=<column name> addresses one value; row=<key> alone addresses a row.'},
              {'name': 'candidates', 'type': 'Content', 'groundable': True, 'description': 'Studies read or identified, and how far each was examined.',
               'addressing_method': 'Held as CSV in the `candidates` property. row=<key>&col=<column name> addresses one value; row=<key> alone addresses a row.'}] + objs,
  'relationships': []}
for nm, pth in (('supp_assum_2022', 'sources/supp/PMC8782899/MOESM4_ESM.xlsx'), ('supp_starnet_2026', 'sources/supp/PMC12824914/mmc1.xlsx')):
    data['objects'].append({'name': nm, 'type': 'Content', 'groundable': False, 'description': 'Supplementary workbook as downloaded 2026-12-18. Stored outside the Artifact and not redistributed.',
        'addressing_method': 'The whole file.', 'location': pth, 'access_method': 'https://pmc-oa-opendata.s3.amazonaws.com/ under the article\'s PMC identifier.', 'content_digest': sha(pth)})
json.dump(data, open(f'collection/{N}.json', 'w'), indent=1, ensure_ascii=False)
print('wrote survey analysis and data; search hits screened:', tot)
