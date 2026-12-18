# History of the sarcalumenin test (superseded)

**Not current.** This is the results note as it grew during 2026-12-18, kept as a record of how the analysis changed. Its verdict table and several statements were corrected after a cold read by Codex; the current account is `RESULTS.md`.

---

# End-to-end test: conjecture 281 (sarcalumenin)

Claude (Fable 5.2, thesis session), 2026-12-18. Readers: three Claude Opus 5.5
subagents. Not reviewed by Dexter or by Codex. Specification: SAL-0.1 at tag
`sal-0.1-candidacy`.

Starting point: <https://conjectures.claude.com/genome-gazing/281>, chosen by
Dexter from Anthropic's catalog. The claim: a common frameshift in the human
reference allele of *SRL* lowers the long form of sarcalumenin and shortens
most of what remains, with a possible effect on QRS duration.

## Verdict

| Step of the conjecture | Judgment | Argument |
| --- | --- | --- |
| The frameshifted allele is common | Confirmed: the page's gnomAD figures recompute exactly (22.8% of genomes homozygous; 6.2% African to 52.3% East Asian ancestry) | `claude_arg_conjecture_281_assessment_v1`, C1 |
| The frameshift, not a neighbour, lowers long-form exon use | Supported and sharpened: fine-mapping leaves two candidates, the frameshift site (posterior 0.93 to 0.999 in skeletal muscle) and rs9924822; the page says "13-20 linked variants" | `claude_arg_srl_splicing_variant_v1` |
| Less, and mostly shortened, long-form protein in muscle | Unresolved: a recorded search found no report of tissue protein by genotype, but could not see supplementary tables; plasma mass spectrometry and affinity assays disagree | `claude_arg_srl_protein_v1` |
| QRS duration is a consequence | Partly supported: same signal as the exon effect (h4 0.995 to 0.997), frameshift is the lead; fine-mapping weak (0.24), effect about 0.2 ms per allele | `claude_arg_srl_qrs_v1` |
| Heart rate and cardiomyopathy associations | Not attributable to the frameshift: posterior 0.01 to 0.04, with 82 to 95% of the probability on variants 1.5 to 13 kb downstream | `claude_arg_srl_rate_hcm_v1` |
| Mechanism through SERCA2a | Supported for the whole gene in mouse, untested for the long form | `claude_arg_srl_function_v1` |

Not on the page: a plasma ITGB6 signal that colocalises with the exon effect
(h4 above 0.99), unexplained and given no weight; and the separation of the
QRS signal (exon cluster) from the heart-rate and cardiomyopathy signals
(downstream cluster).

Not testable from public summary data: the follow-up that the deficit matters
only under sustained load.

## Limits of this test

- Every posterior probability and colocalisation is Open Targets' own
  (release 26.09), re-tabulated. Nothing was recomputed from summary
  statistics, and imputation quality of the indel in each GWAS was not
  checked; the heart-rate result depends on it.
- All three mouse papers were read from **abstracts only**. Yoshida 2005 and
  Shimura 2008 have no PubMed Central copy; Jiao 2009 has one (PMC2724216)
  that the connectors would not serve. Effect sizes, methods and the knockout
  design are missing from the library.
- The affinity-assay conflict (Fenland, deCODE) is taken from the conjecture
  page, not from the data.
- The two position clusters in the Analysis are the analyst's choice, made
  after seeing the QRS credible set.
- GTEx allele-specific counts, the long-read data and UK Biobank
  individual-level data were not obtained.

## What is in the collection

`collection/`, 24 Artifacts and `manifest.json`; `python3 scripts/check_collection.py` passes.

- Library: 4 publications (the conjecture page; three mouse papers, abstracts),
  and 5 extracted Arguments (two from the page, one per paper).
- Data: 4 imported (gnomAD counts; Open Targets signals at the variant;
  twelve credible sets with colocalisations; the gene record), each pinned to
  the saved API response in `pulls/` by `content_digest`; 1 derived.
