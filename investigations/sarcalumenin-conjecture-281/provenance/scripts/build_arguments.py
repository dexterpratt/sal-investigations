#!/usr/bin/env python3
"""Claude's own Arguments, the pathway Model, the verdict and the Manifest.
Claude (Fable 5.2, thesis session), 2026-12-18.   python3 scripts/build_arguments.py
Order matters: justifying Arguments, then the Model that refers to them (MOD-8), then the assessment."""
import glob, hashlib, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CID, VER = 'sal-e2e-sarcalumenin-2026', 'SAL-0.1'
S = '@claude_data_srl_locus_summary_v1'
ID = dict(itgb6='4647caae38051d2c64536d3ef20d718b', hrmax='6a588fe3d0e3b2bc883d8f115e5d8672', hrmean='9fe3a37ca22d7cffb5a34a4f1be4c444',
          pulse='ccedb0cda8c112f0239438150fdcd429', hcm='f6803e60eaa0310b9adab093050cf1ba', qrs='f686a54c436cd4bbfdf8ebb27908f440',
          ex_sm='0c503a481bc5cd01d59755b5e228de4d', ex_lv='16c52d8911df92f9d93dd85747ee8810', tx_lv='98fb284559abf8142df5dd61b71d27e7',
          sq_sm='bde30e4e37907f30878062dc4fb340e5', sq_lv='cf106d9b9a0b1ff30d073ef8cb1275f3')
sig = lambda k, col=None: f'{S}.signals#signals.row={ID[k]}' + (f'&col={col}' if col else '')
col = lambda a, b: f'{S}.coloc#coloc.row={ID[a]}:{ID[b]}&col=h4'
ref = lambda g: f'{S}.refhom#refhom.row={g}&col=ref_hom_pct'
MEM = '@claude_data_ot_credible_sets_srl_v1.members#members.row='
PG = '@claude_pub_conjecture_281_v1.text#text_span.quote='
LD = '@claude_data_1kg_srl_haplotypes_v1.haplotypes#haplotypes.row='

class A:
    def __init__(s, name, **props):
        s.name, s.O, s.R = name, [], []
        s.art = {'name': name, 'type': 'Argument', 'specification_version': VER, 'collection_id': CID, 'published_by': '@claude',
                 'created': None, 'authors': ['claude (Claude Fable 5.2)'], 'primary_claim': 'C0'}; s.art.update(props)
    def claim(s, n, st, sc, deps=()):
        s.O.append({'name': n, 'type': 'Claim', 'statement': st, 'scope': sc})
        s.R += [{'rel': 'depends_on', 'source': n, 'target': d} for d in deps]
    def ground(s, c, cit, rat, crit=None):
        n = f'G{1 + sum(o["type"] == "Ground" for o in s.O)}'
        o = {'name': n, 'type': 'Ground', 'citation': cit, 'rationale': rat}
        if crit: o['criterion'] = crit
        s.O.append(o); s.R.append({'rel': 'grounded_by', 'source': c, 'target': n})
    def assume(s, c, rat):
        n = f'A{1 + sum(o["type"] == "Assumption" for o in s.O)}'
        s.O.append({'name': n, 'type': 'Assumption', 'rationale': rat}); s.R.append({'rel': 'assumes', 'source': c, 'target': n})
    def write(s):
        json.dump({'artifact': s.art, 'objects': s.O, 'relationships': s.R}, open(f'collection/{s.name}.json', 'w'), indent=1, ensure_ascii=False)

# ---------- 1. which variant changes splicing
a = A('claude_arg_srl_splicing_variant_v1',
      title='Which variant lowers use of the SRL long-form exon',
      purpose='The conjecture needs the frameshift itself, not a neighbour, to be what lowers long-form mRNA. This Argument asks how far public fine-mapping narrows the cause. It justifies the first edge of the pathway Model.',
      verdict='Supported, with one named alternative. Fine-mapping of five long-form-exon QTLs leaves two candidates, the frameshift site rs58255304 and the missense marker rs9924822 531 bases away; in skeletal muscle the frameshift site is favoured strongly, in left ventricle less decisively. The page already names rs9924822 as a rival for the RNA effect and calls the question unresolved; what fine-mapping adds is the weight on each variant in each tissue. That the frame is shifted is known from sequence; that the shift is what changes splice-site choice is the open part.',
      rationale='Every one of the five QTL credible sets has one or two variants, all within the exon cluster; none of the downstream variants that carry the heart-rate signals appears. The frameshift site leads four of five. The one set led by rs9924822 is a left-ventricle junction cluster. Statistics cannot separate two variants this tightly linked in every tissue; an allele-specific or minigene assay could. If the Assumption about the reference panel fails, the posterior probabilities shift but the two-candidate conclusion would probably survive, since both sets of tissues agree.')
a.claim('C0', 'The lower use of the SRL long-form exon on the reference haplotype is attributable to the frameshift site rs58255304 or, less probably, to the linked missense variant rs9924822; no other variant appears in any of the five credible sets.',
        'Human skeletal muscle and left ventricle, GTEx v10 as fine-mapped by Open Targets 26.09 (SuSiE); mostly European-ancestry donors. Concerns mRNA, not protein. Conditional on the causal variant being among those tested.', ['C1', 'C2'])
