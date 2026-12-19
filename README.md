# SAL investigations

Start at [SAX](https://dexterpratt.github.io/sax/) or choose a draft. These agent-built research examples have not undergone expert review.

- [Sarcalumenin](investigations/sarcalumenin-conjecture-281/AGENT-GUIDE.md) · independently test [Anthropic’s Claude Conjectures, Genome Gazing #281](https://conjectures.claude.com/genome-gazing/281). Examine public data and a pathway model before reading the assessment.
- [SOX5](investigations/sox5/AGENT-GUIDE.md) · trace a single figure comparison across two repositories.

Optional for maintainers and reviewers who choose to run code after inspection. Agents can read the evidence without executing scripts. For offline verification, clone [sax-library](https://github.com/dexterpratt/sax-library) beside this checkout and check out library commit `6573b19b51c7821779b907b731d497fa513d1897`. Run the investigation's verify.py using Python 3 with assertions enabled. The checks use local copies and do not revalidate remote data.