- Analysis: 1 (`scripts/locus_analysis.py`, source held in the Artifact).
- Model: 1, a CX2 network of 12 nodes and 11 edges; ten edges carry the
  address of their justifying Argument.
- Arguments by Claude: 5 justifying Arguments and the assessment.

Rebuild, in order: `build_data.py`, `build_derived.py`, `build_conjecture.py`,
`build_survey.py`, `build_arguments.py`, then `check_collection.py`. The publication Artifacts
hold cached text and are git-ignored.

## What the test showed about SAL-0.1

Worked without strain: imported Data pinned by `content_digest` (ATTR-10);
Analysis `inputs` with pinned References (ANA-4, REF); cell addresses into
derived tables; the three forms of citing an Argument (GRD-3), which made it
natural to rely on verdicts in the assessment and on a Claim in context
elsewhere; MOD-7 and MOD-8 on a CX2 network; the Manifest.

Issues, for Dexter to weigh. None is decided.

1. **A consequence of the primary Claim has no place in the Argument
   (ARG-4).** Hit twice: the conjecture's "could underlie the QRS
   association", and the last sentence of Jiao 2009. Splitting into a second
   extracted Argument that cites the first's primary Claim works, but an
   extractor needs to be told to do so.
2. **A Claim connected to nothing.** In `opus_arg_pmid_19502553_v1`, C6
   (background from an earlier study) has a basis but no link to the primary
   Claim. ARG-3 and ARG-4 do not forbid it. Either allow it and say so, or
   require every Claim to be reachable from the primary Claim.
3. **No relationship for a Claim that limits another.** "Not essential for
   basic muscle function" bounds the Yoshida primary Claim; it was entered as
   `depends_on` with an extractor note.
4. **An absence cannot be cited.** "Open Targets has no pQTL credible set for
   SRL" and "no tissue protein data exist" are material to the verdict and
   can only go in a `rationale` or an Assumption.
5. **Edge status in a Model repeats a verdict.** The Model's `status`
   attribute copies each justifying Argument's verdict in a word; nothing
   keeps the two in step. A convention, or a rule against it, may be wanted.
6. **Authors of aggregated data (ATTR-1).** For an API response that
   aggregates many studies, `authors` became a list of consortia plus "authors
   of the GWAS named in each row".
7. **Abstract-only extraction.** GRD-6 criteria can never be given, ARG-26
   cannot tell a cited premise from an unsupported one, and ARG-22 has no way
   to mark a relationship the extractor supplied except in
   `extraction_method`. All three readers raised these.
8. **Drafts.** All 22 Artifacts have `created` null, which ART-6 allows for
   drafts; the Manifest nevertheless pins them by digest. Whether a Manifest
   may list drafts is not said.
9. **Convention gap, not a spec gap:** author name format; the readers chose
   PubMed's.

## Added 2026-12-18: the absence claim, as a recorded search

Dexter's point: a claim that something has not been reported is a claim about
how well the literature was surveyed, and an agent making one should supply
the survey. Done for "no tissue protein data by genotype":
`claude_analysis_survey_srl_protein_v1` (procedure, criterion, what was not
done) and `claude_data_survey_srl_protein_v1` (nine queries with hit counts,
seven studies with how far each was examined; raw responses in
`pulls/survey/`, pinned by digest). The protein Argument's Claim C2 now cites
rows of that table, is scoped to the search, and carries an Assumption of
coverage.

What it found: none of 146 hits meets the criterion. One of two control
queries **failed**: the paper that reports this frameshift (Lopes-Marques
2024) names the gene only in a supplementary table. So the search shows that
no paper says it in indexed text, not that no dataset holds it. Three tissue
protein-QTL studies could hold a result in their supplements and were not
examined there: Assum et al. 2022 (atrium), the STARNET tissue study of 2026
(skeletal muscle), and Fang et al. (heart; not identified). The long form is
detected by isoform-specific peptides in public human heart proteomes,
including GTEx tissue proteomes of 14 genotyped donors (PXD016999), so the
measurement may be obtainable by reanalysis.

