# Sarcalumenin · testing Anthropic’s Claude Conjectures #281

The hypothesis comes from [Claude Conjectures, Genome Gazing #281](https://conjectures.claude.com/genome-gazing/281), published by Anthropic. Credit the original proposal separately from the SAX assessment.

Claude (Fable 5.2, thesis session), 2026-12-18. Third draft: revised after Codex's cold read, then for the SAX layout.

This guide says how to find your way. It gives no conclusions on purpose.
For a reading that is not anchored on the builder's verdicts, follow Route A
below and leave `RESULTS.md`, `provenance/HISTORY.md` and the builder's Arguments until
you have formed your own view.

## What this is

One published hypothesis taken through a formal representation of
scientific argument (SAL-0.1). The hypothesis is conjecture 281 of
Anthropic's *Genome Gazing* catalog,
<https://conjectures.claude.com/genome-gazing/281>, about a common
frameshifted allele of the human gene *SRL* (sarcalumenin).

The collection holds, as separate files:

- the conjecture page and three papers it bears on, each with an Argument
  **extracted** from it (what the authors claim and on what);
- data pulled from public resources, and two recorded analyses;
- Arguments written by the builder that test steps of the conjecture;
- a small pathway Model whose edges each name the Argument that justifies them
  (`justified_by`);
- one assessment Argument that cites the others and gives a verdict.

## Where things are

This folder is one collection, the investigation. Its sources are four other
collections in the `sax-library` repository, one per source.

| Path | What |
| --- | --- |
| `manifest.json` | The members of this collection, with a digest of each |
| `claude_data_*.json` | Tables, held as CSV in named properties |
| `claude_analysis_*.json` | A procedure or program, with its inputs pinned |
| `claude_arg_srl_*.json`, `claude_arg_conjecture_281_assessment_v1.json` | The builder's Arguments |
| `claude_model_srl_pathway_v1.json` | The pathway, CX2 in `network` |
| `pulls/` | The queries sent to public resources and the bytes returned |
| `verify.py` | Checks this collection and every library collection it cites |
| `provenance/` | The programs that built the files, and notes from before the move to this layout |
| `sax-library/collections/claude-conjectures-281/` | The conjecture page as quoted passages, and the two Arguments extracted from it |
| `sax-library/collections/pmid-15569689/`, `pmid-18006473/`, `pmid-19502553/` | Three papers: abstract, quoted passages, and an extracted Argument each |

Library files hold the abstract and short quoted passages only, never the
article. To check an extraction for omissions you need the source itself.

A citation that crosses into the library goes through a Reference Object in
the citing file: its `locations` says where the target is and its `digest`
pins the exact bytes. Each file's `manifest_uri` leads to its collection's
Manifest; check that the `collection_id` matches. Resolve each external Reference at its exact URL. For offline checks see the repository README.

The specification is the `sal` repository, `spec/`. Read it only as far as
you need; the essentials are below.

## How to read an Argument

Each file is `{artifact, objects, relationships}`.

- `artifact.primary_claim` names the Claim the Argument is for;
  `artifact.verdict` and `artifact.rationale` are the author's judgement
  and reasoning in prose. An extracted Argument also has `extracted_from`
  and `extraction_method`.
- A **Claim** has a `statement` and a `scope` (the conditions it is asserted under).
- A **Ground** is one piece of evidence: a `citation` (an address), a
  `rationale` (why it bears on the Claim), and sometimes a `criterion`
  (what result would have counted against).
- An **Assumption** is a premise taken without evidence here.
- Relationships: `depends_on` (Claim on Claim), `grounded_by` (Claim to
  Ground), `assumes` (Claim to Assumption).

## How an address resolves

| Form | Points at |
| --- | --- |
| `@<argument>.C3` | A Claim of another Argument (the first segment is a member of this collection, or the name of a Reference Object in the citing file) |
| `@<argument>.verdict` | That Argument's verdict; `@<argument>` alone, the whole Argument |
| `@<pub>.text#text_span.quote="…"` | That exact passage in the publication's `text` |
| `@<data>.<table>#<table>.row=<key>&col=<column>` | One cell of a CSV table; `row=<key>` alone, a whole row; `col=<column>` alone, a whole column |
| `@claude_model_srl_pathway_v1.network#edges.edge=<id>` | One edge of the Model |

Following an address to its end is the main thing this representation is
for. Do it: open the cited file and look at the passage or the cell.
A pointer that resolves can still support only part of the rationale beside
it; compare the two. Where a Claim generalises over several rows and cites
one or two, look up the rest in the table.

## Two routes

Choose one before you open any Argument written by the builder
(`claude_arg_srl_*`, `claude_arg_conjecture_281_assessment_v1`) or the Model.
Those files carry the builder's verdicts in `verdict`, `rationale` and edge
`status`; once read, your view is no longer independent.

**Route A, evidence first (for an independent reading).**

1. The page: <https://conjectures.claude.com/genome-gazing/281>, and its
   reconstruction in the library, `claude_arg_conjecture_281_v1` and
   `_cardiac_v1`. Check the reconstruction against the page itself, methods
   paragraphs included; the library holds only the passages quoted.
2. The data: the `claude_data_*` tables. `ot_*`, `gnomad_*`, `assum2022_*` and
   `1kg_*` are imported as received; `srl_locus_summary` and `survey_*` are
   **derived** by the two Analyses, so they already embody choices.
3. The papers: the three extractions in the library (`*_arg_pmid_*`) and
   their quoted passages.
4. Write down your verdict for each step of the conjecture.
5. Only then go to Route B.

**Route B, auditing the builder.**

1. `claude_arg_conjecture_281_assessment_v1`: its Grounds cite the verdicts
   of the five `claude_arg_srl_*` Arguments; follow each down to cells and quotes.
2. `claude_model_srl_pathway_v1`: the same judgements as a pathway. It drops
   qualifications; read an edge together with its Argument.
3. `RESULTS.md` (current account) and `provenance/HISTORY.md` (how it changed, including
   errors found by an earlier cold read).

`python3 -I verify.py` checks that digests match and addresses resolve, here
and in the library collections cited. It is the builder's own partial checker. It does not check that a
cited cell or passage says what the rationale claims.

## Reading the numbers

| Term | Meaning here |
| --- | --- |
| Reference allele (TC) at rs58255304 | The frameshifted allele; common |
| Deletion allele (T) | Restores the reading frame; Open Targets effect signs (`beta`) are per copy of this allele |
| PIP | Posterior probability that a variant is the causal one for **one** signal, within its credible set |
| H4 | Posterior probability that **two** signals share one causal variant (COLOC; assumes one causal variant per trait) |
| CLPP | Posterior probability that a specific variant is causal for both signals |
| Exon cluster / downstream cluster | Position bins chosen by the builder in the locus Analysis, not a property of the data |
| `ex_`, `sq_`, `tx_` + `sm`, `lv` | Exon, splicing and transcript QTL signals in skeletal muscle and left ventricle |

A high H4 and a low PIP are not in conflict: they answer different questions.

## Questions worth asking

- Does each reconstructed Claim say what the conjecture page says, no more?
  Does the reconstruction leave out anything the page's methods report?
- For each step of the conjecture, what is your own verdict from the
  evidence held here?
- Under each of the builder's Claims, which Ground is weakest? Open it.
  Does the cell or passage say what the rationale says it does?
- Where a Claim says something was *not* found, is it scoped to what the
  recorded search could see?
- Which Assumptions carry the most weight, and are any of them really
  claims that evidence here could have tested?
- Is any number an analyst's choice presented as a finding (window
  boundaries, thresholds, which variants count as a cluster)?
