#!/usr/bin/env python3
"""Build the imported Data Artifacts from the saved responses in pulls/.

Claude (Fable 5.2, thesis session), 2026-12-18. Run from the test folder:
    python3 scripts/build_data.py
Each Artifact holds the values as CSV text in a property, and a Content
Object that pins the response it was read from by `content_digest` (ATTR-10).
"""
import csv, glob, hashlib, io, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CID, VER = 'sal-e2e-sarcalumenin-2026', 'SAL-0.1'
FS = '16_4206754_TC_T'
OT = 'https://api.platform.opentargets.org/api/v4/graphql'


def sha(path):
    return 'sha256:' + hashlib.sha256(open(path, 'rb').read()).hexdigest()


def to_csv(header, rows):
    b = io.StringIO()
    w = csv.writer(b, lineterminator='\n')
    w.writerow(header)
    w.writerows(rows)
    return b.getvalue()


def raw(name, path, desc, how):
    return {'name': name, 'type': 'Content', 'groundable': False,
            'description': desc + ' Stored outside the Artifact; not offered as evidence in this form.',
            'addressing_method': 'The whole file. No addressing within it is defined.',
            'location': path, 'access_method': how, 'content_digest': sha(path)}


def table(name, prop, desc, key):
    return {'name': name, 'type': 'Content', 'groundable': True, 'description': desc,
            'addressing_method': f'Held as CSV in the `{prop}` property. row=<{key}>&col=<column name> addresses one value; '
                                 f'row=<{key}> alone addresses a row; col=<column name> alone addresses a column.'}


def write(name, typ, props, objects):
    art = {'name': name, 'type': typ, 'specification_version': VER, 'collection_id': CID,
           'published_by': '@claude', 'created': None}
    art.update(props)
    json.dump({'artifact': art, 'objects': objects, 'relationships': []},
              open(f'collection/{name}.json', 'w'), indent=1, ensure_ascii=False)
    print('wrote', name)


def p(m, e):
    return '' if m is None else f'{m:.3g}e{e}'


# ---- gnomAD
g = json.load(open('pulls/gnomad_rs58255304.json'))['data']['variant']
rows = []
for ds in ('genome', 'exome'):
    d = g[ds]
    rows.append([f'{ds}_all', ds, 'all', d['ac'], d['an'], d['homozygote_count']])
    for q in d['populations']:
        if q['id'].isalpha() and q['id'].islower() and q['an']:
            rows.append([f'{ds}_{q["id"]}', ds, q['id'], q['ac'], q['an'], q['homozygote_count']])
write('claude_data_gnomad_rs58255304_v1', 'Data', {
    'title': 'gnomAD v4 genotype counts at rs58255304 (chr16:4206754 TC>T), the SRL long-form exon frameshift site',
    'description': 'Allele counts by dataset and genetic-ancestry group. The counted (alternate) allele is the one-base deletion, T; '
                   'the reference allele, TC, is the frameshifted one. `ac` = deletion allele count, `an` = alleles genotyped, '
                   '`hom_alt` = participants homozygous for the deletion.',
    'authors': ['Genome Aggregation Database (gnomAD) Consortium'],
    'import_method': 'Query pulls/gnomad_variant.graphql sent to https://gnomad.broadinstitute.org/api with variantId 16-4206754-TC-T, '
                     'dataset gnomad_r4, on 2026-12-18 by claude. The response is stored unchanged at pulls/gnomad_rs58255304.json. '
                     'Rows are the `genome` and `exome` blocks: the total and each ancestry group with a non-zero allele number; '
                     'the sex-specific rows and the HGDP and 1000 Genomes sub-population rows were left out. No value was altered.',
    'counts': to_csv(['key', 'dataset', 'group', 'ac', 'an', 'hom_alt'], rows)},
    [table('counts', 'counts', 'Deletion-allele counts by dataset and ancestry group.', 'key'),
     raw('response', 'pulls/gnomad_rs58255304.json', 'The API response as received.',
         'POST the query in pulls/gnomad_variant.graphql to https://gnomad.broadinstitute.org/api')])