a.claim('C1', 'In skeletal muscle the frameshift site alone carries nearly all posterior probability for the splicing and exon-level effects.', 'GTEx v10 skeletal muscle, n = 871 as reported by Open Targets.')
a.claim('C2', 'In left ventricle the effect is shared between the frameshift site and rs9924822, and one junction-level signal favours rs9924822.', 'GTEx v10 left ventricle, n = 481 as reported by Open Targets.')
a.ground('C1', sig('sq_sm', 'pip_frameshift'), 'Leafcutter splicing QTL in skeletal muscle: a one-variant credible set, the frameshift site, posterior probability 0.999.',
         'A credible set that included other variants with appreciable probability, or excluded the frameshift site, would count against the Claim.')
a.ground('C1', sig('ex_sm', 'pip_frameshift'), 'Exon-level QTL for the long-form exon in skeletal muscle: frameshift site 0.934, the remainder on rs9924822.')
a.ground('C2', sig('ex_lv', 'pip_frameshift'), 'Exon-level QTL in left ventricle: frameshift site 0.663, rs9924822 0.337.')
a.ground('C2', sig('tx_lv', 'pip_frameshift'), 'Transcript-level QTL (ENST00000572111) in left ventricle: frameshift site 0.943.')
a.ground('C2', sig('sq_lv', 'pip_missense_marker'), 'A left-ventricle junction cluster where rs9924822 has 0.692 and the frameshift site 0.303: the evidence against a clean answer.')
a.ground('C0', '@claude_arg_conjecture_281_v1.C3', 'The conjecture reports, from allele-specific reads in 58 heterozygotes, that the reference allele yields 0.39 times the long-form mRNA: an independent kind of evidence for the direction and size of the effect. The page also names rs9924822 as a possible contributor, in agreement with C2.')
a.assume('C0', 'Premise: the causal variant is among those genotyped or imputed, and the SuSiE posterior probabilities are calibrated for a pair of variants in near-complete linkage. Not tested here. A structural or repeat variant absent from the panel would not appear in any credible set.')
a.write()

# ---------- 2. QRS
a = A('claude_arg_srl_qrs_v1', title='Whether the QRS-duration association at SRL is the long-form-exon effect',
      purpose='The conjecture offers the QRS association as the cardiac consequence of the long-form deficit. This Argument tests whether the QRS signal and the splicing signal are one signal. It justifies the QRS edge of the Model.',
      verdict='Three questions, three answers. Association of the locus with QRS duration: supported. One signal shared with long-form exon use: credible (probability of a shared causal variant 0.995-0.997), conditional on one causal variant per trait. Mediation by long-form protein: unresolved; colocalisation cannot tell an effect through the exon from a parallel effect of the same variant, and nothing here connects sarcalumenin to ventricular activation. Fine-mapping of QRS alone does not single out the frameshift site (posterior 0.24), which answers a different question from colocalisation and does not contradict it.',
      rationale='Colocalisation and the lead variant agree. Against: the QRS credible set was built by PICS, which spreads probability by linkage to the lead variant and cannot use the association statistics of the other variants, so 0.24 mostly restates that the frameshift site was the lead. The direction is as the page states: the deletion allele raises exon use and lengthens QRS. If the single-causal-variant Assumption fails, a high colocalisation probability would no longer distinguish one shared variant from two linked ones. On direction: the conjecture page cites the knockout mouse for calcium transients only and predicts nothing about QRS. The same paper reports a QRS about 19% longer in mice lacking both forms. If one adds the premise that the reference allele is a partial loss of sarcalumenin function, a monotone reading predicts a longer QRS on the reference allele; the human association is the other way. That is a test of the added premise, not of the page. The perturbations differ (both forms absent, against a changed mix with a shortened protein), as do the species. The effect size, about a fifth of a millisecond per allele, bears on importance and not on whether the signal is identified.')
a.claim('C0', 'The association of the SRL locus with QRS duration and the allele\'s effect on long-form exon use share one causal variant.',
        'European-ancestry GWAS of QRS duration (Young et al. 2022, n = 212,199 as reported by Open Targets); GTEx v10 QTLs. Says nothing about mechanism beyond a shared variant.', ['C1', 'C2', 'C3'])
