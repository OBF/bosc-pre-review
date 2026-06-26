# data/

This directory contains reference data used by the `bosc-pre-review` skill.

## bosc-abstracts-accepted.tsv

Historical BOSC abstract submissions, 2022–2025. Used by the R3 (Fresh) rubric to check whether a project has been previously presented at BOSC.

Columns: `Year`, `Abstract #`, `Title`, `Authors`, `Decision`

The Decision column includes `Long talk`, `Short talk`, `Poster`, and `Rejected`. For R3 purposes, only non-rejected abstracts represent prior BOSC presentations.

## abstracts/ — PDF files (not in repo; download separately)

Full-text PDFs of prior BOSC abstract submissions are needed for detailed R3 comparisons when a keyword match is found in `bosc-abstracts-accepted.tsv`.

**To download:** Obtain `Abstracts-BOSC2022-2025.tar.gz` from the BOSC pre-review Google Drive folder and extract it here:

```
cd data/
tar xzf Abstracts-BOSC2022-2025.tar.gz
```

Expected directory structure after extraction:

```
data/abstracts/
  ISMB_2022_Abstracts_submissions_6-776_2022-04-30_1651277238/
  ISMB_ECCB_2023_Abstracts_submissions_15-1422_2023-05-31_1685568316/
  ISMB_2024_submissions_355-1570_2026-03-15 05_37_46/
  ISMB_ECCB_2025_submissions_518-2111_2025-04-26_1745703425/
```

The skill will still work without the PDFs — R3 will rely on title matching only, without being able to compare abstract body text.