# ---- Open Targets: every fine-mapped signal containing the variant
v = json.load(open('pulls/ot_rs58255304_credsets.json'))['data']
rel = v['meta']['dataVersion']
rows = []
for r in v['variant']['credibleSets']['rows']:
    s = r['study'] or {}
    l = (r['locus']['rows'] or [{}])[0]
    rows.append([r['studyLocusId'], r['studyType'], r['studyId'], s.get('traitFromSource', ''),
                 (s.get('biosample') or {}).get('biosampleName', ''), (s.get('target') or {}).get('approvedSymbol', ''),
                 s.get('projectId', ''), s.get('pubmedId') or '', s.get('nSamples') or '',
                 r['variant']['id'], (r['variant']['rsIds'] or [''])[0], p(r['pValueMantissa'], r['pValueExponent']),
                 r['beta'] if r['beta'] is not None else '', r['finemappingMethod'] or '',
                 f"{l.get('posteriorProbability'):.4f}" if l.get('posteriorProbability') is not None else ''])
rows.sort(key=lambda x: (x[1], x[3], x[4]))
write('claude_data_ot_signals_rs58255304_v1', 'Data', {
    'title': f'Open Targets Platform {rel["year"]}.{rel["month"]}: every fine-mapped signal whose credible set contains rs58255304',
    'description': 'One row per credible set (GWAS, eQTL, sQTL, transcript-usage QTL, pQTL) that includes the variant 16_4206754_TC_T. '
                   '`lead_p` and `lead_beta` are those of the set\'s lead variant; Open Targets reports beta for the alternate allele, '
                   'which for a lead of 16_4206754_TC_T is the deletion. `pip_rs58255304` is the posterior probability that Open '
                   'Targets\' fine-mapping gives the frameshift site in that set.',
    'authors': ['Open Targets Platform', 'GTEx Consortium (v10 QTLs)', 'FUSION study (QTLs)',
                'Authors of the GWAS named by `pubmed_id` in each row'],
    'import_method': f'Query pulls/ot_variant_credsets.graphql sent to {OT} with id 16_4206754_TC_T on 2026-12-18 by claude '
                     f'(data release {rel["year"]}.{rel["month"]}). Response stored unchanged at pulls/ot_rs58255304_credsets.json. '
                     'All 60 rows returned are kept. P values are written mantissa-e-exponent to three significant figures; '
                     'posterior probabilities to four decimals; nothing else was altered.',
    'signals': to_csv(['study_locus_id', 'study_type', 'study_id', 'trait', 'tissue', 'gene', 'project', 'pubmed_id', 'n',
                       'lead_variant', 'lead_rsid', 'lead_p', 'lead_beta', 'finemapping_method', 'pip_rs58255304'], rows)},
    [table('signals', 'signals', 'Credible sets containing the variant, one per row.', 'study_locus_id'),
     raw('response', 'pulls/ot_rs58255304_credsets.json', 'The API response as received.',
         f'POST the query in pulls/ot_variant_credsets.graphql with variables {{"id": "{FS}"}} to {OT}')])

# ---- Open Targets: twelve credible sets in full, and their colocalisations
members, coloc, sets, objs = [], [], [], []
for f in sorted(glob.glob('pulls/ot_credset_detail_[0-9]*.json')):
    for r in json.load(open(f))['data']['credibleSets']['rows']:
        s = r['study']
        sid = r['studyLocusId']
        sets.append([sid, r['studyType'], s['traitFromSource'], (s.get('biosample') or {}).get('biosampleName', ''),
                     r['variant']['id'], r['finemappingMethod'], r['locus']['count'], r['colocalisation']['count'],
                     ';'.join(f"{x['target']['approvedSymbol']}={x['score']:.2f}" for x in r['l2GPredictions']['rows'])])
        for x in r['locus']['rows']:
            members.append([f'{sid}:{x["variant"]["id"]}', sid, x['variant']['id'], (x['variant']['rsIds'] or [''])[0],
                            f"{x['posteriorProbability']:.4f}", x['is95CredibleSet'], p(x['pValueMantissa'], x['pValueExponent']),
                            x['beta'] if x['beta'] is not None else '',
                            f"{x['r2Overall']:.3f}" if x['r2Overall'] is not None else '',
                            (x['variant']['mostSevereConsequence'] or {}).get('label', '')])
        for c in r['colocalisation']['rows']:
            o = c['otherStudyLocus'] or {}
            os_ = o.get('study') or {}
            coloc.append([f'{sid}:{o.get("studyLocusId")}', sid, o.get('studyLocusId', ''), o.get('studyType', ''),
                          os_.get('traitFromSource', ''), (os_.get('biosample') or {}).get('biosampleName', ''),
                          (o.get('variant') or {}).get('id', ''), c['colocalisationMethod'], f"{c['h4']:.4f}", f"{c['h3']:.4f}",
                          f"{c['clpp']:.4f}", c['numberColocalisingVariants'],
                          c['betaRatioSignAverage'] if c['betaRatioSignAverage'] is not None else ''])
        objs.append(raw(f'response_{os.path.basename(f)[-7:-5]}', f, f'API response for credible set {sid}.',
                        f'POST the query in pulls/ot_credset_detail.graphql with variables {{"ids": ["{sid}"]}} to {OT}'))
