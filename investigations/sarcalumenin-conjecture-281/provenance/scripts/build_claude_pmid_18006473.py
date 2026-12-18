#!/usr/bin/env python3
"""Publication and extracted Argument for PMID 18006473 (Shimura et al. 2008), read in full.
Written by claude (Claude Fable 5.2), 2026-12-18. It replaces the abstract-only version by opus;
the Artifact names are kept (opus_*) so that citations of them still resolve, and published_by
is still @opus for the same reason -- the extraction_method says who did what.
`text` holds the PubMed abstract and short quoted passages only, never the article.
Run from the test folder: python3 scripts/build_claude_pmid_18006473.py
Needs sources/papers/18006473.txt (pdftotext of the publisher's PDF, supplied by Dexter Pratt)."""
import json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PUB, ARG = 'opus_pub_pmid_18006473_v1', 'opus_arg_pmid_18006473_v1'
old = json.load(open(f'collection/{PUB}.json'))
ABSTRACT = old['artifact']['text'].split('\n\n[Passages')[0]
AUTH = old['artifact']['authors']
BASE = {'specification_version': 'SAL-0.1', 'collection_id': 'sal-e2e-sarcalumenin-2026', 'published_by': '@opus', 'created': None}

src = open('sources/papers/18006473.txt', encoding='utf-8').read()
REPAIRS = [('þ', '+'), ('ﬁ', 'fi'), ('ﬂ', 'fl'), ('¼', '='), ('P , 0.05', 'P < 0.05'), ('nmol/ mg', 'nmol/mg'), ('\x18', '~'), ('mean + SEM', 'mean ± SEM')]
norm = ' '.join(src.split())
for a, b in REPAIRS: norm = norm.replace(a, b)
norm = re.sub(r'(\d) \+ (\d)', r'\1 ± \2', norm)          # the PDF text layer renders the plus-minus sign as a plus
norm = norm.replace('0.01 mmol/L', '0.01 µmol/L')          # the text layer drops the micro sign (checked on the page image by the opus reader)

E = {  # key: passage, exactly as it stands in the repaired text layer
 'line':     'from the same genetic backgrounds were used in the present study.',
 'cdna':     'The full-length mouse SAR cDNA was inserted at the BamHI and EcoRV sites of pcDNA-3.1(+)',
 'tripl':    'Whole cell lysates were subjected to SDS–PAGE and immunoblot analysis. Assays were performed in triplicate.',
 'death':    '4 weeks after TAC, 50% of SAR-KO mice died, whereas only ~20% of WT',
 'grad':     'the pressure gradient between the ascending and descending aortas was similar in survivors of both mutant and control groups',
 'fs':       'was decreased by 30% after TAC, when compared with sham-operated SAR-KO mice (Figure 3A), whereas WT mice showed only 12% decrease',
 'dpdt':     'was decreased by 50% after TAC (Figure 3C), though it was decreased by only 14% in WT mice',
 'table2':   'Data are mean ± SEM. *P < 0.05 vs. sham, †P < 0.05 vs. WT.',
 'basal':    'protein, but not mRNA, was significantly downregulated in the ventricular muscles of SAR-KO mice at basal level',
 'further':  'The expression level of SERCA2 protein was further decreased in the ventricular muscles of SAR-KO after TAC, but it remained unchanged in those of WT after TAC',
 'vmax':     'was significantly lower by 46% in ventricular muscles of SAR-KO (14.1 ± 1.4 nmol/mg/min) than that in those of WT before TAC (20.7 ± 1.4 nmol/mg/min)',
 'vmaxtac':  'TAC (9.5 ± 1.8 nmol/mg/min)',
 'coiphek':  'demonstrated that SAR and SERCA2a were physically bound to each other',
 'coiplv':   'SAR could be co-immunoprecipitated with an anti-SERCA2a antibody, but not with control mouse IgG in LV tissues',
 'noendo':   'Sarcalumenin was not expressed endogenously in HEK-293T cells.',
 'k05':      'in the presence of SAR was lower (K0.5 = 0.13 ± 0.01 µmol/L) than that in the absence of SAR (K0.5 = 0.21 ± 0.01 µmol/L)',
 'vmaxhek':  'remained unchanged by SAR-co-expression (Vmax = 45.0 ± 1.1 vs. 43.2 ± 1.2 nmol/mg/min)',
 'half':     'The half-life of SERCA2a protein was 2.8 ± 0.3 days in the absence of SAR co-expression, whereas it increased to 4.6 ± 0.4 days in the presence of SAR co-expression',
 'initial':  'The initial amount of SERCA2a protein expression was not altered by SAR co-expression.',
 'critical': 'studies have demonstrated that SERCA2a activity is a critical determinant for adapting to biomechanical stresses.',
 'likely':   'decreased SERCA2a activity was most likely responsible for progressive cardiac dysfunction in SAR-KO mice',
 'concl':    'SAR functionally interacts with SERCA2a to stabilize SERCA2a protein and modulates the apparent Ca2+ affinity as well as the Ca2+ transport activity of SERCA2a',
}
for k, v in E.items(): assert norm.count(v) >= 1, ('not in source', k)
text = ABSTRACT + '\n\n[Passages quoted from the body of the article. Each line below is one passage; the article itself is not reproduced.]\n\n' + '\n\n'.join(E.values())
for k, v in E.items(): assert text.count(v) == 1, ('not unique', k)
nwords = sum(len(v.split()) for v in E.values())