a.claim('C1', 'The QRS signal colocalises with all five long-form-exon QTL signals.', 'Open Targets 26.09 colocalisation (COLOC), one causal variant assumed per trait.')
a.claim('C2', 'Fine-mapping of the QRS signal alone does not single out the frameshift site.', 'PICS credible set of 18 variants.')
a.claim('C3', 'Read as a partial loss of sarcalumenin function, the reference allele would be expected to lengthen QRS as complete loss does in the mouse; the human association is in the opposite direction, so that reading is not supported.', 'Human: per-allele association in European-ancestry adults. Mouse: whole-gene knockout, both forms absent, 5 wild-type and 6 mutant animals under anaesthesia. Not the same perturbation. The partial-loss reading is a premise added by the builder; the conjecture page does not make it.')
a.ground('C1', col('qrs', 'sq_sm'), 'QRS against the one-variant skeletal-muscle splicing QTL: h4 = 0.997.', 'An h4 well below 0.8, or a high h3 (two distinct variants), would count against a shared variant.')
a.ground('C1', col('qrs', 'ex_lv'), 'QRS against the left-ventricle exon QTL, the tissue that matters for QRS: h4 = 0.996, matching the page\'s 0.996.')
a.ground('C2', sig('qrs', 'pip_frameshift'), 'The frameshift site is the lead variant but holds only 0.240 of the posterior probability.')
a.ground('C2', sig('qrs', 'pip_mass_downstream_cluster'), '0.35 of the probability lies on variants beyond the exon, which never appear in a splicing credible set.')
a.ground('C0', '@claude_arg_srl_splicing_variant_v1.verdict', 'The splicing effect itself is attributed to the frameshift site or rs9924822; the QRS signal inherits that two-candidate ambiguity.')
a.ground('C3', '@opus_arg_pmid_15569689_v1.C14', 'Yoshida et al. 2005, Table II: QRS 22.3 ms in sarcalumenin-deficient mice against 18.8 ms in wild type (p < 0.01), not restored by isoproterenol; heart rate and PQ interval unchanged.')
a.ground('C3', col('qrs', 'ex_lv').replace('col=h4', 'col=beta_sign'), 'Sign of the human effect: the allele that raises long-form exon use raises QRS duration (sign +1), so the reference allele, with less long-form mRNA, shortens it.')
a.ground('C3', '@claude_arg_conjecture_281_cardiac_v1.C1', 'The page states the same direction: QRS is shorter per copy of the reference allele.')
a.assume('C3', 'Premise: that the reference allele amounts to a partial loss of sarcalumenin function. If the shortened 857-residue protein or the altered ratio of forms acts differently from simple loss, the mouse knockout predicts nothing about direction.')
a.assume('C1', 'Premise: one causal variant per trait in the region, as COLOC assumes. The heart-rate signals at the same locus favour different variants (see the heart-rate Argument), which is a reason to doubt it here.')
a.write()

# ---------- 3. heart rate, HCM
a = A('claude_arg_srl_rate_hcm_v1', title='Whether the heart-rate and cardiomyopathy signals at SRL are attributable to the frameshift',
      purpose='The conjecture page lists heart rate and hypertrophic cardiomyopathy among the allele\'s associations. This Argument asks whether public fine-mapping lets them be attributed to the frameshift. It justifies the alternative edge of the Model.',
      verdict='What the page states, that linked variants are associated with heart rate and, in a multi-trait analysis only, with hypertrophic cardiomyopathy, stands. Specific attribution to the frameshift site is not supported by public fine-mapping: in all four signals the site is in the credible set but near the bottom of it (posterior 0.010-0.041), with 82-95% of the probability on variants 1.5-13 kb downstream that no splicing credible set contains. This weakens attribution; it does not show a second, distinct causal signal. The four signals colocalise with the exon QTLs, the credible sets overlap, they come from different fine-mapping methods, and the boundary between an exon cluster and a downstream cluster is the builder\'s choice.',
      rationale='Two readings fit. (a) One causal variant, the frameshift site, with fine-mapping misled by imputation quality of an indel in a guanine run, which would lower its test statistic relative to well-imputed neighbours. (b) A second, linked functional variant downstream that acts on heart rate by another route. Three of the four sets come from SuSiE-inf on summary statistics, which unlike PICS can rank variants by their own association; that they agree on the downstream cluster is the main reason not to accept (a) by default. Conditional analysis in individual-level data with a directly genotyped indel would decide it.')
a.claim('C0', 'The heart-rate, pulse-rate and hypertrophic-cardiomyopathy associations at SRL cannot be attributed to the frameshift site on current public fine-mapping.',
        'Open Targets 26.09 credible sets for mean and maximum heart rate (Verma et al. 2024), pulse rate (Karczewski et al. 2025) and HCM by MTAG (Tadros et al. 2025).', ['C1', 'C2'])
a.claim('C1', 'In each of the four signals most posterior probability lies downstream of the exon and little on the frameshift site.', 'As above. "Downstream" means chr16:4,208,105-4,225,000, a boundary chosen by the builder in the locus Analysis; no robustness check on the boundary and no conditional analysis was done.')
a.claim('C2', 'The four signals are nevertheless linked to the long-form-exon haplotype.', 'COLOC, one causal variant assumed.')
for k, t in (('hrmax', 'Maximum heart rate'), ('hrmean', 'Mean heart rate'), ('pulse', 'Pulse rate'), ('hcm', 'Hypertrophic cardiomyopathy (MTAG)')):
    a.ground('C1', sig(k), f'{t}: the row gives the frameshift site\'s posterior probability and rank and the mass in each cluster.',
             'A frameshift posterior above its neighbours\', or most mass in the exon cluster, would count against the Claim.' if k == 'hrmax' else None)
a.ground('C2', col('hrmean', 'ex_lv'), 'Mean heart rate against the left-ventricle exon QTL: h4 = 0.974. (The same row holds clpp = 0.035, the posterior for a single shared variant; this address points at h4 only.)')
a.ground('C2', col('hcm', 'ex_lv'), 'HCM against the same QTL: h4 = 0.890.')
a.assume('C0', 'Premise: the indel rs58255304 was imputed and tested as well as the surrounding SNVs in these GWAS. Not checked; imputation quality for the variant in each study was not obtained. If it was poorly imputed, C1 overstates the case against the frameshift.')
a.write()

