# -*- coding: utf-8 -*-
"""run_pipeline.py -- One-command reproducible runner for sentence-bounded p-frame
extraction, true token-span >=90% subsumption removal, raw-text verification,
literature benchmarking, and color-coded human-review Excel generation.
"""
from __future__ import annotations

import csv
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from src.benchmark_literature import run_literature_benchmark
from src.dedupe_and_prescreen import compute_span_subsumption, prescreen_candidates
from src.export_review_excel import export_candidate_review_excel
from src.extractor import extract_frames_for_corpus
from src.segmenter import load_and_segment_corpus, normalise_spelling_uk
from src.verify_segmentation import run_raw_text_verification


def norm_frame_uk(frame: str) -> str:
    return " ".join("*" if w == "*" else normalise_spelling_uk(w)[0] for w in frame.split())


def main():
    cfg_path = os.path.join(ROOT, "config", "pipeline_config.json")
    cfg = json.load(open(cfg_path, encoding="utf-8"))

    out_dir = os.path.join(ROOT, "outputs")
    docs_dir = os.path.join(ROOT, "docs")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(docs_dir, exist_ok=True)

    # Load legacy 508 frame set for transparent before/after comparison
    legacy_set = set()
    legacy_path = cfg["literature_benchmarks"]["legacy_508_lists"]
    if os.path.exists(legacy_path):
        leg = json.load(open(legacy_path, encoding="utf-8"))
        for k, rows in leg.items():
            side, n_str = k.split("|")
            for r in rows:
                legacy_set.add((side, int(n_str), norm_frame_uk(r["frame"])))

    docs_by_side = {}
    seg_audits = {}
    ext_summaries = {}
    retained_by_side = {}
    dropped_by_side = {}
    decisions_by_side = {}

    for side in ("human", "machine"):
        print(f"\n[1/5] Segmenting {side} corpus ({cfg['corpora'][side]['dir']})...", flush=True)
        docs, audit = load_and_segment_corpus(
            cfg["corpora"][side]["dir"],
            split_on_commas=cfg["segmentation"]["split_on_commas"],
            exclude_numerals=cfg["segmentation"]["exclude_numerals"],
            preserve_linguistic_codes=cfg["segmentation"]["preserve_linguistic_codes"],
            linguistic_codes=cfg["segmentation"]["linguistic_codes"],
            exclude_non_ascii_tokens=cfg["segmentation"]["exclude_non_ascii_tokens"],
            normalize_uk_us_spelling=cfg["segmentation"]["normalize_uk_us_spelling"],
        )
        docs_by_side[side] = docs
        seg_audits[side] = audit
        print(f"      docs={audit['files']}, segments={audit['total_segments']:,}, valid_tokens={audit['valid_tokens']:,}, spelling_merges={sum(audit['spelling_merges'].values())}")

        print(f"[2/5] Extracting floor=1 p-frames for {side}...")
        recs_by_n, ext_sum = extract_frames_for_corpus(
            docs, side,
            lengths=cfg["extraction"]["lengths"],
            min_frame_freq=cfg["extraction"]["min_frame_freq"],
            min_doc_range=cfg["extraction"]["min_doc_range"],
            min_variants=cfg["extraction"]["min_variants"],
            variant_floor=cfg["extraction"]["variant_floor"],
            max_concordances=5,
        )
        ext_summaries[side] = ext_sum
        for n in cfg["extraction"]["lengths"]:
            info = ext_sum["by_length"][str(n)]
            print(f"      n={n}: qual_all={info['qualifying_frames_all_slots']} (init={info['qualifying_initial']}, med={info['qualifying_medial']}, fin={info['qualifying_final']})")

        print(f"[3/5] Running true token-span >=90% subsumption & prescreening for {side}...")
        ret_by_n, drop_trace = compute_span_subsumption(
            recs_by_n,
            slot_policy=cfg["selection"]["slot_policy"],
            subsumption_threshold=cfg["selection"]["subsumption_threshold"],
            review_pool_n=cfg["selection"]["review_pool_n"],
        )
        decs_by_n = prescreen_candidates(ret_by_n, legacy_set)
        retained_by_side[side] = ret_by_n
        dropped_by_side[side] = drop_trace
        decisions_by_side[side] = decs_by_n
        for n in cfg["extraction"]["lengths"]:
            ds = decs_by_n[n]
            ng = sum(1 for d in ds if d.tier == "GREEN")
            nr = sum(1 for d in ds if d.tier == "RED")
            na = sum(1 for d in ds if d.tier == "GRAY")
            nsub = sum(1 for x in drop_trace if x["n"] == n and x["reason"] == "subsumed_by_longer_frame_ge90")
            print(f"      n={n}: subsumed_ge90={nsub:2d} | review_pool={len(ds):3d} -> GREEN={ng:2d}, RED={nr:2d}, GRAY={na:2d}")

    print("\n[4/5] Running raw-text verification audit & literature benchmarking...", flush=True)
    ver_md = os.path.join(docs_dir, "segmentation_verification_report.md")
    ver_json = os.path.join(out_dir, "segmentation_audit.json")
    sp_csv = os.path.join(out_dir, "spelling_merges.csv")
    verify_report = run_raw_text_verification(
        docs_by_side, seg_audits, decisions_by_side, dropped_by_side,
        legacy_path, ver_md, ver_json, sp_csv,
    )
    print(f"      Checked {verify_report['total_checked_spans']:,} raw spans -> boundary_violations = {verify_report['boundary_violations_count']}", flush=True)

    bench_md = os.path.join(docs_dir, "literature_benchmark_report.md")
    bench_json = os.path.join(out_dir, "literature_benchmark_stats.json")
    bench_stats, lit_hits_map = run_literature_benchmark(cfg, decisions_by_side, bench_md, bench_json)
    print(f"      Wu (2024) CoC 5-word overlap: Human={bench_stats['wu_2024_comparison']['exact_overlap_clean_top100']} vs Machine={bench_stats['wu_2024_comparison']['machine_m5_overlap_with_wu']}", flush=True)
    print(f"      Gray & Biber (2013) Table A1 4-word overlap: Human={bench_stats['gb_2013_comparison']['our_h4_clean_overlap']} vs Machine={bench_stats['gb_2013_comparison']['our_m4_clean_overlap']}", flush=True)
    print(f"      Shao (2023) WMTC 5-word overlap: Human={bench_stats['shao_2023_comparison']['h5_clean_overlap_wmtc']} vs Machine={bench_stats['shao_2023_comparison']['m5_clean_overlap_wmtc']}", flush=True)

    # Export machine-readable CSVs (including literature hits)
    cand_csv = os.path.join(out_dir, "candidates_prescreened_all.csv")
    with open(cand_csv, "w", encoding="utf-8-sig", newline="") as fh:
        fields = [
            "side", "n", "rank_after_dedupe", "tier", "tier_cn", "frame", "slot_pos", "slot_position",
            "occurrences", "doc_range", "n_fillers", "ttr", "ttr_band_gb", "top_filler",
            "top_filler_freq", "top_filler_share", "pred_band_garner", "h_norm", "freq_per_100k",
            "cross_comma_occ", "cross_comma_pct", "same_n_ov_pct", "same_n_top_partner",
            "long_ov_pct", "long_top_parent", "in_legacy_508", "published_literature_hits",
            "rule_codes", "reason_cn", "scholar_ref", "top10_fillers",
            "concordance_1", "concordance_2", "concordance_3"
        ]
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for side in ("human", "machine"):
            for n in cfg["extraction"]["lengths"]:
                for d in decisions_by_side[side][n]:
                    r = d.record
                    c1 = f"[{r.concordances[0][0]}] {r.concordances[0][2]}" if len(r.concordances) > 0 else ""
                    c2 = f"[{r.concordances[1][0]}] {r.concordances[1][2]}" if len(r.concordances) > 1 else ""
                    c3 = f"[{r.concordances[2][0]}] {r.concordances[2][2]}" if len(r.concordances) > 2 else ""
                    lit_hits = " | ".join(lit_hits_map.get((n, r.frame), []))
                    w.writerow({
                        "side": side, "n": n, "rank_after_dedupe": d.rank_after_dedupe,
                        "tier": d.tier, "tier_cn": d.tier_cn, "frame": r.frame,
                        "slot_pos": r.slot_pos, "slot_position": r.slot_position,
                        "occurrences": r.occurrences, "doc_range": r.doc_range,
                        "n_fillers": r.n_fillers, "ttr": r.ttr, "ttr_band_gb": r.ttr_band_gb,
                        "top_filler": r.top_filler, "top_filler_freq": r.top_filler_freq,
                        "top_filler_share": r.top_filler_share, "pred_band_garner": r.pred_band_garner,
                        "h_norm": r.h_norm, "freq_per_100k": r.freq_per_100k,
                        "cross_comma_occ": r.cross_comma_occ, "cross_comma_pct": r.cross_comma_pct,
                        "same_n_ov_pct": d.same_n_ov_pct, "same_n_top_partner": d.same_n_top_partner,
                        "long_ov_pct": d.long_ov_pct, "long_top_parent": d.long_top_parent,
                        "in_legacy_508": int(d.in_legacy_508), "published_literature_hits": lit_hits,
                        "rule_codes": "|".join(d.rule_codes),
                        "reason_cn": d.reason_cn, "scholar_ref": d.scholar_ref,
                        "top10_fillers": ", ".join(f"{f}:{c}" for f, c in r.fillers.most_common(10)),
                        "concordance_1": c1, "concordance_2": c2, "concordance_3": c3,
                    })

    sub_csv = os.path.join(out_dir, "subsumed_90pct_trace.csv")
    with open(sub_csv, "w", encoding="utf-8-sig", newline="") as fh:
        sfields = ["side", "n", "frame", "slot_position", "occurrences", "doc_range", "n_fillers", "ttr",
                   "top_filler", "top_filler_share", "reason", "parent_n", "parent_frame", "covered_occ", "coverage"]
        w = csv.DictWriter(fh, fieldnames=sfields)
        w.writeheader()
        for side in ("human", "machine"):
            for item in dropped_by_side[side]:
                if item["reason"] == "subsumed_by_longer_frame_ge90":
                    w.writerow(item)

    print("\n[5/5] Exporting color-coded human-review Excel workbook...", flush=True)
    xlsx_path = os.path.join(out_dir, "候选短语切分与清洗核对表_2026-12-19.xlsx")
    export_candidate_review_excel(decisions_by_side, dropped_by_side, verify_report, bench_stats, lit_hits_map, xlsx_path)
    print(f"      Saved Excel: {xlsx_path}", flush=True)

    # Save overall summary json
    with open(os.path.join(out_dir, "pipeline_summary.json"), "w", encoding="utf-8") as fh:
        json.dump({
            "extraction": ext_summaries,
            "verification_boundary_violations": verify_report["boundary_violations_count"],
            "literature_benchmark_overview": {
                "wu_2024_h5_overlap": bench_stats["wu_2024_comparison"]["exact_overlap_clean_top100"],
                "wu_2024_m5_overlap": bench_stats["wu_2024_comparison"]["machine_m5_overlap_with_wu"],
                "gb_2013_h4_overlap": bench_stats["gb_2013_comparison"]["our_h4_clean_overlap"],
                "gb_2013_m4_overlap": bench_stats["gb_2013_comparison"]["our_m4_clean_overlap"],
                "shao_2023_h5_overlap": bench_stats["shao_2023_comparison"]["h5_clean_overlap_wmtc"],
            },
        }, fh, ensure_ascii=False, indent=2)
    print("\nPIPELINE COMPLETE.")


if __name__ == "__main__":
    main()
