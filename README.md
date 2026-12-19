# pframe-pipeline

Reproducible, sentence-bounded, variant-floor-free (`floor = 1`) phrase-frame (p-frame) extraction, true token-span `>= 90%` subsumption removal, raw-text verification, literature benchmarking, and color-coded candidate review workflow for comparing human-authored and AI-generated academic research article conclusions.

## Why This Pipeline Exists

Standard n-gram/p-frame tools such as `kfNgram` (when run with `optPunc = 3` / `floor = 3`) suffer from two well-known artefacts in academic corpora:

1. **Cross-sentence / cross-bracket splices**: stripping periods and parentheses into whitespace merges consecutive sentences or parenthetical citations into non-existent multi-word sequences (e.g., `and * at the same time` across a period).
2. **Variant-floor truncation & wildcard-only deduplication**: imposing a variant frequency floor (`floor = 3`) truncates low-frequency slot fillers and distorts TTR/VPR (Forsyth & Grabowski, 2015; Yan et al., 2024), while string-level wildcard alignment misses shorter frames subsumed inside longer frames at shifted slot offsets.

`pframe-pipeline` resolves these issues with full character-span provenance back to the original corpus texts.

## Methodological Alignment

Every rule in this pipeline maps directly to published corpus-phraseology scholarship:

| Stage | Implementation | Scholarly Precedent |
|---|---|---|
| **1. Boundary Isolation** | Strict isolation across documents, paragraphs, sentence-ending punctuation (`. ? ! ;`), colons, brackets/parentheses, dashes, and quotes, with protection for standard academic abbreviations (`et al.`, `e.g.`, `i.e.`, `vs.`, `cf.`, `p.`, `pp.`, `U.S.`, etc.). | Gray & Biber (2013, p. 112); Lu, Yoon & Kisselev (2018, §2.1); Shao (2023, §4.2); Yan et al. (2024, pp. 1694–1695) |
| **2. Comma-Crossing Tracking & Sensitivity** | Primary run tracks exact intra-sentential comma-crossing percentages per frame; an automatic sensitivity check re-runs extraction under strict all-punctuation splitting (excluding all commas). | Wu (2024, App. Table 5) vs. Gray & Biber (2013, p. 112) & Yan et al. (2024, p. 1695) |
| **3. Variant Floor = 1** | No minimum frequency floor on slot fillers (`floor = 1`); recurrence enforced at the frame level (`freq >= 8`, ≈ 40 pmw; `range >= 5` texts; `variants >= 2`). | Gray & Biber (2013, pp. 113–116); Forsyth & Grabowski (2015); Lu et al. (2018); Yan et al. (2024) |
| **4. UK/US Orthographic Consolidation** | Consolidates unambiguous US/UK academic spelling pairs (e.g., `generalize/generalise`, `behavior/behaviour`, `modeling/modelling`) with a complete merge log (`outputs/spelling_merges.csv`), avoiding surname collisions. | Garner (2016, p. 39); Chen (2023, §3.6) |
| **5. Slot Policy & Sensitivity** | Primary run excludes initial-slot frames and retains medial + final slots; automatic sensitivity analysis checks medial-only lists across both boundary regimes (4 regimes total). | Lu et al. (2018, §2.2.1) & Wu (2024, §4.3.1) vs. Römer (2010), Garner (2016), Chen (2023) |
| **6. True Token-Span `>= 90%` Subsumption** | Top-down (`n = 6 -> 5 -> 4`) token-span containment check removing shorter frames whose actual corpus spans fall `>= 90%` inside a single longer retained frame, regardless of wildcard offset. | Appel et al. (2024, p. 4); Lu et al. (2018, §2.2.2); Garner (2016, p. 39) |
| **7. Three-Tier Human Review Prescreening** | Flags candidates as **GREEN** (clear keep), **RED** (borderline for joint human adjudication, with authentic punctuated concordances and published-literature hits), and **GRAY** (textbook exclusions). | Wu (2024, §4.3.2); Lu et al. (2018, §2.2.2); Shao (2023, §4.4.1–4.4.2) |

## Verified Results Summary (500 Human vs. 500 AI Linguistics Conclusions)

- **Raw-text boundary audit**: `21,088` retained candidate occurrence spans checked directly against raw `.txt` files → **`0` cross-sentence / cross-bracket / cross-paragraph violations** (all 14 legacy machine 6-word cross-sentence artefacts eliminated automatically).
- **External validity against published scholar lists**:
  - **Wu (2024) CoC 5-word Top 100** (*Applied Linguistics* conclusions): **Human = 48** exact matches (57 in top-150 review pool; median TTR `0.8125` vs. Wu's `0.84`) vs. **Machine = 3**.
  - **Gray & Biber (2013) Table A1 4-word Academic Prose (52 medial frames)**: **Human = 29** exact matches (41 in review pool) vs. **Machine = 8**.
  - **Shao (2023) WMTC 5-word conclusions**: **Human = 25** exact matches (31 in review pool) vs. **Machine = 0**.
- **Four-regime methodological sensitivity**: Human median TTR substantially exceeds Machine median TTR (and Machine predictability substantially exceeds Human) across **all 4 combinations** of boundary mode (`sentence_major` vs. `strict_all_punct`) × slot policy (`exclude_initial` vs. `medial_only`) and across all three frame lengths (`n = 4, 5, 6`).

## Repository Structure

```text
pframe-pipeline/
├── config/
│   └── pipeline_config.json          # Paths, thresholds, boundary & slot parameters
├── src/
│   ├── segmenter.py                  # Sentence/bracket-bounded tokeniser + UK/US normaliser
│   ├── extractor.py                  # floor=1 4/5/6-gram & p-frame extractor with raw spans
│   ├── dedupe_and_prescreen.py       # True token-span >=90% subsumption & GREEN/RED/GRAY prescreener
│   ├── verify_segmentation.py        # 6-gate raw-text verification audit & legacy diff
│   ├── benchmark_literature.py       # Cross-literature overlap & 4-regime sensitivity check
│   └── export_review_excel.py        # 6-sheet dynamic-row-height review Excel generator
├── docs/
│   ├── segmentation_and_filtering_protocol.md   # Plain-style Chapter 4 extraction & filtering notes
│   ├── literature_screening_narrative_survey.md # 15-study verbatim survey of how scholars write screening methods
│   ├── segmentation_verification_report.md      # Raw-text 0-violation check & legacy-508 diff
│   └── literature_benchmark_report.md           # Cross-study overlap & 4-regime sensitivity
├── outputs/
│   ├── candidates_prescreened_all.csv
│   ├── subsumed_90pct_trace.csv
│   ├── spelling_merges.csv
│   ├── segmentation_audit.json
│   ├── literature_benchmark_stats.json
│   ├── pipeline_summary.json
│   └── 候选短语切分与清洗核对表_2026-12-19.xlsx
├── run_pipeline.py                   # One-command reproducible pipeline runner
└── README.md
```

## Quick Start

1. Install Python 3.10+ with `openpyxl` (`pip install openpyxl`).
2. Update corpus paths in `config/pipeline_config.json` to point to your local plain-text conclusion folders.
3. Run the full pipeline:

```bash
python run_pipeline.py
```

## Data & Copyright Governance

Raw copyrighted journal articles and source PDFs are intentionally **excluded** from this repository (see `.gitignore`). Only code, reproducible configuration, aggregated candidate tables, audit logs, and methodological verification reports are tracked in Git.