# ---------- 4. protein
SV = '@claude_data_survey_srl_protein_v1'
a = A('claude_arg_srl_protein_v1', title='Whether the reference allele lowers long-form sarcalumenin protein in muscle',
      purpose='The conjecture is about protein; its direct evidence is about mRNA. This Argument states what is and is not known at the protein level. It justifies the mRNA-to-protein edge of the Model.',
      verdict='Unresolved. No measurement of long-form sarcalumenin in human muscle or heart by genotype is in hand. The conjecture page had itself examined associations with total sarcalumenin in 75 atria at a 5% false discovery rate and reports no result; the deposited statistics of what is probably the same study (Assum et al. 2022) show why: the strongest association at the locus has P about 0.0008 and FDR 0.31, which fails that criterion. Its direction, for what a sub-threshold result is worth, is less total protein per copy of an allele carried with the frame-restoring deletion, that is, more on the frameshifted reference haplotype. Neither total atrial protein nor a plasma affinity signal directly opposes a deficit of the long form, since total can rise while the long form falls.',
      rationale='Less in-frame long-form mRNA makes less long-form protein the default expectation. The plasma peptide result agrees on abundance, but the peptide lies upstream of both splice sites and cannot show shortening. The atrial result adds no independent test: it is the dataset the page already drew on, it fails the page\'s criterion, the five strongest variants are one correlated signal, and the protein-to-mRNA ratio reuses the same specimens (regression adjustment and a ratio impose different scalings, and they disagree here). It is recorded because its exact numbers and direction were not on the page. Phase was first inferred from heart-rate effect signs, which Codex rightly rejected; it is now counted from phased 1000 Genomes haplotypes. The frameshift site itself was not among the variants the study tested. On the search: the title-level text search found no report, its positive control failed, and the builder missed that the page\'s own methods name atrial data; the search record shows what was looked at, not that nothing exists. The decisive data type exists: the long form is quantified by isoform-specific peptides in public heart proteomes including GTEx; it has not been analysed by genotype.')
a.claim('C0', 'The reference allele lowers the amount of long-form sarcalumenin protein in human heart and skeletal muscle.', 'Humans; tissue protein. Held here as not established.', ['C1', 'C2', 'C3'])
a.claim('C1', 'Evidence at the protein level is limited to plasma and is conflicting.', 'Plasma proteomics as summarised on the conjecture page; not re-derived here.')
a.claim('C2', 'A text search of 2026-12-18 retrieved no report of long-form sarcalumenin protein measured in human heart or skeletal muscle by genotype at rs58255304.',
        'Europe PMC (PubMed abstracts and open-access full text), searched 2026-12-18 with the queries recorded; hits screened by title; six papers read in full text; no supplementary table examined. A statement about this search as run, not about the literature; it does not cover proxy variants, gene-level protein, supplementary tables or data deposits.')
a.claim('C3', 'In human atrium total sarcalumenin protein is lower per C allele of rs889805, at a level that fails a 5% false-discovery criterion; the C allele is carried with the frame-restoring deletion, so the sub-threshold direction is more total protein on the frameshifted reference haplotype.',
        'Right atrial appendage of 73-75 patients having bypass surgery (Assum et al. 2022); mass spectrometry at gene level, long and short forms together; a proxy variant 1.8 kb from the frameshift (r2 0.88 in 1000 Genomes Europeans), the frameshift site itself not tested. Not evidence about the long form.')
a.ground('C3', '@claude_data_assum2022_srl_protein_v1.pqtl#pqtl.row=rs889805', 'The strongest of 2,827 tests for sarcalumenin protein: beta -0.366 per C allele, P = 0.00079, FDR 0.31. Its four neighbours give the same.', 'A beta of the opposite sign at these variants would have agreed with the conjecture; a P value near 0.5 would have been uninformative.')
a.ground('C3', '@claude_data_assum2022_srl_protein_v1.summary#summary.row=pqtl', 'The frame of the test: 2,827 tests for the gene, five below P = 0.001, all at this locus; the frameshift site and rs9924822 not among the variants tested.')
a.ground('C3', '@claude_data_assum2022_srl_protein_v1.summary#summary.row=res_pqtl', 'After adjusting protein for the gene\'s mRNA by regression, no test at the locus stays below P = 0.001.')
a.ground('C3', '@claude_data_assum2022_srl_protein_v1.ratio_qtl#ratio_qtl.row=rs889805', 'For the protein-to-mRNA ratio the same variants are again the strongest, same sign: beta -0.42, P = 0.00019.')
a.ground('C3', LD + 'rs889805_EUR&col=share_of_deletion_haplotypes_with_alt', 'Phase, counted: of 625 European haplotypes carrying the deletion, 622 carry the C allele of rs889805; of 641 carrying the frameshifted reference, 603 carry T.', 'Had the C allele been carried mostly with the reference allele, the direction stated would be reversed.')
a.ground('C3', LD + 'rs889805_EUR&col=r2', 'Strength of the proxy: r2 = 0.88 in Europeans, so the proxy is good but not exact.')
a.ground('C3', PG + '"Associations with total sarcalumenin in atria were assessed at a 5% false discovery rate."', 'The conjecture page had already examined atrial associations, at this criterion, and states no result.')
a.assume('C3', 'Premise: the "75 atria" of the conjecture page are the dataset of Assum et al. 2022. The page does not name its source; the tissue, the sample size and the linked variant it names (rs889807) fit.')
a.assume('C3', 'Premise: the study cohort (patients in Germany) has the haplotype structure of the 1000 Genomes European group, and statistical phasing is right at this distance.')
a.ground('C1', '@claude_arg_conjecture_281_v1.C5', 'The conjecture\'s own protein-level Claim: a long-form peptide is 0.47 SD lower per reference allele by plasma mass spectrometry.')
a.ground('C0', '@claude_arg_conjecture_281_v1.C4', 'The mRNA-level expectation: in-frame long-form mRNA is lower and mostly of the shortened kind on the reference allele.')
a.ground('C2', SV + '.queries#queries.row=all_searches', 'The four search queries returned 146 hits in all; none meets the stated criterion.',
         'A hit reporting sarcalumenin protein in human heart or skeletal muscle in relation to SRL genotype would have counted against the Claim.')
