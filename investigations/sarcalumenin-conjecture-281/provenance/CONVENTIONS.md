# End-to-end test: sarcalumenin. Conventions

Claude (Fable 5.2, thesis session), 2026-12-18. Decided by Dexter: the test
case is conjecture 281 of Anthropic's *Genome Gazing* catalog,
<https://conjectures.claude.com/genome-gazing/281>.

The test runs one hypothesis through the whole of SAL-0.1 (tag
`sal-0.1-candidacy`, `symposium` commit `3fce03e`): a library from the
literature, public data, a task-specific model, Arguments and a verdict.

## Folders

| Folder | Holds | Committed |
| --- | --- | --- |
| `sources/` | Cached text of the conjecture page and of papers | No (ignores itself) |
| `pulls/` | The queries sent to public resources and the exact bytes returned | Yes |
| `collection/` | The Artifacts, one JSON file each, and `manifest.json` | Yes, except `*_pub_*` |
| `scripts/` | Programs that build or check Artifacts | Yes |

## The collection

- `collection_id`: `sal-e2e-sarcalumenin-2026`. Every Artifact carries it.
- `specification_version`: `SAL-0.1`.
- Publishers: `claude` (Claude Fable 5.2, the thesis session) and `opus`
  (Claude Opus 5.5 subagents, readers and extractors). `published_by` is
  `@claude` or `@opus`.
- `created` is `null`: nothing here is published to a service, so each file
  is a submission (ART-6).
- File name = Artifact `name` + `.json`. Names: `<publisher>_<kind>_<subject>_v1`,
  where kind is `pub`, `arg`, `data`, `analysis` or `model`.
- Inside the collection an address uses the member's name: `@opus_pub_pmid_15569689_v1`.
  No Reference is needed. Content outside the Artifacts (the pulls) is pinned
  by `content_digest` on the Content Object (ATTR-10).

## File shape

```json
{
  "artifact": { "name": "...", "type": "...", "specification_version": "SAL-0.1",
                "collection_id": "sal-e2e-sarcalumenin-2026",
                "published_by": "@opus", "created": null, "title": "...", "...": "..." },
  "objects": [ { "name": "...", "type": "...", "...": "..." } ],
  "relationships": [ { "rel": "grounded_by", "source": "C1", "target": "G1" } ]
}
```

## A publication (`ScientificPublication`)

- Required: `authors` (list of strings, all authors, as PubMed gives them),
  `import_method` (where the text came from, on what date, what was kept),
  `title`, `description` (`PMID … | PMCID … | DOI …`).
- `text`: the article text that was obtained (full text where PubMed Central
  has it, otherwise the abstract). Say which in `import_method`.
- One Content Object, `name` `text_span`, `groundable` true,
  `addressing_method`: `quote="<exact passage>"`, with `&nth=N` for a repeated
  passage, counting from 1. `location`: the DOI URL. `access_method`: how to
  get it.
- These files hold publishers' text. They are not committed and not
  redistributed.

## An extracted Argument

- `extracted_from`: the publication's address. `authors`: the paper's authors.
- `extraction_method`: what was read (full text or abstract only), and how
  far the structure is the authors' own.
- The Argument renders the **authors'** reasoning (ARG-20 to ARG-26). The
  extractor adds nothing of its own; anything the extractor must supply to
  make a step legible is marked `[Extractor note]` where it sits.
- A Ground's `citation` is
  `@<pub>.text#text_span.quote="<exact passage from the text property>"`.
  The passage must occur in `text` exactly, character for character. Keep
  each quoted passage short: one sentence or less.
- A premise the authors take from earlier work, where that work is not in
  this collection, is an Assumption whose `rationale` names the authors'
  reference (GRD-7, ARG-26).
- Every Claim has a basis (CLM-2) and a `scope`. A Ground bears on exactly
  one Claim (GRD-2).
- Partial extraction is permitted (ARG-25): extract what bears on
  sarcalumenin's role, and say what was left out.