pub = {'artifact': dict(name=PUB, type='ScientificPublication', **BASE, title=old['artifact']['title'], authors=AUTH,
         description=old['artifact']['description'], label=old['artifact']['label'],
         import_method='The article was read in full from the publisher\'s PDF, obtained by Dexter Pratt under the University of California San Diego subscription and read on 2026-12-18. '
            'It is not open access, so `text` does not hold it. `text` holds (1) the structured abstract as PubMed returned it (PubMed connector, PMID 18006473) and (2) '
            f'{len(E)} short passages quoted from the body, {nwords} words in all, each on its own line. The passages are taken from the PDF text layer with these repairs: '
            'line breaks removed; the glyphs for +, =, < and the fi/fl ligatures restored; the plus-minus sign restored where the text layer gives a plus between two numbers; '
            'the micro sign restored in the two K0.5 values; the tilde restored before "20%". Superscript reference numbers are left out of the passages. Tables and figures are not held; where a Ground rests on '
            'Table 2 it quotes the table\'s footnote and gives the values in its rationale. The online supplement (antibodies) was not obtained.',
         text=text),
       'objects': [{'name': 'text_span', 'type': 'Content', 'groundable': True, 'label': 'Quoted passages: the abstract and short passages of the body',
                    'addressing_method': 'quote="<exact passage>", with &nth=N for a repeated passage, counting from 1',
                    'location': 'https://doi.org/10.1093/cvr/cvm019',
                    'access_method': 'Abstract at PubMed, https://pubmed.ncbi.nlm.nih.gov/18006473/ ; full article from the publisher (Cardiovascular Research, Oxford University Press) at the DOI, by subscription.'}],
       'relationships': []}
json.dump(pub, open(f'collection/{PUB}.json', 'w'), indent=1, ensure_ascii=False)

objs, rels, n = [], [], {'G': 0, 'A': 0}
def claim(name, label, statement, scope, deps=()):
    objs.append({'name': name, 'type': 'Claim', 'label': label, 'statement': statement, 'scope': scope})
    rels.extend({'rel': 'depends_on', 'source': name, 'target': d} for d in deps)
def q(key): return f'@{PUB}.text#text_span.quote="{E[key] if key in E else key}"'
def ground(c, key, rationale, criterion=None):
    n['G'] += 1; g = {'name': f"G{n['G']}", 'type': 'Ground', 'citation': q(key), 'rationale': rationale}
    if criterion: g['criterion'] = criterion
    objs.append(g); rels.append({'rel': 'grounded_by', 'source': c, 'target': g['name']})
def assume(c, rationale):
    n['A'] += 1; objs.append({'name': f"A{n['A']}", 'type': 'Assumption', 'rationale': rationale}); rels.append({'rel': 'assumes', 'source': c, 'target': f"A{n['A']}"})
assert text.count('the SAR-SERCA2a interaction plays an essential role in preserving cardiac function under biomechanical stresses such as pressure overload') == 1

