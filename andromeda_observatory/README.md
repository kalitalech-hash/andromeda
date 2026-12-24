# Andromeda Observatory v0.1

Scheduled exploratory monitoring of two existing repository snapshots, with no paid API or LLM and no publisher requests. This is not a live literature feed. It detects lexical patterns and generates template-based research leads requiring human review.

## Operation

- Weekly on Mondays at 05:23 UTC, on relevant pushes to main, and manual Actions dispatch. Pull requests changing the module run a read-only check.
- Standard ubuntu-latest runner, ten-minute timeout, no secrets and read-only repository token.
- Open Actions → Andromeda Observatory → run → Summary; download the report, JSON and methods note as an artifact (30-day retention; archive locally if needed).
- Public repository: outputs are public aggregate signals, never raw titles, abstracts or records. Confirm rights for derived outputs before merging.
- GitHub schedules can be disabled after 60 days without repository activity. Schedule starts only on default branch.
- Local: python3 -m unittest discover -s andromeda_observatory -p 'test_*.py'; python3 andromeda_observatory/observatory.py --out observatory-run-001

## Method

The exact input paths are in observatory.py. Core uses its existing ART-only table; Worldcorpus uses the QA analysis-candidate title table, not a confirmed identical article-type cohort. Title-only common layer. No original data are changed. Changes to other corpus files trigger recomputation but do not change results unless selected input tables change. Input hashes and commit allow comparisons between runs; no automated historical diff yet.

Exploratory comparison uses fixed 2005–2014 and 2015–2025 windows, equal weights for journals with at least 30 records per period and at least one usable title per year in both windows. These are provisional design choices. Lexical unigrams and adjacent bigrams are counted once per title, with a small explicit stoplist. Minimum combined support 20 and presence in at least two eligible journals. Rank absolute percentage-point differences. Pooled co-presence among the 50 most frequent eligible terms, minimum 20 joint titles, excludes overlapping words, ranks by lift. These are not semantic concepts, significance tests or proof of coverage. Co-presence can be confounded by journal and era. Cross-corpus contrasts need harmonized eligibility and overlap audit. Research leads are deterministic question templates, not evidence of novelty.

Outputs: report.md, summary.json (input hashes, commit, Python version, QA counts, denominators, eligible/excluded journals, lexical metrics and candidate questions), methods.md. Logs contain no individual source records. Future versions may add snapshot diffs, additional lexical audits, semantic mapping under human approval, and optional model synthesis.

Human approval required before adopting concepts, interpreting results, changing source policy or publishing findings. See ../agents.md and ../SCRAPING_POLICY.md.