write('claude_data_ot_credible_sets_srl_v1', 'Data', {
    'title': f'Open Targets Platform {rel["year"]}.{rel["month"]}: twelve credible sets at SRL in full, with their colocalisations',
    'description': 'The six GWAS credible sets and one plasma pQTL set that contain rs58255304, and five GTEx v10 QTL sets for the '
                   'long-form exon of SRL in skeletal muscle and left ventricle. `sets` lists them; `members` gives every variant '
                   'of each set with its posterior probability; `colocalisations` gives each set\'s colocalisation results '
                   '(h4 = posterior probability of one shared causal variant).',
    'authors': ['Open Targets Platform', 'GTEx Consortium (v10 QTLs)', 'Authors of the GWAS in each set'],
    'import_method': f'Query pulls/ot_credset_detail.graphql sent to {OT} once per credible set on 2026-12-18 by claude, with page '
                     'sizes of 100 for set members and 100 for colocalisations. Twelve responses stored unchanged as '
                     'pulls/ot_credset_detail_NN.json; the identifiers queried are in pulls/ot_credset_detail.vars.json. '
                     'Which sets: every set of type gwas or pqtl in the signals table, plus five QTL sets chosen by claude for the '
                     'long-form exon. A set with more than 100 colocalisations would be cut off; the `sets` table gives the full '
                     'count for comparison. Numbers are rounded to four decimals.',
    'sets': to_csv(['study_locus_id', 'study_type', 'trait', 'tissue', 'lead_variant', 'finemapping_method', 'n_variants',
                    'n_colocalisations', 'locus_to_gene'], sets),
    'members': to_csv(['key', 'study_locus_id', 'variant', 'rsid', 'pip', 'in_95_set', 'p', 'beta', 'r2_with_lead', 'consequence'],
                      members),
    'colocalisations': to_csv(['key', 'study_locus_id', 'other_study_locus_id', 'other_type', 'other_trait', 'other_tissue',
                               'other_lead', 'method', 'h4', 'h3', 'clpp', 'n_coloc_variants', 'beta_sign'], coloc)},
    [table('sets', 'sets', 'The twelve credible sets.', 'study_locus_id'),
     table('members', 'members', 'Variants of each set with posterior probability.', 'key'),
     table('colocalisations', 'colocalisations', 'Colocalisation of each set with other sets.', 'key')] + objs)

# ---- Open Targets: the gene
t = json.load(open('pulls/ot_target_srl.json'))['data']['target']
ph = sorted({m['modelPhenotypeLabel'] for m in t['mousePhenotypes']})
con = [[c['constraintType'], c['oe'], c['oeLower'], c['oeUpper']] for c in t['geneticConstraint']]
write('claude_data_ot_target_srl_v1', 'Data', {
    'title': f'Open Targets Platform {rel["year"]}.{rel["month"]}: mouse phenotypes and constraint for SRL (ENSG00000185739)',
    'description': 'Phenotypes recorded for mouse models of Srl, and gnomAD constraint (observed/expected) for the human gene, as '
                   'Open Targets aggregates them. The gene record lists 89 QTL credible sets and no plasma pQTL set for SRL.',
    'authors': ['Open Targets Platform', 'Mouse Genome Informatics / IMPC (phenotypes)', 'gnomAD (constraint)'],
    'import_method': f'Query pulls/ot_target_srl.graphql sent to {OT} with id ENSG00000185739 on 2026-12-18 by claude. Response '
                     'stored unchanged at pulls/ot_target_srl.json. Phenotype labels are de-duplicated; constraint rows as returned.',
    'mouse_phenotypes': to_csv(['phenotype'], [[x] for x in ph]),
    'constraint': to_csv(['type', 'oe', 'oe_lower', 'oe_upper'], con)},
    [table('mouse_phenotypes', 'mouse_phenotypes', 'Distinct mouse phenotype labels.', 'phenotype'),
     table('constraint', 'constraint', 'Observed/expected variant counts by class.', 'type'),
     raw('response', 'pulls/ot_target_srl.json', 'The API response as received.',
         f'POST the query in pulls/ot_target_srl.graphql with variables {{"id": "ENSG00000185739"}} to {OT}')])
