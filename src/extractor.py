# -*- coding: utf-8 -*-
"""extractor.py -- Fully-inductive (variant floor = 1) n-gram and single-slot p-frame
extraction strictly inside sentence/punctuation segments, retaining exact token-span
provenance and authentic punctuated sentence concordances.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Sequence, Set, Tuple

from .segmenter import CorpusDoc, Segment, Token


@dataclass
class FrameRecord:
    side: str
    n: int
    frame: str
    slot_pos: int
    slot_position: str          # 'initial' | 'medial' | 'final'
    occurrences: int
    n_fillers: int
    ttr: float                  # VPR = n_fillers / occurrences
    ttr_band_gb: str            # Gray & Biber (2013): fixed (<0.30), variable (0.30-0.70), highly variable (>0.70)
    top_filler: str
    top_filler_freq: int
    top_filler_share: float     # Predictability (Biber, 2009; Garner, 2016)
    pred_band_garner: str       # Garner (2016): >0.75, 0.50-0.75, 0.25-0.50, <=0.25
    h_norm: float               # Normalised Shannon entropy (AntGram / Wu, 2024)
    doc_range: int
    freq_per_100k: float
    cross_comma_occ: int
    cross_comma_pct: float
    comma_positions: Dict[int, int]
    fillers: Counter
    spans: Set[Tuple[int, int, int]]       # exact (doc_idx, seg_idx, tok_idx_in_seg)
    concordances: List[Tuple[str, str, str]]  # (filler, filename, highlighted_original_sentence)


def entropy_norm(counts: Sequence[int]) -> float:
    vals = [c for c in counts if c > 0]
    tot = sum(vals)
    if tot <= 0 or len(vals) <= 1:
        return 0.0
    h = -sum((c / tot) * math.log2(c / tot) for c in vals)
    return h / math.log2(len(vals))


def gb_ttr_band(ttr: float) -> str:
    if ttr <= 0.30:
        return "fixed"
    if ttr <= 0.70:
        return "variable"
    return "highly variable"


def garner_pred_band(pred: float) -> str:
    if pred > 0.75:
        return "highly predictable"
    if pred > 0.50:
        return "predictable"
    if pred > 0.25:
        return "unpredictable"
    return "highly unpredictable"


def format_concordance(doc: CorpusDoc, seg: Segment, start_i: int, n: int, window_chars: int = 95) -> str:
    """Return an authentic, punctuated excerpt from the original text with the matched n-gram bracketed."""
    c0 = seg.tokens[start_i].char_start
    c1 = seg.tokens[start_i + n - 1].char_end
    txt = doc.raw_text
    left_bound = max(0, c0 - window_chars)
    right_bound = min(len(txt), c1 + window_chars)
    # Snap nicely to whitespace or sentence boundary so words aren't chopped mid-word
    if left_bound > 0:
        sp = txt.find(" ", left_bound, c0)
        if sp != -1:
            left_bound = sp + 1
    if right_bound < len(txt):
        sp = txt.rfind(" ", c1, right_bound)
        if sp != -1:
            right_bound = sp
    left = txt[left_bound:c0].replace("\n", " ↵ ")
    mid = txt[c0:c1].replace("\n", " ↵ ")
    right = txt[c1:right_bound].replace("\n", " ↵ ")
    prefix = "…" if left_bound > 0 else ""
    suffix = "…" if right_bound < len(txt) else ""
    return f"{prefix}{left}【{mid}】{right}{suffix}"


def extract_frames_for_corpus(
    docs: List[CorpusDoc],
    side: str,
    lengths: Sequence[int] = (4, 5, 6),
    *,
    min_frame_freq: int = 8,
    min_doc_range: int = 5,
    min_variants: int = 2,
    variant_floor: int = 1,
    max_concordances: int = 5,
) -> Tuple[Dict[int, List[FrameRecord]], dict]:
    """Extract all single-slot p-frames strictly inside segments."""
    total_valid_tokens = sum(
        1 for d in docs for seg in d.segments for t in seg.tokens if t.is_valid
    )
    total_raw_tokens = sum(
        len(seg.tokens) for d in docs for seg in d.segments
    )
    doc_by_idx = {d.doc_idx: d for d in docs}
    seg_lookup: Dict[Tuple[int, int], Segment] = {
        (d.doc_idx, seg.seg_idx): seg for d in docs for seg in d.segments
    }

    summary = {
        "side": side,
        "docs": len(docs),
        "total_raw_tokens": total_raw_tokens,
        "total_valid_tokens": total_valid_tokens,
        "by_length": {},
    }
    records_by_n: Dict[int, List[FrameRecord]] = {}

    for n in lengths:
        eligible_windows = 0
        dropped_invalid_windows = 0
        ng_occ: Counter = Counter()
        ng_spans: Dict[Tuple[str, ...], List[Tuple[int, int, int, Tuple[int, ...]]]] = defaultdict(list)

        for d in docs:
            for seg in d.segments:
                toks = seg.tokens
                L = len(toks)
                if L < n:
                    continue
                for i in range(L - n + 1):
                    win = toks[i:i + n]
                    if not all(t.is_valid for t in win):
                        dropped_invalid_windows += 1
                        continue
                    eligible_windows += 1
                    key = tuple(t.text for t in win)
                    comma_gaps = tuple(g for g in range(n - 1) if win[g].comma_after)
                    ng_occ[key] += 1
                    ng_spans[key].append((d.doc_idx, seg.seg_idx, i, comma_gaps))

        # Apply variant floor (default = 1, fully inductive)
        valid_ngrams = {g: c for g, c in ng_occ.items() if c >= variant_floor}

        # Group into single-slot frames
        frame_fillers: Dict[Tuple[int, Tuple[str, ...]], Counter] = defaultdict(Counter)
        frame_ngrams: Dict[Tuple[int, Tuple[str, ...]], List[Tuple[str, ...]]] = defaultdict(list)

        for g, c in valid_ngrams.items():
            for sp in range(n):
                sk = g[:sp] + ("*",) + g[sp + 1:]
                fk = (sp, sk)
                frame_fillers[fk][g[sp]] += c
                frame_ngrams[fk].append(g)

        recs: List[FrameRecord] = []
        for (sp, sk), fillers in frame_fillers.items():
            occ = sum(fillers.values())
            if occ < min_frame_freq or len(fillers) < min_variants:
                continue

            docs_seen: Set[int] = set()
            spans: Set[Tuple[int, int, int]] = set()
            comma_occ = 0
            comma_pos_counter: Counter = Counter()
            # Keep sample occurrences indexed by filler so concordances reflect dominant fillers
            occ_by_filler: Dict[str, List[Tuple[int, int, int]]] = defaultdict(list)

            for g in frame_ngrams[(sp, sk)]:
                fl = g[sp]
                for doc_idx, seg_idx, tok_i, cgaps in ng_spans[g]:
                    docs_seen.add(doc_idx)
                    spans.add((doc_idx, seg_idx, tok_i))
                    if cgaps:
                        comma_occ += 1
                        for gp in cgaps:
                            comma_pos_counter[gp] += 1
                    if len(occ_by_filler[fl]) < 3:
                        occ_by_filler[fl].append((doc_idx, seg_idx, tok_i))

            if len(docs_seen) < min_doc_range:
                continue

            top_f, top_c = fillers.most_common(1)[0]
            ttr = len(fillers) / occ
            pred = top_c / occ
            hn = entropy_norm(list(fillers.values()))
            pos_label = "initial" if sp == 0 else ("final" if sp == n - 1 else "medial")

            # Build up to max_concordances authentic punctuated sentences across top fillers (preferring distinct docs)
            concs: List[Tuple[str, str, str]] = []
            used_docs: Set[int] = set()
            for fl, _cnt in fillers.most_common(max_concordances * 2):
                for doc_idx, seg_idx, tok_i in occ_by_filler[fl]:
                    if doc_idx in used_docs and len(occ_by_filler) > 1:
                        continue
                    d = doc_by_idx[doc_idx]
                    seg = seg_lookup[(doc_idx, seg_idx)]
                    concs.append((fl, d.filename, format_concordance(d, seg, tok_i, n)))
                    used_docs.add(doc_idx)
                    break
                if len(concs) >= max_concordances:
                    break
            # Fallback if single filler dominated and we still have room
            if len(concs) < min(3, occ):
                for fl, _cnt in fillers.most_common(3):
                    for doc_idx, seg_idx, tok_i in occ_by_filler[fl]:
                        d = doc_by_idx[doc_idx]
                        seg = seg_lookup[(doc_idx, seg_idx)]
                        snip = format_concordance(d, seg, tok_i, n)
                        if all(x[2] != snip for x in concs):
                            concs.append((fl, d.filename, snip))
                        if len(concs) >= min(3, occ):
                            break
                    if len(concs) >= min(3, occ):
                        break

            recs.append(FrameRecord(
                side=side,
                n=n,
                frame=" ".join(sk),
                slot_pos=sp,
                slot_position=pos_label,
                occurrences=occ,
                n_fillers=len(fillers),
                ttr=round(ttr, 4),
                ttr_band_gb=gb_ttr_band(ttr),
                top_filler=top_f,
                top_filler_freq=top_c,
                top_filler_share=round(pred, 4),
                pred_band_garner=garner_pred_band(pred),
                h_norm=round(hn, 4),
                doc_range=len(docs_seen),
                freq_per_100k=round(occ / total_valid_tokens * 1e5, 4),
                cross_comma_occ=comma_occ,
                cross_comma_pct=round(comma_occ / occ, 4),
                comma_positions=dict(comma_pos_counter),
                fillers=fillers,
                spans=spans,
                concordances=concs,
            ))

        recs.sort(key=lambda r: (-r.occurrences, -r.doc_range, r.frame))
        records_by_n[n] = recs
        summary["by_length"][str(n)] = {
            "eligible_windows": eligible_windows,
            "dropped_invalid_windows": dropped_invalid_windows,
            "distinct_ngrams": len(valid_ngrams),
            "qualifying_frames_all_slots": len(recs),
            "qualifying_initial": sum(1 for r in recs if r.slot_position == "initial"),
            "qualifying_medial": sum(1 for r in recs if r.slot_position == "medial"),
            "qualifying_final": sum(1 for r in recs if r.slot_position == "final"),
        }

    return records_by_n, summary