MICE = 'Mice: sarcalumenin-knockout (SAR-KO) and C57BL/6J wild-type, 20-24 weeks old; '
claim('C0', 'Primary: the SAR-SERCA2a interaction preserves cardiac function under pressure overload',
      'The interaction between sarcalumenin (SAR) and SERCA2a plays an essential role in preserving cardiac function under biomechanical stresses such as pressure overload.',
      'Heart. Evidence: knockout and wild-type mice 4 weeks after transverse aortic constriction (TAC), and HEK-293T cells expressing mouse SAR and human SERCA2a. The authors state no species limit.',
      ['C1', 'C2', 'C9'])
ground('C0', 'the SAR-SERCA2a interaction plays an essential role in preserving cardiac function under biomechanical stresses such as pressure overload', 'The conclusion as the abstract states it; the last sentence of the Discussion says "important" where the abstract says "essential".')
assume('C0', '[Extractor note] Premise: the knockout hearts contain no sarcalumenin of either form. The paper identifies the line only by citing its reference 11 (Yoshida et al. 2005, in this collection as opus_pub_pmid_15569689_v1) and shows no blot of sarcalumenin in knockout tissue. ARG-21: every in-vivo Claim here needs it. No Ground: the authors do not say what in reference 11 they rely on (GRD-7).')
claim('C1', 'SAR interacts with SERCA2a, stabilises it and raises its apparent Ca2+ affinity',
      'Sarcalumenin functionally interacts with SERCA2a: it stabilises SERCA2a protein and modulates the apparent Ca2+ affinity and Ca2+ transport activity of SERCA2a.',
      'Stated for the cardiac sarcoplasmic reticulum. Binding is shown in transfected HEK-293T cells and in mouse left ventricle; affinity and half-life only in HEK-293T cells. Stated by the authors as what the findings "suggest".', ['C4', 'C6', 'C7', 'C8'])
ground('C1', 'concl', 'The authors\' concluding sentence.')
assume('C1', '[Extractor note] Premise: what sarcalumenin does to human SERCA2a in the endoplasmic reticulum of a kidney cell line, at a 1:3 plasmid ratio, it also does to SERCA2a in cardiac sarcoplasmic reticulum. ARG-21: the conclusion about the heart needs it for affinity and half-life; the authors do not discuss it.')
claim('C2', 'Higher mortality after TAC in knockout mice', 'Four weeks after transverse aortic constriction, half of the knockout mice had died against about a fifth of wild-type mice, under a similar pressure load.',
      MICE + '10 knockout and 11 wild-type mice operated; 4 and 8 survivors analysed. No statistical test of survival is reported.')
ground('C2', 'death', 'The mortality figures. Table 1 gives 10 knockout and 11 wild-type mice prepared for TAC and 4 and 8 in the haemodynamic analysis, which is 60% and 27% not analysed; the paper does not reconcile these with 50% and 20%.')
ground('C2', 'grad', 'The pressure gradient across the constriction was similar in survivors (Table 2: 47.4 ± 4.6 against 55.2 ± 4.2 mmHg), so the knockout mice were not loaded more.', 'A larger gradient in knockout survivors would have explained their mortality by a tighter constriction. Measured in survivors only.')
claim('C3', 'Cardiac function falls further after TAC in knockout mice, from a lower baseline',
      'Transverse aortic constriction lowers systolic and diastolic function more in knockout than in wild-type mice (fractional shortening -30% against -12%; dP/dt max -50% against -14%, each relative to sham mice of the same genotype), although the degree of hypertrophy is similar; sham knockout mice already have lower function than sham wild-type mice.',
      MICE + 'echocardiography and haemodynamics in sedated survivors 4 weeks after surgery; n = 6 sham per genotype, 8 wild-type and 4 knockout after TAC.')
ground('C3', 'fs', 'Fractional shortening, normalised to sham of each genotype (Fig. 3A).')
ground('C3', 'dpdt', 'dP/dt max, likewise (Fig. 3C).')
ground('C3', 'table2', 'Table 2, absolute values (the table is not held; values read from it). Sham knockout against sham wild type, marked as different: fractional shortening 31.8 against 35.5%; dP/dt max 6836 against 9391 mmHg/s; tau 7.5 against 6.0 ms. Heart rate 445 ± 10 against 460 ± 7 beats/min, not marked. After TAC: fractional shortening 22.9 against 31.1%; left-ventricular weight 149.0 against 168.8 mg, both raised and not marked as different from each other. No electrocardiogram is reported.')
claim('C4', 'SERCA2 protein is lower in knockout hearts without a change in mRNA, and falls further after TAC',
      'In knockout ventricle SERCA2 protein, but not its mRNA, is lower than in wild type at baseline; after TAC SERCA2 protein falls further in knockout ventricle and is unchanged in wild type.',
      MICE + 'ventricular muscle; immunoblot n = 4-5 per group; mRNA by northern blot at baseline only.')