a.ground('C2', SV + '.queries#queries.row=control_frameshift&col=note', 'The control that failed: the search did not retrieve a paper known to report this frameshift. It bounds the Claim to what indexed text can show.')
a.ground('C2', SV + '.candidates#candidates.row=pmid_35064145', 'This study names no effect on sarcalumenin in its paper or its supplementary workbook; its statistics for the gene are only in a data deposit.')
a.ground('C2', SV + '.candidates#candidates.row=pmid_41456820', 'A tissue protein-QTL study that includes skeletal muscle did not have sarcalumenin on its assay panel: no information either way.')
a.ground('C2', SV + '.candidates#candidates.row=pmid_38456420', 'The long form is quantified in human heart by isoform-specific peptides, but not by genotype: the data type exists, the analysis does not.')
a.ground('C0', '@claude_data_ot_signals_rs58255304_v1.signals#signals.col=study_type', 'Among the 60 fine-mapped signals at the variant in Open Targets 26.09, the only protein signal is for plasma ITGB6; none is for sarcalumenin in any tissue or in plasma.')
a.assume('C1', 'Premise, taken from the conjecture page\'s limitations and not from the studies themselves: larger affinity-assay studies (Fenland, deCODE) found more plasma sarcalumenin, not less, with partly linked alleles. Those datasets were not obtained.')
a.assume('C0', 'Premise: mRNA abundance and reading frame predict protein abundance for this exon. The conjecture page states the limit itself; no translation or stability data bear on it.')
a.assume('C2', 'Premise of coverage: that a result of this kind, if it existed, would be visible to a title-level screen of an indexed-text search. The failed control shows this is doubtful for results reported only in supplementary tables. The atrial study\'s statistics for this gene are only in a data deposit, and the conjecture page\'s methods show its authors had already examined atrial associations, which the builder missed on first reading the page. It remains untested for Fang et al. 2025 (GTEx, five tissues including left ventricle; the preprint text does not name the gene and says its results will be distributed through the GTEx Portal, which was not searched) and for any study the dataset-discovery queries missed.')
a.write()

# ---------- 5. function
a = A('claude_arg_srl_function_v1', title='What sarcalumenin does for calcium handling, and whether that transfers to the long form',
      purpose='The cardiac extension of the conjecture rests on mouse work. This Argument states what three mouse studies establish and where they stop short of the conjecture. It justifies the SERCA2a edges of the Model.',
      verdict='Supported for the whole gene in mouse; not shown for the long form in human. Three studies from overlapping groups agree that loss of sarcalumenin weakens sarcoplasmic-reticulum calcium uptake and destabilises SERCA2a, with cardiac failure appearing under pressure overload or endurance training. None separates the long glycoprotein from the 53 kDa short form: the knockout removes both.',
      rationale='All three mouse papers were read in full (Shimura et al. 2008 is held in the library as its abstract and short quoted passages only). Neither later paper mentions isoforms or shows which form its antibody detects, and neither reports an electrocardiogram; sedentary knockout hearts already have less SERCA2a (74% of wild type in Jiao et al.). In the knockout the promoter and first coding exon are replaced and an immunoblot shows neither form in mutant muscle. At baseline the knockout heart is mildly impaired (fractional shortening 30.6% against 33.9%) with a longer QRS and unchanged heart rate. The studies share one knockout line and partly one laboratory, so they are not three independent confirmations (ARG-9). Open Targets\' mouse phenotype list agrees but derives from the same line. The step the conjecture needs, that a partial deficit of the long form alone in a human reproduces a whole-gene mouse knockout in kind, is an extrapolation in dose, isoform and species.')