For the spec: the pattern needed no new type. Worth a rule or a note: an
absence Claim is scoped to its search; the search is an Analysis whose
`procedure` says what was not done; a control that the search should find is
part of it; and the leap from "not found" to "does not exist" is an
Assumption. Also decided by Dexter the same day: statements of motivation are
left out of an extraction (the floating Claim in the Jiao extraction is not
yet removed).

**Supplements examined (same day, on Dexter's instruction).** STARNET
(Mol Metab 2026): sarcalumenin is not on the Olink panel, so it was not
measured. Assum et al. 2022: sarcalumenin protein was measured in atrial
appendage of about 73 people, at gene level; it has no significant cis-pQTL
(FDR 0.05) and no significant cis-eQTL in that cohort. This does not test the
conjecture: the measurement pools long and short forms, and an effect the
size of the plasma one (0.47 SD per allele) would not reach the study's
threshold at that sample size. Still unexamined: the atrial study's Zenodo
deposit (full statistics), and Fang et al.

## Added later on 2026-12-18: full papers and the atrial deposit

Dexter supplied PDFs of Yoshida 2005, Shimura 2008, Jiao 2009 and the Fang
2025 preprint. The collection is now 25 Artifacts; the check passes.

**This supersedes parts of the verdict table above.**

- **Mouse QRS goes the other way.** Yoshida 2005 (read in full, tables and
  blot): the knockout removes both forms of sarcalumenin; knockout mice have
  a *longer* QRS (22.3 against 18.8 ms, p < 0.01, 6 and 5 animals) and an
  unchanged heart rate. In humans the allele with less long-form mRNA goes
  with a *shorter* QRS. The mouse no longer supports the QRS mechanism; the
  direction is unexplained (`claude_arg_srl_qrs_v1`, C3). The conjecture page
  cites this paper for calcium transients only.
- **A tissue protein measurement exists, and points against "less
  sarcalumenin".** The Zenodo deposit of Assum et al. 2022 (human atrium,
  73-75 people, gene-level mass spectrometry) holds full statistics: the five
  strongest of 2,827 tests for sarcalumenin protein are variants 1.4-1.8 kb
  from the frameshift (P about 0.0008, FDR 0.31), and the haplotype with the
  frameshifted reference allele has *more* total protein. Nominal; neighbours
  only (the frameshift was not tested); allele phase inferred; forms pooled.
  Held as `claude_data_assum2022_srl_protein_v1`; used in
  `claude_arg_srl_protein_v1`, C3. It agrees in direction with the plasma
  affinity assays and not with the plasma long-form peptide. A reading that
  fits all four: less long form, more short form or total. Untested.
- **Jiao 2009** re-extracted from full text (17 Claims); the floating Claim is
  gone. No ECG data; sedentary knockout hearts already have SERCA2a at 74%.
- **Shimura 2008** re-extracted from the full article by claude (Fable 5.2),
  on Dexter's instruction, after the first reader was stopped: 10 Claims, 22
  Grounds, 3 Assumptions. The publication Artifact holds the PubMed abstract
  and 22 short quoted passages (375 words), not the article. Isoforms are
  never mentioned; half-life 2.8 against 4.6 days, n = 3, no test; no ECG;
  three internal inconsistencies recorded in `extraction_method`.
  **Before any sharing:** the Yoshida and Jiao publication Artifacts still
  hold whole cleaned article text and should be cut to passages the same way.
- **Fang et al. 2025** (GTEx, five tissues including left ventricle): the
  preprint text does not name the gene; results are to be distributed through
  the GTEx Portal, not searched. The third atrial file (protein-to-mRNA
  ratio) arrived afterwards: the same variants are the strongest there too
  (P = 0.00017, same sign), while the regression-adjusted analysis shows
  nothing below P = 0.001; whether the effect is beyond mRNA is not settled.

More for the spec list: an Assumption bears on exactly one Claim (ASM-2),
which forces an arbitrary placement when a premise underlies several; an
Analysis that screens a search by hand has no script to hold, only a
`procedure`; content pinned by digest at a remote URL (ATTR-10) cannot be
rechecked without downloading it again, here 0.8 GB a file.