ground('C4', 'basal', 'Baseline protein and mRNA (Fig. 4A and B). This is the only mRNA measurement in the paper.')
ground('C4', 'further', 'After TAC (Fig. 4C and D).')
claim('C5', 'SR Ca2+ uptake is lower in knockout hearts and falls further after TAC',
      'The maximum velocity of Ca2+ uptake by cardiac sarcoplasmic reticulum vesicles is lower in knockout than in wild-type ventricle before TAC (14.1 against 20.7 nmol/mg/min) and lower again in knockout ventricle after TAC (9.5 nmol/mg/min).',
      MICE + 'SR vesicles from ventricle, pCa 5.5; n = 4 per group.')
ground('C5', 'vmax', 'Baseline values. The text calls the difference 46%; by its own numbers the knockout value is 32% lower than wild type (wild type is 47% higher than knockout).')
ground('C5', 'vmaxtac', 'The knockout value after TAC.')
claim('C6', 'SAR and SERCA2a co-immunoprecipitate', 'Sarcalumenin and SERCA2a are bound to each other: they co-immunoprecipitate from transfected HEK-293T cells and from mouse left ventricle.',
      'HEK-293T cells transfected with full-length mouse SAR cDNA and human SERCA2a cDNA; detergent extracts of wild-type mouse left ventricle. Which form of sarcalumenin the cDNA encodes or the antibody detects is not stated.')
ground('C6', 'coiphek', 'In transfected cells (Fig. 6B).')
ground('C6', 'coiplv', 'With the endogenous proteins in left ventricle (Fig. 6C).', 'Control immunoglobulin brought down no sarcalumenin; a band in the control lane would have made the result uninterpretable.')
ground('C6', 'noendo', 'The cells have no sarcalumenin of their own, so the signal comes from the transfected construct (Fig. 6 legend).')
ground('C6', 'cdna', 'The construct: called full-length; the paper never mentions that the gene has two forms.')
claim('C7', 'SAR raises the apparent Ca2+ affinity of SERCA2a uptake, not its maximum rate',
      'Co-expression of sarcalumenin lowers the Ca2+ concentration for half-maximal uptake by SERCA2a (K0.5 0.13 against 0.21 µmol/L) and leaves the maximum velocity unchanged.',
      'Microsomes of HEK-293T cells expressing human SERCA2a with or without mouse SAR; three independent transfections, assayed in duplicate.')
ground('C7', 'k05', 'The two K0.5 values (Fig. 7B). The authors call the change slight but significant.')
ground('C7', 'vmaxhek', 'Maximum velocity unchanged.')
claim('C8', 'SAR lengthens the half-life of SERCA2a protein', 'With protein synthesis blocked, the half-life of SERCA2a protein is 2.8 days without sarcalumenin and 4.6 days with it.',
      'HEK-293T cells expressing human SERCA2a with or without mouse SAR, cycloheximide from 48 h after transfection; n = 3. The abstract says "significantly"; the body and Fig. 8 give no test.')
ground('C8', 'half', 'The two half-lives (Fig. 8).')
ground('C8', 'initial', 'The starting amount of SERCA2a did not differ, so the difference is in loss, not in expression.')
ground('C8', 'tripl', 'The number of replicates.')
claim('C9', 'Loss of SERCA2a activity is the likely cause of the progressive dysfunction',
      'The decrease in SERCA2a activity is most likely responsible, at least in part, for the progressive cardiac dysfunction and higher mortality of knockout mice under pressure overload.',
      'Knockout mice under TAC. An inference by the authors; no experiment restores SERCA2a in knockout hearts.', ['C3', 'C4', 'C5'])