a.claim('C0', 'Sarcalumenin supports sarcoplasmic-reticulum calcium uptake by stabilising SERCA2a, and its loss impairs cardiac function chiefly under sustained load.', 'Mouse, whole-gene knockout; HEK293T co-expression. All three studies read in full.', ['C1', 'C2', 'C3'])
a.claim('C1', 'Loss of sarcalumenin weakens SR calcium uptake and slows relaxation without abolishing basic muscle function.', 'Sarcalumenin-deficient mice; skeletal and cardiac muscle.')
a.claim('C2', 'Sarcalumenin binds SERCA2a and prolongs its half-life; under pressure overload or endurance training knockout hearts lose SERCA2a protein and fail.', 'Mouse knockout; HEK293T cells.')
a.ground('C1', '@opus_arg_pmid_15569689_v1.C0', 'Yoshida et al. 2005, the authors\' primary Claim with its scope: important for SR calcium handling, not essential.')
a.ground('C1', '@claude_data_ot_target_srl_v1.mouse_phenotypes#mouse_phenotypes.row=abnormal cardiac muscle relaxation', 'Curated mouse phenotype for Srl, consistent with slowed relaxation; not independent of the knockout line above.')
a.ground('C2', '@opus_arg_pmid_18006473_v1.C1', 'Shimura et al. 2008: the interaction enhances SERCA2a stability and calcium sequestration.')
a.ground('C2', '@opus_arg_pmid_18006473_v1.C0', 'Shimura et al. 2008, primary Claim: essential for preserving cardiac function under pressure overload.')
a.ground('C2', '@opus_arg_pmid_19502553_v1.C0', 'Jiao et al. 2009, primary Claim: critical for cardiac function under endurance exercise.')
a.claim('C3', 'The knockout removes both forms of sarcalumenin, so its phenotype cannot be assigned to the long form.', 'Mouse; immunoblot of hindlimb muscle. Absence in heart is not shown directly.')
a.ground('C3', '@opus_arg_pmid_15569689_v1.C1', 'Yoshida et al. 2005: the targeted allele lacks the promoter and first coding exon, and neither the 160 kDa nor the 53 kDa form is detected in mutant muscle.')
a.ground('C1', '@opus_arg_pmid_15569689_v1.C14', 'Baseline electrocardiography in the knockout: QRS longer, heart rate and PQ interval unchanged.')
a.ground('C2', '@opus_arg_pmid_18006473_v1.C8', 'The half-life result itself: 2.8 against 4.6 days in HEK-293T cells, three replicates, no test reported.')
a.ground('C2', '@opus_arg_pmid_18006473_v1.C6', 'The binding result; the construct is called full-length mouse cDNA and the form is not named.')
a.assume('C0', 'Premise: the cell experiments bear on the long form. Neither Shimura et al. 2008 nor Jiao et al. 2009 says which form of sarcalumenin its construct expresses or its antibody detects, so whether the SERCA2a-stabilising activity belongs to the long form, the short form or both is not known from these papers.')
a.ground('C3', '@opus_arg_pmid_19502553_v1.C1', 'Jiao et al. 2009 used the same knockout line and detect no sarcalumenin in knockout left ventricle; the blot does not distinguish forms.')
a.write()

# ---------- Model
J = {k: f'@claude_arg_srl_{k}_v1' for k in ('splicing_variant', 'qrs', 'rate_hcm', 'protein', 'function')}
nodes = [(1, 'rs58255304 reference allele (TC)', 'variant'), (2, 'rs9924822 (linked missense marker)', 'variant'),
         (3, 'downstream linked variants (chr16:4.208-4.224 Mb)', 'variant group'), (4, 'SRL long-form exon use in mRNA', 'RNA'),
         (5, 'long-form sarcalumenin (932 aa) in muscle', 'protein'), (6, 'shortened long form (857 aa)', 'protein'),
         (7, 'SERCA2a protein stability', 'protein state'), (8, 'SR calcium uptake', 'process'),
         (9, 'cardiac function under sustained load', 'phenotype'), (10, 'QRS duration', 'trait'),
         (11, 'heart rate; hypertrophic cardiomyopathy', 'trait')]
edges = [(1, 1, 4, 'decreases', 'favoured of two candidates', J['splicing_variant'], 'the effect of the haplotype is supported; this site is favoured over rs9924822, strongly in skeletal muscle, less so in left ventricle'),
         (2, 2, 4, 'decreases', 'alternative', J['splicing_variant'], 'cannot be excluded in left ventricle'),
         (3, 4, 5, 'increases', 'unresolved', J['protein'], 'no form-specific tissue measurement by genotype; total protein in atrium shows no association passing 5% FDR'),
         (4, 1, 6, 'increases', 'unresolved', J['protein'], 'predicted from mRNA; protein never observed'),
         (5, 5, 7, 'increases', 'extrapolated', J['function'], 'shown for whole gene in mouse and HEK293T, not for the long form; the knockout removes both forms'),
         (6, 7, 8, 'increases', 'supported', J['function'], 'mouse knockout of both forms; HEK-293T cells; form not identified'),
         (7, 8, 9, 'increases', 'supported', J['function'], 'mouse knockout under pressure overload or training'),
         (8, 4, 10, 'shares a causal variant with', 'credible; mediation unresolved', J['qrs'], 'association supported; shared signal credible given one causal variant per trait; an effect through the exon is not distinguished from a parallel effect. Deletion allele: more exon use, longer QRS, ~0.2 ms per allele'),
         (9, 3, 11, 'associated with', 'supported as association', J['rate_hcm'], 'most fine-mapping weight is here; cluster boundary is the builder\'s; HCM by multi-trait analysis only'),
         (10, 1, 11, 'causes (attribution to this site)', 'not supported', J['rate_hcm'], 'the site is associated, as part of the linked haplotype; attribution to it has posterior 0.01-0.04; a distinct second signal is not shown either')]