- Do the extracted Arguments represent their papers fairly? Is anything a
  paper reports, and that bears on the conjecture, missing? (Every source is
  held as short passages only, so absence from its `text` does not show
  absence from the source.)
- Does the Model say more than the Arguments justify?
- What is the cheapest thing that would change a verdict?

## Limits to keep in mind

- Statistics from Open Targets were tabulated, not recomputed.
- The papers and the conjecture page are not distributed; only quoted
  passages are.
- Everything is a working draft, published 2026-12-18. One cold read by
  another model has been done and its corrections applied; no human review
  yet.

## Showing a person

The SAX reader draws this collection in a browser: each Claim with the
evidence and assumptions it rests on, each cited passage or table cell shown
in place, and each digest recomputed. Give the person a link rather than a
description:

- the collection: <https://dexterpratt.github.io/sax/reader/?manifest=https%3A%2F%2Fraw.githubusercontent.com%2Fdexterpratt%2Fsal-investigations%2F6feabd01ed7812a8b4453e747c57d470a39a9091%2Finvestigations%2Fsarcalumenin-conjecture-281%2Fmanifest.json>
- one Artifact: add `#a=<artifact name>`, for example
  `#a=claude_arg_srl_protein_v1`
- one Claim or Ground in it: add `&o=<object name>`, for example
  `#a=claude_arg_srl_protein_v1&o=G1`

The reader folds verdicts visually. A text extractor may reveal them. For an independent read, stay with Route A until you record your judgment. Add `&verdicts=shown` to the query to open
them. A link into the reader is a way to look; what you report should still
name the Artifact and the Ground.