ground('C9', 'likely', 'The inference in the authors\' words.')
ground('C9', 'critical', 'The authors cite earlier studies (their references 19-21) for the premise that connects SERCA2a activity to adaptation.')
assume('C9', 'Premise, stated by the authors on the strength of their references 19-21: SERCA2a activity is a critical determinant of the heart\'s adaptation to biomechanical stress. Not tested here; the authors do not identify the material in those references (GRD-7), so it is an Assumption.')

art = dict(name=ARG, type='Argument', **BASE,
  title='Shimura et al. 2008: sarcalumenin preserves cardiac function under pressure overload through its interaction with SERCA2a (extracted from the full article)',
  authors=AUTH, extracted_from='@' + PUB, primary_claim='C0',
  purpose='The question the article addresses: whether sarcalumenin interacts with SERCA2a and regulates it in the heart, and whether it protects against heart failure induced by pressure overload. The stakes the authors give: impaired Ca2+ re-uptake into the sarcoplasmic reticulum underlies cardiac dysfunction, and the post-transcriptional regulation of SERCA2a was not understood.',
  verdict='The authors conclude that the SAR-SERCA2a interaction plays an important (abstract: essential) role in preserving cardiac function under biomechanical stress such as pressure overload, sarcalumenin stabilising SERCA2a protein and raising its apparent Ca2+ affinity. They add, as possibilities and not as conclusions, that sarcalumenin may be anchored to the longitudinal SR by a weak interaction with SERCA and may act as a sensor of luminal Ca2+.',
  rationale='Two lines meet in C0. In mice, loss of sarcalumenin worsens the outcome of pressure overload (C2, C3) together with a loss of SERCA2 protein without loss of mRNA (C4) and of SR Ca2+ uptake (C5); the authors infer that the loss of SERCA2a activity causes the dysfunction (C9). In cells, sarcalumenin binds SERCA2a (C6), raises its apparent Ca2+ affinity (C7) and lengthens its half-life (C8), which with the protein-without-mRNA result gives the mechanism (C1). The step from C1 and C9 to C0 is the authors\' "Thus".',
  extraction_method='Read: the whole article, from the publisher\'s PDF text layer, by claude (Claude Fable 5.2) on 2026-12-18; the figures and tables were read as page images earlier the same day by a Claude Opus 5.5 reader whose extraction was not completed, and its readings of Table 2 and of the figure legends are used here after checking against the text layer. This replaces the abstract-only extraction by opus. '
    'Claims C0 and C1 render the authors\' conclusion; C2 to C8 render results; C9 is the authors\' inference in the Discussion. Structure is the extractor\'s assembly from the authors\' connectives ("Thus", "Taken together", "Because we found"). '
    'Left out, as motivation (decision of 2026-12-18): the finding that sarcalumenin protein is lower in three models of hypertrophy (TAC -14%, Ras transgenic -24%, monocrotaline right ventricle -17%, n = 4), which the article uses to motivate the TAC experiment and, in the Discussion, to suggest that loss of sarcalumenin precedes loss of SERCA in disease; nothing in the conclusion depends on it. Also left out: the comparison with calsequestrin and the ryanodine receptor, and the phospholamban results (lower in knockout at baseline, unchanged by TAC), which the authors report without using. '
    'Gaps and inconsistencies noted by the extractor, not by the authors: (1) the abstract says TAC lowered SERCA2a protein "but not mRNA" in knockout hearts; mRNA is shown only at baseline. (2) The 46% in the uptake result does not match its own numbers (Ground on C5). (3) The mortality percentages do not match the group sizes of Table 1 (Ground on C2). (4) No test is given for the half-life difference. (5) The article never mentions that sarcalumenin has a long and a short form; no blot carries size markers; the antibodies are in a supplement not obtained. (6) No electrocardiographic measurement is reported. '
    'ARG-21: Assumptions A1 and A2 are the extractor\'s and are marked. GRD-6: a criterion is given on two Grounds where the article itself states the control that could have failed.')
json.dump({'artifact': art, 'objects': objs, 'relationships': rels}, open(f'collection/{ARG}.json', 'w'), indent=1, ensure_ascii=False)
print('passages', len(E), 'words', nwords, '| claims', sum(o['type'] == 'Claim' for o in objs), 'grounds', n['G'], 'assumptions', n['A'])
