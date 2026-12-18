#!/usr/bin/env python3
"""The conjecture page as a publication, and the Argument extracted from it.
Claude (Fable 5.2), 2026-12-18.   python3 scripts/build_conjecture.py
Quoted passages are located in the saved page text by their opening words and
taken to the end of the sentence, so each citation is exact."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CID, VER = 'sal-e2e-sarcalumenin-2026', 'SAL-0.1'
raw = open('sources/conjecture/281.txt').read()
i = raw.index('A common human frameshift may reduce'); j = raw.index('Potential follow-ups')
k = raw.index('References', j); m = raw.index('Data GENCODE SRL transcripts', k) if 'Data GENCODE SRL transcripts' in raw[k:] else len(raw)
text = re.sub(r'[ \t]+', ' ', raw[i:m]).strip()
PUB = 'claude_pub_conjecture_281_v1'

def q(start, end=None):
    a = text.index(start)
    if end: b = text.index(end, a) + len(end)
    else:
        mm = re.search(r'\.(?= |\n|$)', text[a + len(start):]); b = a + len(start) + mm.end()
    s = text[a:b]
    assert text.count(s) >= 1 and '"' not in s, s
    n = text.count(s)
    return f'@{PUB}.text#text_span.quote="{s}"' + ('&nth=1' if n > 1 else '')

pub = {'artifact': {'name': PUB, 'type': 'ScientificPublication', 'specification_version': VER, 'collection_id': CID,
    'published_by': '@claude', 'created': None,
    'title': 'A common human frameshift may reduce and shorten the long form of the muscle protein sarcalumenin',
    'description': 'Conjecture 281, Claude Conjectures, catalog I "Genome Gazing", chapter VIII. https://conjectures.claude.com/genome-gazing/281. Not peer reviewed.',
    'authors': ["Anthropic molecular biology team and Claude agents (no individual authors named on the page)"],
    'import_method': 'Page fetched by claude on 2026-12-18 with curl from https://conjectures.claude.com/genome-gazing/281; HTML reduced to text '
                     '(tags, scripts and figures removed, whitespace collapsed). `text` runs from the title through the reference list; the '
                     'site navigation and the closing data-link list are left out. The page says its text and figures are AI-generated and '
                     'revised by Anthropic scientists. The page keeps earlier versions; no version label was visible in the text obtained.',
    'text': text},
  'objects': [{'name': 'text_span', 'type': 'Content', 'groundable': True,
    'description': 'The conjecture page text: significance, summary, supporting evidence with limitations, follow-ups, references.',
    'addressing_method': 'quote="<exact passage>" followed by &nth=N for a repeated passage, counting from 1.',
    'location': 'https://conjectures.claude.com/genome-gazing/281', 'access_method': 'Open web page.'}],
  'relationships': []}
json.dump(pub, open(f'collection/{PUB}.json', 'w'), indent=1, ensure_ascii=False)

O, R = [], []
def claim(n, st, sc): O.append({'name': n, 'type': 'Claim', 'statement': st, 'scope': sc})
def ground(n, c, cit, rat, crit=None):
    o = {'name': n, 'type': 'Ground', 'citation': cit, 'rationale': rat}
    if crit: o['criterion'] = crit
    O.append(o); R.append({'rel': 'grounded_by', 'source': c, 'target': n})
def assume(n, c, rat): O.append({'name': n, 'type': 'Assumption', 'rationale': rat}); R.append({'rel': 'assumes', 'source': c, 'target': n})
def dep(a, b): R.append({'rel': 'depends_on', 'source': a, 'target': b})

claim('C0', 'People with two copies of the common SRL reference allele may produce less long-form sarcalumenin in heart and skeletal muscle, and most of that protein would be a shortened version.',
      'Humans homozygous for the reference allele at rs58255304; heart and skeletal muscle. Stated as a conjecture: mRNA evidence is direct, protein evidence in tissue is not reported.')
claim('C1', 'The human reference allele of SRL is frameshifted in the exon unique to the long form, and a natural one-base deletion (rs58255304) restores the reading frame; the deletion allele appears ancestral.',
      'GRCh38; GENCODE 44 transcript models; comparison with 126 nonhuman primate species, mouse and rabbit.')
claim('C2', 'The frameshifted reference allele is common: 22.8% of gnomAD genomes carry two copies, with wide variation by genetic ancestry.',
      'gnomAD v4.1.1 genomes (75,984 participants) and exomes; percentages reflect each dataset\'s ancestry mix.')
claim('C3', 'The reference allele yields less long-form mRNA than the deletion allele in heart and skeletal muscle.',
      'Human left ventricle and skeletal muscle RNA-seq; 58 heterozygotes from four public datasets; GTEx.')
claim('C4', 'Most long-form mRNA from the reference allele is spliced at an upstream 5\' splice site, which bypasses the frameshift and encodes a shortened, 857-residue protein; this gain does not offset the loss.',
      'Adult human heart and skeletal muscle; long-read and short-read RNA-seq.')
claim('C5', 'The reference allele is associated with lower plasma levels of a long-form sarcalumenin peptide.',
      'Plasma mass spectrometry, two cohorts (1,187 and 303 participants); association at the linked marker rs9924822.')
for c in ('C1', 'C2', 'C3', 'C4', 'C5'): dep('C0', c)

ground('G1', 'C1', q('Computational translation of the reference allele with the full exon therefore reached'),
       'Translating the reference sequence along the annotated exon boundaries ends early, which is what a frameshift in this exon predicts.')
ground('G2', 'C1', q('By contrast, the deletion allele (rs58255304), which lacks one of five consecutive guanines'),
       'Removing the one base restores the full 932-residue reading frame.')
ground('G3', 'C1', q('This allele appears to be ancestral, because it has the same number of bases'),
       'Spacing in other primates and frame in mouse and rabbit match the deletion allele.')
ground('G4', 'C2', q('In genomes from the gnomAD database, the reference allele had a frequency of about 45%'),
       'Gives the allele frequency and the count of reference homozygotes among genotyped participants.')
ground('G5', 'C2', q('The proportion of reference homozygotes varied widely with genetic ancestry'),
       'Gives the range across ancestry groups and agreement with Hardy-Weinberg expectation.')
ground('G6', 'C3', q('Across 58 heterozygotes, the reference allele gave only 0.39 times as many reads'),
       'Within heterozygotes both alleles share one cellular environment, so the read ratio isolates the allele\'s effect.',
       'Control exons shared with the short form show ratios near 1 (1.04-1.08); a similar ratio at the long-form exon would have been inconsistent with the Claim.')
ground('G7', 'C4', q('In long-read RNA-seq of adult heart and skeletal muscle, 695 of 759 long-form mRNAs'),
       'Counts the long-form molecules from the reference allele that encode the shortened version.')
ground('G8', 'C4', q('Conversely, the reference allele gave more mRNA spliced at the upstream site'),
       'More upstream-site reads from the reference allele than from the deletion allele: a gain that decay alone does not explain.')
ground('G9', 'C4', q('This gain did not offset the loss, however'),
       'In-frame long-form mRNA as a share of SRL mRNA is lower in reference homozygotes than in deletion homozygotes.')
ground('G10', 'C5', q('In published mass spectrometry data from plasma, the level of a long-form peptide was 0.47 standard deviations lower'),
       'A peptide of the long form is lower per copy of the reference allele of the linked marker, replicated in a second cohort.')
assume('A2', 'C0', 'Premise: a predicted reading frame predicts the protein made. The authors state the limit themselves: "A predicted frameshift does not establish protein loss, because cells could restore the frame." The page states no result for protein in tissue. Its methods for the fourth evidence section do list tissue data: peptides specific to the full exon compared among ungenotyped donors (44 muscle samples, 12 ventricles), and associations with total sarcalumenin in 75 atria assessed at a 5% false discovery rate. What these showed is not stated in the text.')
assume('A3', 'C3', 'Premise: the frameshift, and not another variant, is responsible for the mRNA difference. The authors state the limit themselves: a tightly linked missense marker (rs9924822) could itself partly explain the decrease, the two variants have nearly identical splicing associations, and whether the frameshift alters splicing is unresolved. (Their "13-20 tightly linked variants" caveat is made about the plasma and cardiac associations, not about this.)')
assume('A4', 'C5', 'Premise: plasma levels of a sarcalumenin peptide reflect its level in muscle. Not argued on the page. The authors note that larger affinity-assay studies found more plasma sarcalumenin, not less, with partly linked alleles, and that any of 13-20 tightly linked variants could underlie the association. The peptide measured (residues 54-74) lies upstream of both splice sites, so it cannot tell the full long form from the shortened one.')

arg = {'artifact': {'name': 'claude_arg_conjecture_281_v1', 'type': 'Argument', 'specification_version': VER, 'collection_id': CID,
    'published_by': '@claude', 'created': None,
    'title': 'The case that a common SRL frameshift reduces and shortens long-form sarcalumenin (extracted)',
    'authors': pub['artifact']['authors'], 'extracted_from': f'@{PUB}', 'primary_claim': 'C0',
    'purpose': 'To put forward, for experimental test, that a common frameshift alters a gene\'s mix of proteins without inactivating the gene. The authors offer it as a conjecture, not a finding.',
    'verdict': 'The authors hold the claim worth testing experimentally: reference homozygotes "may thus produce less long-form sarcalumenin in heart and skeletal muscle, and most of this protein would be shortened". They do not claim it is established.',
    'rationale': 'The reference allele is frameshifted and common; it yields less long-form mRNA and mostly a frame-restoring shorter transcript; and a long-form peptide is lower in plasma. Limits the authors state: protein loss is predicted, not measured in tissue; linked variants are not excluded; affinity assays disagree in direction.',
    'extraction_method': 'Extracted by claude (Claude Fable 5.2) from the whole page text. The division into C1-C5 follows the page\'s four evidence sections; The sentence that the deficit "could underlie" the QRS association is a consequence drawn from the primary Claim, which an Argument cannot hold beside it (ARG-4); it is extracted separately as claude_arg_conjecture_281_cardiac_v1. The Assumptions A2-A4 render limitations the authors state themselves; their wording as premises is the extractor\'s. Revised 2026-12-18 after review by Codex: the first version missed that the page\'s methods list tissue peptide data and atrial association results (now in A2), and attached the "13-20 linked variants" caveat to the mRNA Claim, where the page\'s own caveat is the missense marker (A3). The follow-up proposals (calcium pump under load; guanine runs and splice choice) were left out (partial extraction).'},
  'objects': O, 'relationships': R}
json.dump(arg, open('collection/claude_arg_conjecture_281_v1.json', 'w'), indent=1, ensure_ascii=False)
print('wrote conjecture pub and argument;', len(text), 'chars;', sum(o['type'] == 'Ground' for o in O), 'grounds')

# ---- the cardiac consequence, a second Argument extracted from the same page (ARG-4 forbids it in the first)
main = arg
O, R = [], []
claim('C0', 'The deficit of long-form sarcalumenin could underlie the allele\'s association with a slightly shorter QRS duration.',
      'European-ancestry GWAS of QRS duration; stated by the authors as a possibility ("could").')
claim('C1', 'The reference allele is associated with a slightly shorter QRS duration, and that association shares a causal variant with use of the long-form exon in left ventricle.',
      'European-ancestry GWAS of QRS duration; GTEx left ventricle.')
dep('C0', 'C1')
ground('G1', 'C1', q('This interval was 0.21 ms shorter per copy of the reference allele'),
       'The frameshift site is a lead variant for QRS duration, with a small per-allele effect.')
ground('G2', 'C1', q('For QRS duration and exon use in left ventricle, the probability of a shared causal variant was 0.996'),
       'Colocalisation of the QRS signal with the quantitative trait locus for use of the long-form exon.')
ground('G3', 'C0', '@claude_arg_conjecture_281_v1.C0', 'The deficit whose consequence is proposed is the primary Claim of the page\'s main argument, taken with its scope and basis.')
assume('A1', 'C0', 'Premise: a change in long-form sarcalumenin could affect the heart, because mice lacking sarcalumenin have impaired calcium transients in cardiomyocytes. The authors take this from Yoshida et al. 2005 (their reference 5), a study of mice lacking the whole gene, not the long form alone.')
assume('A2', 'C0', 'Premise: the frameshift, and not another variant, is responsible. The authors state that any of 13-20 tightly linked variants could underlie these associations.')
arg2 = {'artifact': dict(main['artifact'], name='claude_arg_conjecture_281_cardiac_v1',
    title='The proposed cardiac consequence of the long-form deficit (extracted)',
    purpose='To propose a physiological consequence of the long-form deficit. Offered by the authors as a possibility.',
    verdict='The authors say only that the deficit "could underlie" the association with a slightly shorter QRS duration.',
    rationale='The frameshift site is a lead variant for QRS duration and the signal colocalises with long-form exon use; mice lacking sarcalumenin have impaired calcium transients. The authors state that linked variants are not excluded.',
    extraction_method='Extracted by claude (Claude Fable 5.2) from the significance statement and the fourth evidence section of the page. Separated from claude_arg_conjecture_281_v1 because its primary Claim rests on that Argument\'s primary Claim. The associations with heart rate and hypertrophic cardiomyopathy that the page lists, and the follow-up proposals, were left out (partial extraction).'),
  'objects': O, 'relationships': R}
json.dump(arg2, open('collection/claude_arg_conjecture_281_cardiac_v1.json', 'w'), indent=1, ensure_ascii=False)
