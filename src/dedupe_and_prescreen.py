# -*- coding: utf-8 -*-
"""dedupe_and_prescreen.py -- True token-span >=90% subsumption removal and
4-criterion scholarly prescreening (GREEN / RED / GRAY) for human candidate review.

Fixes the pattern-alignment bug in legacy build_final.py (which only tested wildcard-to-wildcard
string matches and missed 20 single-parent >=90% subsumed frames). Here subsumption is computed
directly from exact (doc_idx, seg_idx, tok_idx) occurrence spans across lengths.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Set, Tuple

from .extractor import FrameRecord

# Closed-class function words (used to detect arbitrary/open final slots)
FUNCTION_TOP_WORDS: Set[str] = {
    "the", "a", "an", "to", "in", "of", "that", "and", "or", "but", "for", "on", "as",
    "by", "with", "at", "from", "into", "is", "are", "was", "were", "be", "been", "have",
    "has", "had", "we", "i", "it", "they", "this", "these", "that", "those", "their", "our",
    "its", "his", "her", "which", "who", "how", "whether", "when", "where", "if", "not",
    "also", "however", "therefore", "thus", "can", "could", "may", "might", "would", "should",
}

# Explicit Wu (2024, s. 4.3.2) & Lu et al. (2018, s. 2.2.2) textbook excluded frames
# (unambiguous cross-phrase fragments & textbook bundle+arbitrary-slot anti-examples)
EXPLICIT_GRAY_FRAGMENTS: Set[str] = {
    "of the * and the",
    "and * as well as",
    "of the * and",
    "the * and the",
    "to the * and",
    "in the * and",
    "and * in the",
    "to * in the",
    "of * in the",
    "and * of the",
    "of the * in",
    "of the * in the",
    "range of * and",
    "paper we have *",
    "study we have *",
    "light on the * of",
    "of * study is that",
    "of this study * the",
    "work would help clarify how *",
    "together * findings suggest that",
    "together these * suggest that",
    "together these findings suggest that *",
}

EXPLICIT_GRAY_BUNDLE_WILDCARD: Set[str] = {
    "on the one hand *",
    "on the other hand *",
    "at the same time *",
    "on the other hand the *",
    "at the same time the *",
    "on the * hand the",
    "at the same * the",
    "the * time the",
}

# Domain/topic words worth flagging as RED (not auto-excluded, since applied linguistics is the target discipline)
DOMAIN_CONTENT_WORDS: Set[str] = {
    "language", "languages", "linguistic", "linguistics", "applied", "english", "chinese",
    "l1", "l2", "l3", "lx", "efl", "esl", "learners", "learner", "students", "teachers",
    "teaching", "classroom", "learning", "writing", "reading", "speaking", "listening",
    "discourse", "pragmatic", "pragmatics", "semantic", "semantics", "corpus", "corpora",
    "pedagogical", "pedagogy", "proficiency", "bilingual", "multilingual", "grammar",
}

# Obligatory grammatical complement triggers immediately preceding a final '*' slot.
# When a final-slot frame ends with one of these tokens (e.g., 'the use of *', 'in order to *',
# 'the fact that *', 'need to be *', 'the relationship between *'), the final slot is syntactically
# governed rather than an arbitrary continuation after a self-contained lexical bundle.
OBLIGATORY_COMPLEMENT_TRIGGERS: Set[str] = {
    "of", "to", "in", "for", "with", "between", "into", "about", "toward", "towards",
    "from", "across", "through", "within", "among", "by", "on", "at", "upon", "as",
    "the", "a", "an", "their", "our", "its", "these", "those", "this",
    "that", "how", "whether", "which", "what", "why", "where", "when",
    "be", "been", "being", "is", "are", "was", "were", "has", "have", "had",
    "can", "could", "may", "might", "should", "would", "must", "will", "do", "does", "did",
}

# Left-truncated clause-continuation starters that often indicate fragments when not preceded by a full head
TRUNCATED_STARTERS: Set[str] = {
    "paper", "study", "work", "light", "together", "range", "understanding", "analysis",
    "findings", "conclusions", "results", "research", "limitations", "qualify",
    "not", "be", "has", "interpreted", "considered", "understood", "taken", "treated",
}


@dataclass
class PrescreenDecision:
    record: FrameRecord
    rank_after_dedupe: int
    tier: str                    # 'GREEN' | 'RED' | 'GRAY'
    tier_cn: str                 # '绿标-明确保留' | '红标-待讨论确认' | '灰标-建议剔除'
    rule_codes: List[str]
    reason_cn: str
    scholar_ref: str
    same_n_ov_pct: float
    same_n_top_partner: str
    long_ov_pct: float
    long_top_parent: str
    in_legacy_508: bool


def compute_span_subsumption(
    records_by_n: Dict[int, List[FrameRecord]],
    *,
    slot_policy: str = "exclude_initial",
    subsumption_threshold: float = 0.90,
    review_pool_n: int = 150,
) -> Tuple[Dict[int, List[FrameRecord]], List[dict]]:
    """Apply slot policy and TRUE token-span >=90% subsumption removal.

    Unlike legacy build_final.py (which required wildcard-to-wildcard string alignment),
    this checks whether a shorter occurrence span (doc, seg, i) lies inside ANY single
    longer retained frame's occurrence span (doc, seg, j) with j <= i and i+n <= j+n2.

    Iterates top-down (n=6 -> n=5 -> n=4) against the active retained review pool so
    every parent frame referenced in the trace is guaranteed to be retained.
    """
    dropped_trace: List[dict] = []
    eligible_pools: Dict[int, List[FrameRecord]] = {}

    for n in sorted(records_by_n.keys()):
        kept_slot: List[FrameRecord] = []
        for r in records_by_n[n]:
            if slot_policy == "exclude_initial" and r.slot_position == "initial":
                dropped_trace.append({
                    "side": r.side, "n": n, "frame": r.frame, "slot_position": r.slot_position,
                    "occurrences": r.occurrences, "doc_range": r.doc_range, "n_fillers": r.n_fillers,
                    "ttr": r.ttr, "top_filler": r.top_filler, "top_filler_share": r.top_filler_share,
                    "reason": "initial_slot", "parent_n": "", "parent_frame": "", "covered_occ": "", "coverage": "",
                })
                continue
            if slot_policy == "medial_only" and r.slot_position != "medial":
                dropped_trace.append({
                    "side": r.side, "n": n, "frame": r.frame, "slot_position": r.slot_position,
                    "occurrences": r.occurrences, "doc_range": r.doc_range, "n_fillers": r.n_fillers,
                    "ttr": r.ttr, "top_filler": r.top_filler, "top_filler_share": r.top_filler_share,
                    "reason": f"{r.slot_position}_slot", "parent_n": "", "parent_frame": "", "covered_occ": "", "coverage": "",
                })
                continue
            kept_slot.append(r)
        eligible_pools[n] = kept_slot

    retained: Dict[int, List[FrameRecord]] = {}
    # Build top-down from longest length (6 -> 5 -> 4)
    # Build inverted index of longer retained spans: for target length n, map (doc, seg, start_i) -> set of (n2, frame2)
    for n in sorted(eligible_pools.keys(), reverse=True):
        pool = eligible_pools[n]
        longer_cover_index: Dict[Tuple[int, int, int], List[Tuple[int, str]]] = defaultdict(list)
        for n2, long_list in retained.items():
            if n2 <= n:
                continue
            for r2 in long_list:
                for (doc_idx, seg_idx, j) in r2.spans:
                    for off in range(n2 - n + 1):
                        longer_cover_index[(doc_idx, seg_idx, j + off)].append((n2, r2.frame))

        kept_n: List[FrameRecord] = []
        for r in pool:
            if len(kept_n) >= review_pool_n:
                dropped_trace.append({
                    "side": r.side, "n": n, "frame": r.frame, "slot_position": r.slot_position,
                    "occurrences": r.occurrences, "doc_range": r.doc_range, "n_fillers": r.n_fillers,
                    "ttr": r.ttr, "top_filler": r.top_filler, "top_filler_share": r.top_filler_share,
                    "reason": f"below_review_pool_{review_pool_n}", "parent_n": "", "parent_frame": "",
                    "covered_occ": "", "coverage": "",
                })
                continue

            # Count coverage by each single longer retained frame
            parent_hits: Counter = Counter()
            for span in r.spans:
                parents = longer_cover_index.get(span)
                if parents:
                    # deduplicate in case same parent covers twice (rare)
                    for p in set(parents):
                        parent_hits[p] += 1

            subsumed_by = None
            if parent_hits:
                best_p, best_hits = parent_hits.most_common(1)[0]
                cov = best_hits / r.occurrences
                if cov >= subsumption_threshold:
                    subsumed_by = (best_p[0], best_p[1], best_hits, cov)

            if subsumed_by:
                pn, pfr, hits, cov = subsumed_by
                dropped_trace.append({
                    "side": r.side, "n": n, "frame": r.frame, "slot_position": r.slot_position,
                    "occurrences": r.occurrences, "doc_range": r.doc_range, "n_fillers": r.n_fillers,
                    "ttr": r.ttr, "top_filler": r.top_filler, "top_filler_share": r.top_filler_share,
                    "reason": "subsumed_by_longer_frame_ge90", "parent_n": pn, "parent_frame": pfr,
                    "covered_occ": hits, "coverage": round(cov, 4),
                })
                continue

            kept_n.append(r)

        retained[n] = kept_n

    return retained, dropped_trace


def prescreen_candidates(
    retained_by_n: Dict[int, List[FrameRecord]],
    legacy_frame_set: Set[Tuple[str, int, str]],
) -> Dict[int, List[PrescreenDecision]]:
    """Classify every candidate in retained_by_n into GREEN / RED / GRAY with full transparency."""
    # Precompute same-length overlap and cross-length overlap within retained pools
    same_n_index: Dict[int, Dict[Tuple[int, int, int], Set[str]]] = {}
    for n, recs in retained_by_n.items():
        idx: Dict[Tuple[int, int, int], Set[str]] = defaultdict(set)
        for r in recs:
            for sp in r.spans:
                idx[sp].add(r.frame)
        same_n_index[n] = idx

    long_cover_index_by_n: Dict[int, Dict[Tuple[int, int, int], Counter]] = {}
    for n in retained_by_n:
        cidx: Dict[Tuple[int, int, int], Counter] = defaultdict(Counter)
        for n2, recs2 in retained_by_n.items():
            if n2 <= n:
                continue
            for r2 in recs2:
                for (doc_idx, seg_idx, j) in r2.spans:
                    for off in range(n2 - n + 1):
                        cidx[(doc_idx, seg_idx, j + off)][(n2, r2.frame)] += 1
        long_cover_index_by_n[n] = cidx

    decisions_by_n: Dict[int, List[PrescreenDecision]] = {}
    for n in sorted(retained_by_n.keys()):
        decs: List[PrescreenDecision] = []
        for rank, r in enumerate(retained_by_n[n], 1):
            # Compute same-n overlap
            same_ov = 0
            same_partners: Counter = Counter()
            for sp in r.spans:
                others = same_n_index[n][sp] - {r.frame}
                if others:
                    same_ov += 1
                    for o in others:
                        same_partners[o] += 1
            same_pct = same_ov / r.occurrences if r.occurrences else 0.0
            best_same_partner_pct = (same_partners.most_common(1)[0][1] / r.occurrences) if (same_partners and r.occurrences) else 0.0
            same_top = f"{same_partners.most_common(1)[0][0]} ({same_partners.most_common(1)[0][1]}/{r.occurrences})" if same_partners else ""

            # Compute longer-n overlap
            long_ov = 0
            long_parents: Counter = Counter()
            for sp in r.spans:
                ps = long_cover_index_by_n[n].get(sp)
                if ps:
                    long_ov += 1
                    for p in ps:
                        long_parents[p] += 1
            long_pct = long_ov / r.occurrences if r.occurrences else 0.0
            best_single_parent_pct = (long_parents.most_common(1)[0][1] / r.occurrences) if (long_parents and r.occurrences) else 0.0
            long_top = f"n={long_parents.most_common(1)[0][0][0]}: {long_parents.most_common(1)[0][0][1]} ({long_parents.most_common(1)[0][1]}/{r.occurrences})" if long_parents else ""

            toks_all = r.frame.split()
            words = [w for w in toks_all if w != "*"]
            first_w = toks_all[0]
            last_w = toks_all[-1]
            second_last_w = toks_all[-2] if len(toks_all) >= 2 else ""

            gray_codes: List[str] = []
            gray_reasons: List[str] = []
            gray_refs: List[str] = []

            red_codes: List[str] = []
            red_reasons: List[str] = []
            red_refs: List[str] = []

            # --- GRAY (unambiguous textbook exclusions) ---
            if r.frame in EXPLICIT_GRAY_FRAGMENTS:
                gray_codes.append("C1_FRAGMENT")
                gray_reasons.append("跨短语/跨并列或左截断语法残片（同门与顶刊明文剔除样板）")
                gray_refs.append("Wu (2024, §4.3.2); Lu et al. (2018, §2.2.2)")

            if r.frame in EXPLICIT_GRAY_BUNDLE_WILDCARD:
                gray_codes.append("C3_BUNDLE_WILDCARD")
                gray_reasons.append("封闭词块+逗号后任意尾槽（Wu 2024 与 Lu et al. 2018 共同点名剔除样板）")
                gray_refs.append("Wu (2024, §4.3.2); Lu et al. (2018, §2.2.2)")

            # Check cross-comma >= 80% on list/non-opener final slots (e.g. 'larger and more diverse samples *')
            if r.cross_comma_pct >= 0.80 and r.frame not in EXPLICIT_GRAY_BUNDLE_WILDCARD:
                # Distinguish adverbial clause openers (In this paper, we / Taken together, the / More broadly, the) -> RED
                if r.frame.startswith(("in this ", "taken together", "more broadly", "do not however")):
                    red_codes.append("R1_ADVERBIAL_COMMA")
                    red_reasons.append(f"高频跨句内状语逗号（{r.cross_comma_pct*100:.0f}%）：Wu (2024) 保留此类句首框架，但 Gray & Biber (2013) / Yan et al. (2024) 排除一切跨逗号序列")
                    red_refs.append("Wu (2024) vs. Gray & Biber (2013, p. 112); Yan et al. (2024, p. 1695)")
                else:
                    gray_codes.append("C2_COMMA_SPLICE")
                    gray_reasons.append(f"高比例跨并列/分句逗号拼接（{r.cross_comma_pct*100:.0f}%），非完整短语单位")
                    gray_refs.append("Yan et al. (2024, p. 1695); Wu (2024, §4.3.2)")

            # Check narrow named acronym/proper noun phrase like 'english for academic purposes *'
            if "english for academic purposes" in r.frame:
                gray_codes.append("C4_NARROW_TOPIC")
                gray_reasons.append("子领域专有学科名称 + 尾槽（常接缩写/学科术语），不具通用短语框架价值")
                gray_refs.append("Shao (2023, §4.4.2); Lu et al. (2018, §2.2.2)")

            # Check hanging preposition/conjunction at BOTH ends with medial slot (e.g. 'and * in the', 'of * in the')
            if (not gray_codes) and first_w in {"and", "but", "or"} and r.slot_position == "medial" and last_w in {"in", "of", "the", "and", "to"}:
                if r.frame not in {"and the * of", "and the * of the"}:
                    gray_codes.append("C1_COORD_FRAGMENT")
                    gray_reasons.append("并列连词开头且右端悬空，横跨短语边界")
                    gray_refs.append("Wu (2024, §4.3.2); Römer (2010)")

            # --- RED (genuinely uncertain / scholarly trade-off items for joint discussion) ---
            if not gray_codes:
                # R1: Moderate-to-high intra-sentential comma crossing (30%-79.9%)
                if 0.30 <= r.cross_comma_pct < 0.80:
                    red_codes.append("R1_ADVERBIAL_COMMA")
                    red_reasons.append(f"跨句内逗号占比 {r.cross_comma_pct*100:.0f}%（需定夺：按 Wu 2024 保留，还是按 Gray & Biber / Yan 2024 严禁跨逗号）")
                    red_refs.append("Wu (2024) vs. Gray & Biber (2013); Yan et al. (2024)")

                # R2: Potential "self-contained lexical bundle + arbitrary open final wildcard"
                # Only flags final-slot frames whose fixed prefix is syntactically complete/self-contained
                # (NOT ending in an obligatory complement head like 'of *', 'to *', 'that *', 'be *', 'between *'),
                # plus 'as well as *' whose coordinator status warrants joint discussion.
                if r.slot_position == "final":
                    if (second_last_w not in OBLIGATORY_COMPLEMENT_TRIGGERS) or (r.frame == "as well as *"):
                        red_codes.append("R2_FINAL_BUNDLE_OPEN")
                        red_reasons.append(f"末位槽且前导固定串相对自足（以 '{second_last_w}' 结尾，top='{r.top_filler}', TTR={r.ttr:.2f}），需判别属有效学术尾槽框架（如 Wu 2024 保留）还是“固定词块+任意后续词”")
                        red_refs.append("Wu (2024, §4.3.2 & App. Table 5) vs. Garner (2016); Shao (2023)")

                # R3: Left-truncated / continuation starter worth verifying semantic completeness
                if first_w in TRUNCATED_STARTERS and r.frame not in {"it would be *", "it is * to", "it is * that"}:
                    red_codes.append("R3_LEFT_TRUNCATED")
                    red_reasons.append(f"以续接词 '{first_w}' 开头，疑似更长句干的左截断片段，需看原文确认独立语义完整性")
                    red_refs.append("Lu et al. (2018, §2.2.2); Shao (2023, §4.4.2)")

                # R4: High overlap (single longer parent 75%-89.9% near the 90% cutoff, OR >=92% union coverage,
                # OR single same-length slot-shift partner >=75%)
                if best_single_parent_pct >= 0.75:
                    red_codes.append("R4_HIGH_CROSS_OV")
                    red_reasons.append(f"单一更长框架已覆盖 {best_single_parent_pct*100:.1f}% 实例（{long_top}，逼近 90% 去重线），需确认是否独立保留")
                    red_refs.append("Appel et al. (2024); Lu et al. (2018, §2.2.2)")
                elif long_pct >= 0.92:
                    red_codes.append("R4_HIGH_CROSS_OV")
                    red_reasons.append(f"多个更长框架联合覆盖 {long_pct*100:.1f}% 实例（主父框 {long_top}），需确认是否独立保留")
                    red_refs.append("Appel et al. (2024); Lu et al. (2018, §2.2.2)")
                elif best_same_partner_pct >= 0.75:
                    red_codes.append("R4_SAME_LEN_PERM")
                    red_reasons.append(f"与单一等长变位框高度重叠 {best_same_partner_pct*100:.1f}%（{same_top}），需确认保留或家族合并标注")
                    red_refs.append("Garner (2016, p. 39); Wu (2024, §5.3)")

                # R5: Applied linguistics domain word in fixed slot
                dom_hits = [w for w in words if w in DOMAIN_CONTENT_WORDS]
                if dom_hits:
                    red_codes.append("R5_DOMAIN_WORD")
                    red_reasons.append(f"含学科词 {dom_hits}，需确认属学科常规学术框架（如 Wu 2024 保留）还是过窄主题词")
                    red_refs.append("Wu (2024, App. Table 5) vs. Shao (2023, §4.4.2)")

                # R6: Barely 2 variants with single hapax second filler (nearly frozen bundle!)
                if r.n_fillers == 2 and r.top_filler_share >= 0.90:
                    second_f, second_c = r.fillers.most_common(2)[1]
                    red_codes.append("R6_NEAR_FROZEN")
                    red_reasons.append(f"仅 2 个变体且次变体 '{second_f}' 仅出现 {second_c} 次（主导词占 {r.top_filler_share*100:.1f}%），几乎是固定词块，需核查次变体是否真实有效")
                    red_refs.append("Gray & Biber (2013, p. 116); Shao (2023)")

                # R7: Contains 'and' coordinator in non-excluded frame like 'and the * of' / 'and the * of the' / 'and examine how *'
                if first_w in {"and", "but", "or"} or last_w == "and":
                    red_codes.append("R7_COORDINATOR_EDGE")
                    red_reasons.append("首尾带并列连词（and/but），Gray & Biber (2013) 保留了 'and the * of' 但部分研究视其为跨并列片段，建议共同确认")
                    red_refs.append("Gray & Biber (2013, Table A1) vs. Wu (2024)")

                # R8: Possessive 's token (e.g. study's) — valid linguistically, flag once for methodological transparency
                if any("'" in w for w in words):
                    red_codes.append("R8_APOSTROPHE_TOKEN")
                    red_reasons.append("含所有格缩略词元（如 study's 计为 1 词），需确认词元计数口径是否接受")
                    red_refs.append("kfNgram / AntGram internal-apostrophe tokenisation")

            if gray_codes:
                tier = "GRAY"
                tier_cn = "灰标-建议剔除"
                codes = gray_codes
                reason = "；".join(gray_reasons)
                ref = " | ".join(dict.fromkeys(gray_refs))
            elif red_codes:
                tier = "RED"
                tier_cn = "红标-待讨论确认"
                codes = red_codes
                reason = "；".join(red_reasons)
                ref = " | ".join(dict.fromkeys(red_refs))
            else:
                tier = "GREEN"
                tier_cn = "绿标-明确保留"
                codes = ["OK_COHERENT"]
                reason = "句内结构完整、无跨句/跨括号/高重叠问题，符合文献共识的典型学术短语框架"
                ref = "Gray & Biber (2013); Lu et al. (2018); Wu (2024)"

            decs.append(PrescreenDecision(
                record=r,
                rank_after_dedupe=rank,
                tier=tier,
                tier_cn=tier_cn,
                rule_codes=codes,
                reason_cn=reason,
                scholar_ref=ref,
                same_n_ov_pct=round(same_pct, 4),
                same_n_top_partner=same_top,
                long_ov_pct=round(long_pct, 4),
                long_top_parent=long_top,
                in_legacy_508=(r.side, n, r.frame) in legacy_frame_set,
            ))

        decisions_by_n[n] = decs
    return decisions_by_n