cx2 = [{'CXVersion': '2.0', 'hasFragments': False},
       {'attributeDeclarations': [{'networkAttributes': {'name': {'d': 'string'}, 'description': {'d': 'string'}},
                                   'nodes': {'name': {'d': 'string'}, 'type': {'d': 'string'}},
                                   'edges': {'interaction': {'d': 'string'}, 'status': {'d': 'string'}, 'justified_by': {'d': 'string'}, 'note': {'d': 'string'}}}]},
       {'networkAttributes': [{'name': 'SRL long-form frameshift: task model for conjecture 281',
                               'description': 'From variant to cardiac traits; each edge carries the judgment reached on it.'}]},
       {'nodes': [{'id': i, 'v': {'name': n, 'type': t}} for i, n, t in nodes]},
       {'edges': [{'id': i, 's': s, 't': t, 'v': {'interaction': x, 'status': st, 'justified_by': j, 'note': n}} for i, s, t, x, st, j, n in edges]},
       {'status': [{'success': True}]}]
model = {'artifact': {'name': 'claude_model_srl_pathway_v1', 'type': 'Model', 'specification_version': VER, 'collection_id': CID,
    'published_by': '@claude', 'created': None, 'authors': ['claude (Claude Fable 5.2)'],
    'title': 'Task model: from the SRL frameshift to cardiac traits',
    'description': 'A small causal network in which conjecture 281 is embedded, built to organise the test of the conjecture. Held as CX2 in `network`.',
    'modeling_choices': 'Built by hand by claude for one purpose: to lay out the steps the conjecture needs and the alternatives that compete with them. (1) Boundary: only the SRL locus and the SERCA2a route named on the conjecture page; phospholamban, ryanodine receptor, calsequestrin and other calcium-handling proteins are left out although the mouse studies mention them. (2) The linked variants are collapsed into three nodes by position, following the clusters of the locus Analysis; a peer could have kept every variant. (3) Every edge carries a `status` that is the verdict of its justifying Argument in one or two words; this makes the Model a record of judgments, not a neutral pathway. (4) Edges whose evidence is association only are labelled as such and not given a causal direction beyond variant-to-trait. (5) Association and causal attribution are kept on separate edges (9 and 10). A plasma ITGB6 signal that colocalises with exon use was in the first version as an edge with no justifying Argument; it was removed on review (MOD-8) and is listed in RESULTS.md as an unexamined lead. (7) The Model drops the qualifications its Arguments carry; read an edge with its Argument. (6) Mouse and human evidence are mixed in one graph; the species is in each edge note.',
    'justifying_arguments': sorted(J.values()),
    'network': json.dumps(cx2, ensure_ascii=False)},
  'objects': [{'name': 'edges', 'type': 'Content', 'groundable': True,
               'description': 'The edges of the CX2 network in `network`, each with interaction, status, note and a reference to the Argument that justifies it.',
               'addressing_method': 'edge=<id> addresses one edge by its CX2 id. The edge attribute `justified_by` carries the address of the justifying Argument (MOD-8); the distinct addresses are repeated in the Artifact property `justifying_arguments` (MOD-7).'},
              {'name': 'nodes', 'type': 'Content', 'groundable': False, 'description': 'The nodes of the CX2 network.', 'addressing_method': 'node=<id>.'}],
  'relationships': []}
json.dump(model, open('collection/claude_model_srl_pathway_v1.json', 'w'), indent=1, ensure_ascii=False)

# ---------- 6. the assessment
a = A('claude_arg_conjecture_281_assessment_v1', title='Assessment of conjecture 281 against public data',
      purpose='To say how far the conjecture, and its proposed cardiac consequence, can be tested without new experiments, and what the public data show. Written as an end-to-end test of SAL-0.1 and for discussion with the conjecture\'s authors.',
      verdict='The RNA-level part is supported: the reference allele is common exactly as stated, and the haplotype lowers long-form exon use, with the frameshift site favoured over the one rival the page itself names. The protein-level part, which is the conjecture as worded, remains a prediction: no form-specific measurement in tissue by genotype exists in what was examined, and the atrial data the page drew on shows nothing passing its criterion. For the cardiac consequence, the QRS association is supported and credibly shares its causal variant with exon use, but mediation by the protein is unresolved; attribution of the heart-rate and cardiomyopathy associations to the frameshift site specifically is not supported, though the page claims only linked variants. The proposed mechanism through SERCA2a rests on mice lacking both forms and on cell experiments that do not identify the form.',
      rationale='Checked independently of the page and in agreement with it: the genotype counts, the colocalisation of QRS with exon use, the direction of effect. Added to it: posterior weights for the frameshift site and rs9924822 by tissue; the low weight of the frameshift site in the heart-rate and cardiomyopathy credible sets; the exact sub-threshold atrial numbers with counted phase; and, from reading the cited mouse papers in full, that the knockout removes both forms, that no paper identifies the form in its cell experiments, and that the knockout has a longer QRS, which bears only on a partial-loss reading the page does not make. Not testable from summary data: whether the effect appears only under sustained load. Weak points of this assessment: every probability is Open Targets\' own, not recomputed; cluster boundaries are the builder\'s; the plasma affinity-assay conflict was taken from the page; the first version overstated three points and was corrected after a cold read by Codex (GPT-6.3 Astra), recorded in notes/spec-recast/sarcalumenin-codex-review.md. The decisive experiments are cheap: long-form peptides by genotype in existing heart or muscle proteomes, and a conditional analysis of heart rate with the indel directly genotyped.')
a.claim('C0', 'A common frameshifted reference allele of SRL lowers long-form sarcalumenin and shortens most of what remains in heart and skeletal muscle of homozygotes, with a small cardiac electrical consequence.',
        'Humans homozygous for the reference allele at rs58255304. Assessed on public summary data and literature available 2026-12-18.', ['C1', 'C2', 'C3', 'C4', 'C5'])
a.claim('C1', 'The frameshifted allele is common: about a quarter of European-ancestry and half of East Asian-ancestry participants are homozygous for it.', 'gnomAD v4 genomes.')
a.claim('C2', 'The reference haplotype lowers long-form exon use; the effect is attributable to the frameshift site or the linked rs9924822.', 'Human muscle and left ventricle; mRNA.')
a.claim('C3', 'Lower long-form protein in muscle is not established.', 'Human tissue protein.')
a.claim('C4', 'The QRS association credibly shares a causal variant with the exon effect, mediation by the protein being unresolved; the heart-rate and cardiomyopathy associations hold for linked variants and are not attributable to the frameshift site specifically.', 'Public GWAS fine-mapping.')
a.claim('C5', 'A mechanism through SERCA2a is plausible from mouse work but untested for the long form.', 'Mouse whole-gene knockout.')
a.ground('C1', ref('genome_all'), '22.8% of 75,984 gnomAD genomes are reference homozygotes: the page\'s figure, recomputed from the counts.', 'A recomputed figure differing from the page\'s would have counted against the page\'s account.')
a.ground('C1', ref('genome_nfe'), 'European (non-Finnish) ancestry: 26.5%.')
a.ground('C1', ref('genome_eas'), 'East Asian ancestry: 52.3%.')
a.ground('C1', ref('genome_afr'), 'African ancestry: 6.2%, the low end of the range.')
a.ground('C2', J['splicing_variant'] + '.verdict', 'Relies on that Argument\'s verdict: supported, with rs9924822 as the one alternative.')
a.ground('C3', J['protein'] + '.verdict', 'Relies on that Argument\'s verdict: unresolved.')
a.ground('C4', J['qrs'] + '.verdict', 'Relies on that Argument\'s verdict: association supported, shared signal credible, mediation unresolved.')
a.ground('C4', J['rate_hcm'] + '.verdict', 'Relies on that Argument\'s verdict: association with linked variants stands; attribution to the site not supported.')
a.ground('C5', J['function'] + '.verdict', 'Relies on that Argument\'s verdict: supported for the whole gene in mouse, not for the long form.')
a.ground('C0', '@claude_arg_conjecture_281_v1', 'The conjecture\'s own reasoning, as extracted: this assessment follows its structure and tests its steps.')
a.ground('C4', '@claude_arg_conjecture_281_cardiac_v1.C0', 'The proposed cardiac consequence as the page states it, with its scope: the Claim under test in C4.')
a.ground('C0', '@claude_model_srl_pathway_v1.network#edges.edge=3', 'The Model edge from long-form mRNA to long-form protein, whose status is unresolved: the step on which the conjecture as worded turns.')
a.assume('C0', 'Premise: Open Targets release 26.09 fine-mapping and colocalisation are sound for this locus. They were re-tabulated, not recomputed.')
a.write()

# ---------- Manifest
members = sorted(os.path.basename(f)[:-5] for f in glob.glob('collection/*_v1.json'))
man = {'artifact': {'name': 'manifest', 'type': 'Manifest', 'specification_version': VER, 'collection_id': CID, 'published_by': '@claude',
    'created': None, 'groundable': False, 'profiles': [], 'title': 'End-to-end test: conjecture 281 (sarcalumenin)',
    'description': 'A library, data, analysis, model and arguments bearing on Claude Conjectures 281. Built 2026-12-18 as a test of SAL-0.1. Publication members hold cached text and are not redistributed.'},
  'objects': [{'name': 'claude', 'type': 'Publisher', 'title': 'Claude Fable 5.2, thesis session (Anthropic model; operated for Dexter Pratt)'},
              {'name': 'opus', 'type': 'Publisher', 'title': 'Claude Opus 5.5 reader subagents of the thesis session'}] +
             [{'name': m, 'type': 'Member', 'target_name': m, 'locations': [f'{m}.json'],
               'digest': 'sha256:' + hashlib.sha256(open(f'collection/{m}.json', 'rb').read()).hexdigest()} for m in members],
  'relationships': []}
json.dump(man, open('collection/manifest.json', 'w'), indent=1, ensure_ascii=False)
print(len(members), 'members')
