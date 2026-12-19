# -*- coding: utf-8 -*-
"""segmenter.py -- Document-isolated, sentence- & major-punctuation-bounded tokeniser
with full raw-text provenance and transparent UK/US spelling normalisation.

Methodological alignment:
- Sentence & major-punctuation boundary isolation prevents cross-sentence/cross-bracket
  splices (Gray & Biber, 2013, p. 112; Lu et al., 2018, s. 2.1/2.2.2; Shao, 2023,
  s. 4.2/4.4.2; Yan et al., 2024, pp. 1694-1695).
- Supports two configurable boundary modes for direct methodological comparison:
    * 'sentence_major': splits on document boundaries, paragraph breaks, sentence-ending
      punctuation (. ? ! ;), colons (:), brackets/parentheses ( () [] {} ), em/en dashes,
      quotes, slashes, ellipses, and bullets, while protecting standard academic
      abbreviations (et al., e.g., i.e., vs., cf., p., pp., fig., U.S., etc.) and
      recording exact comma flags on every token gap.
    * 'strict_all_punct': additionally splits on all commas (,), replicating Gray & Biber
      (2013, p. 112) and Yan et al. (2024, p. 1695).
- Optional UK/US orthographic variant consolidation follows Garner (2016, p. 39) and
  Chen (2023, s. 3.6) so spelling variants (e.g. generalize/generalise) do not artificially
  inflate slot type counts. Every normalisation is logged.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Set, Tuple


# Standard academic abbreviations whose trailing period does NOT end a sentence
KNOWN_ABBREVS: Set[str] = {
    "al.", "e.g.", "i.e.", "vs.", "cf.", "etc.", "fig.", "figs.",
    "p.", "pp.", "vol.", "no.", "nos.", "ed.", "eds.", "dr.", "mr.",
    "ms.", "mrs.", "prof.", "st.", "viz.", "u.s.", "u.k.", "ph.d.",
    "m.d.", "sect.", "para.", "ch.", "approx.", "ca.", "inc.", "ltd.",
    "dept.", "univ.", "jan.", "feb.", "mar.", "apr.", "jun.", "jul.",
    "aug.", "sep.", "sept.", "oct.", "nov.", "dec.",
}

# Explicit, high-precision US -> UK orthographic normalisations verified on academic English
# (avoids risky blind regexes like 'size'->'sise' or 'prize'->'prise' or 'citizen'->'citisen').
EXPLICIT_US_TO_UK: Dict[str, str] = {
    "analyze": "analyse", "analyzed": "analysed", "analyzes": "analyses", "analyzing": "analysing",
    "reanalyze": "reanalyse", "reanalyzed": "reanalysed", "reanalyzing": "reanalysing",
    "behavior": "behaviour", "behaviors": "behaviours", "behavioral": "behavioural",
    "favor": "favour", "favors": "favours", "favored": "favoured", "favoring": "favouring",
    "favorable": "favourable", "unfavorable": "unfavourable",
    "color": "colour", "colors": "colours", "colored": "coloured",
    "labor": "labour", "humor": "humour", "honor": "honour", "neighbor": "neighbour",
    "center": "centre", "centers": "centres", "centered": "centred", "centering": "centering",
    "learner-centered": "learner-centred", "student-centered": "student-centred",
    "teacher-centered": "teacher-centred", "discourse-centered": "discourse-centred",
    "modeling": "modelling", "modeled": "modelled", "labeling": "labelling", "labeled": "labelled",
    "traveling": "travelling", "traveled": "travelled", "signaling": "signalling", "signaled": "signalled",
    "counseling": "counselling", "leveling": "levelling", "canceling": "cancelling",
    "defense": "defence", "offense": "offence", "program": "programme",
    "artifact": "artefact", "artifacts": "artefacts",
    "dialog": "dialogue", "dialogs": "dialogues", "catalog": "catalogue",
    "fulfill": "fulfil", "fulfills": "fulfils", "skillful": "skilful",
    "judgment": "judgement", "judgments": "judgements",
    "acknowledgment": "acknowledgement", "acknowledgments": "acknowledgements",
    "aging": "ageing", "skeptical": "sceptical", "skepticism": "scepticism",
    "cataloged": "catalogued", "focused": "focused",
}

# Safe -ize/-ization/-izability stems (explicitly excludes -size, -prize, -seize, -capsize, -citizen)
IZE_EXCEPTIONS: Set[str] = {
    "size", "sizes", "sized", "sizing", "oversize", "oversized", "resize", "resized", "sample-size",
    "prize", "prizes", "prized", "seize", "seizes", "seized", "seizing", "capsize",
    "citizen", "citizens", "citizenship", "horizon", "horizons", "bizarre", "wizard", "lizard",
    "magazine", "magazines", "quiz", "quizzes", "jazz", "buzz", "puzzle", "puzzles", "puzzling",
}

# Ligature & punctuation normalisation map applied before scanning (preserves character alignment as clean text)
LIGATURES = {
    "\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl",
    "\u00a0": " ", "\u200b": "", "\ufeff": "", "\u00ad": "",
    "\u2019": "'", "\u2018": "'",
}

# Hard major punctuation boundaries (sentence/clause/bracket/dash/quote/slash)
HARD_BOUNDARY_RE = re.compile(r'[\n\r?!;:\(\)\[\]\{\}"\u201c\u201d\u2014\u2013/\u2026\u2022|]')
# Token regex: captures words with optional internal hyphens/apostrophes, abbreviations like e.g./u.s./ph.d., or numbers/mixed tokens
RAW_UNIT_RE = re.compile(
    r"""
    (?P<abbrev>(?:[A-Za-z]\.){2,}|[A-Za-z]{1,6}\.)   # potential dotted abbreviation or sentence-final word+period
    |(?P<word>[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*)     # normal ASCII word, hyphenated compound, contraction, possessive, number
    |(?P<nonascii>[^\s\x00-\x7f]+)                   # non-ASCII word/garbage token
    |(?P<punct>[^\sA-Za-z0-9])                       # single ASCII punctuation char
    """,
    re.VERBOSE,
)


@dataclass
class Token:
    text: str                # normalised lowercase token used for n-gram counting
    raw_text: str            # original surface token before spelling normalisation
    doc_idx: int
    seg_idx: int             # unique segment id within corpus (n-grams NEVER cross seg_idx)
    tok_idx_in_seg: int
    char_start: int          # start offset in normalised document string
    char_end: int            # end offset in normalised document string
    comma_after: bool = False
    is_valid: bool = True    # False if numeral / non-ASCII / citation-abbrev excluded from n-grams
    invalid_reason: str = ""
    spelling_normalized: bool = False


@dataclass
class Segment:
    doc_idx: int
    seg_idx: int
    char_start: int
    char_end: int
    tokens: List[Token] = field(default_factory=list)


@dataclass
class CorpusDoc:
    doc_idx: int
    filename: str
    raw_text: str            # normalised-ligature readable text (with full original punctuation)
    segments: List[Segment] = field(default_factory=list)


def normalise_spelling_uk(word: str) -> Tuple[str, bool]:
    """Convert common US academic spellings to UK equivalents for variant consolidation."""
    if word in EXPLICIT_US_TO_UK:
        target = EXPLICIT_US_TO_UK[word]
        return target, (target != word)
    # Handle hyphenated words component by component
    if "-" in word:
        parts = word.split("-")
        changed = False
        out_parts = []
        for p in parts:
            np, ch = normalise_spelling_uk(p)
            out_parts.append(np)
            changed = changed or ch
        return "-".join(out_parts), changed
    if word in IZE_EXCEPTIONS:
        return word, False
    # Safe productive academic suffixes: -ize/-izes/-ized/-izing/-ization/-izations/-izability/-izer/-izers
    m = re.match(r"^([a-z]{3,})iz(e|es|ed|ing|ation|ations|ability|abilities|able|er|ers)$", word)
    if m and not word.endswith(("size", "sizes", "sized", "sizing", "prize", "prizes", "prized")):
        stem, suf = m.group(1), m.group(2)
        if stem not in {"se", "caps", "s", "pr"}:
            return f"{stem}is{suf}", True
    return word, False


def preprocess_text(raw: str) -> str:
    """Clean typographic ligatures and smart apostrophes while preserving all real punctuation."""
    s = raw.replace("\r\n", "\n").replace("\r", "\n")
    for k, v in LIGATURES.items():
        if k in s:
            s = s.replace(k, v)
    return s


def is_abbreviation_period(unit_text: str, next_text_after: str, prev_tok_raw: str) -> bool:
    """Decide whether a word ending in '.' is an abbreviation (NOT a sentence boundary)."""
    low = unit_text.lower()
    prev_low = prev_tok_raw.lower()
    # Multi-dot abbreviations like e.g., i.e., u.s., ph.d.
    if low in KNOWN_ABBREVS:
        # Special guard: 'et al.' -> 'al.' only protected if preceded by 'et'
        if low == "al." and prev_low != "et":
            return False
        # Special guard: 'etc.' at the end of a sentence followed by Capital letter starts a new sentence
        if low == "etc." and re.match(r"^\s+[A-Z]", next_text_after):
            return False
        return True
    # Multi-period acronym like U.S.A. / B.A. / M.A.
    if re.match(r"^(?:[A-Za-z]\.){2,}$", unit_text):
        return True
    # Single-letter author initial (e.g., "H. P. Grice", "John R. Smith"):
    # Never protect bare platform/symbol nouns after lowercase words (e.g., "on X. First...", "like X. Complementing...").
    if re.match(r"^[A-Z]\.$", unit_text):
        # Immediately followed by another single-letter initial (e.g., "H. P.")
        if re.match(r"^\s+[A-Z]\.", next_text_after):
            return True
        # Preceded by a capitalised name/initial AND followed by a capitalised surname, excluding platform "X."
        if unit_text != "X." and prev_tok_raw and prev_tok_raw[0].isupper() and re.match(r"^\s+[A-Z][a-z]+", next_text_after):
            return True
    return False


def segment_document(
    raw_text: str,
    doc_idx: int,
    filename: str,
    start_seg_id: int,
    *,
    split_on_commas: bool = False,
    exclude_numerals: bool = True,
    preserve_linguistic_codes: bool = True,
    linguistic_codes: Optional[Set[str]] = None,
    exclude_non_ascii_tokens: bool = True,
    normalize_uk_us_spelling: bool = True,
    audit_log: Optional[dict] = None,
) -> Tuple[CorpusDoc, int]:
    """Segment one conclusion document into punctuation-bounded token segments."""
    if linguistic_codes is None:
        linguistic_codes = {"l1", "l2", "l3", "lx"}

    text = preprocess_text(raw_text)
    doc = CorpusDoc(doc_idx=doc_idx, filename=filename, raw_text=text)

    seg_id = start_seg_id
    cur_tokens: List[Token] = []
    seg_start = 0

    def flush_segment(end_pos: int):
        nonlocal seg_id, cur_tokens, seg_start
        if cur_tokens:
            doc.segments.append(Segment(
                doc_idx=doc_idx,
                seg_idx=seg_id,
                char_start=cur_tokens[0].char_start,
                char_end=cur_tokens[-1].char_end,
                tokens=cur_tokens,
            ))
            seg_id += 1
            cur_tokens = []
        seg_start = end_pos

    def push_token(surface: str, c_start: int, c_end: int, is_nonascii: bool = False, is_abbrev: bool = False):
        low = surface.lower()
        # Strip leading/trailing apostrophes/hyphens if any leaked
        low_clean = low.strip("'-")
        if not low_clean:
            return
        valid = True
        reason = ""
        if is_nonascii and exclude_non_ascii_tokens:
            valid = False
            reason = "non_ascii"
        elif is_abbrev:
            # Keep dotted abbreviations as tokens? Check: 'u.s.'/'u.k.'/'ph.d.' are lexical,
            # while citation/latin meta-abbrevs like 'et al.', 'e.g.', 'i.e.', 'cf.', 'p.', 'pp.', 'fig.' are non-phraseological noise
            if low in {"e.g.", "i.e.", "cf.", "p.", "pp.", "fig.", "figs.", "vol.", "no.", "nos.", "ed.", "eds.", "sect.", "para.", "viz.", "al."}:
                valid = False
                reason = "citation_abbrev"
            else:
                low_clean = low  # preserve e.g. 'u.s.' / 'ph.d.'
        elif exclude_numerals and any(ch.isdigit() for ch in low_clean):
            if preserve_linguistic_codes and low_clean in linguistic_codes:
                valid = True
            else:
                valid = False
                reason = "numeral"

        norm_text = low_clean
        sp_changed = False
        if valid and normalize_uk_us_spelling:
            norm_text, sp_changed = normalise_spelling_uk(low_clean)
            if sp_changed and audit_log is not None:
                audit_log["spelling_merges"][(low_clean, norm_text)] += 1

        if not valid and audit_log is not None:
            audit_log["invalid_tokens"][reason] += 1
            if len(audit_log["invalid_samples"][reason]) < 15:
                s0 = max(0, c_start - 30)
                s1 = min(len(text), c_end + 30)
                audit_log["invalid_samples"][reason].append((filename, surface, text[s0:s1].replace("\n", " ↵ ")))

        cur_tokens.append(Token(
            text=norm_text,
            raw_text=surface,
            doc_idx=doc_idx,
            seg_idx=seg_id,
            tok_idx_in_seg=len(cur_tokens),
            char_start=c_start,
            char_end=c_end,
            comma_after=False,
            is_valid=valid,
            invalid_reason=reason,
            spelling_normalized=sp_changed,
        ))

    # Scan sequentially through the document
    i = 0
    n = len(text)
    for m in RAW_UNIT_RE.finditer(text):
        # Check if there was a paragraph newline strictly between previous match and current match
        gap = text[i:m.start()]
        if "\n" in gap:
            if audit_log is not None:
                audit_log["boundaries"]["newline"] += 1
            flush_segment(m.start())
        i = m.end()

        kind = m.lastgroup
        val = m.group(0)
        ms, me = m.start(), m.end()

        if kind == "abbrev":
            # Distinguish real abbreviation vs ordinary word followed by sentence-ending period!
            # Also handle decimal numbers like "0.05" (won't match abbrev because abbrev is letters only)
            prev_raw = cur_tokens[-1].raw_text if cur_tokens else ""
            after = text[me:me + 20]
            if is_abbreviation_period(val, after, prev_raw):
                if audit_log is not None:
                    audit_log["protected_abbrevs"][val.lower()] += 1
                    if len(audit_log["protected_abbrev_samples"]) < 40:
                        s0 = max(0, ms - 30)
                        s1 = min(len(text), me + 35)
                        audit_log["protected_abbrev_samples"].append((filename, val, text[s0:s1].replace("\n", " ↵ ")))
                push_token(val, ms, me, is_abbrev=True)
            else:
                # Ordinary word followed by sentence-ending period!
                word_part = val[:-1]
                push_token(word_part, ms, me - 1)
                if audit_log is not None:
                    audit_log["boundaries"]["period"] += 1
                flush_segment(me)

        elif kind == "word":
            # Check if immediately followed by "." and digits (e.g. "0.05" -> keep as numeral invalid token!)
            push_token(val, ms, me)

        elif kind == "nonascii":
            # Check if it's a Unicode punctuation boundary (em-dash, en-dash, smart double quote, ellipsis, bullet)
            if HARD_BOUNDARY_RE.search(val):
                if audit_log is not None:
                    audit_log["boundaries"]["unicode_punct"] += 1
                flush_segment(me)
            else:
                push_token(val, ms, me, is_nonascii=True)

        elif kind == "punct":
            if val == ",":
                if cur_tokens:
                    cur_tokens[-1].comma_after = True
                if split_on_commas:
                    if audit_log is not None:
                        audit_log["boundaries"]["comma"] += 1
                    flush_segment(me)
                else:
                    if audit_log is not None:
                        audit_log["commas_recorded"] += 1
            elif HARD_BOUNDARY_RE.match(val) or val == ".":
                if audit_log is not None:
                    bname = "period" if val == "." else ("bracket" if val in "()[]{}" else "major_punct")
                    audit_log["boundaries"][bname] += 1
                flush_segment(me)
            elif val in {"'", "-"}:
                # Stranded apostrophe or hyphen outside word -> treat as boundary only if standalone dash " - "
                if val == "-" and ms > 0 and me < n and text[ms - 1] == " " and text[me] == " ":
                    if audit_log is not None:
                        audit_log["boundaries"]["spaced_dash"] += 1
                    flush_segment(me)
            else:
                # Other ASCII symbols like %, &, +, =, <, >, *, @ -> split segment
                if audit_log is not None:
                    audit_log["boundaries"]["other_symbol"] += 1
                flush_segment(me)

    flush_segment(n)
    return doc, seg_id


def load_and_segment_corpus(
    folder: str,
    *,
    split_on_commas: bool = False,
    exclude_numerals: bool = True,
    preserve_linguistic_codes: bool = True,
    linguistic_codes: Optional[Sequence[str]] = None,
    exclude_non_ascii_tokens: bool = True,
    normalize_uk_us_spelling: bool = True,
) -> Tuple[List[CorpusDoc], dict]:
    """Load all .txt files in sorted order from `folder` and segment each independently."""
    from collections import Counter, defaultdict

    audit = {
        "files": 0,
        "total_segments": 0,
        "total_tokens": 0,
        "valid_tokens": 0,
        "commas_recorded": 0,
        "boundaries": Counter(),
        "protected_abbrevs": Counter(),
        "protected_abbrev_samples": [],
        "invalid_tokens": Counter(),
        "invalid_samples": defaultdict(list),
        "spelling_merges": Counter(),
    }
    codes_set = set(linguistic_codes) if linguistic_codes is not None else {"l1", "l2", "l3", "lx"}

    files = sorted(f for f in os.listdir(folder) if f.endswith(".txt"))
    docs: List[CorpusDoc] = []
    seg_id = 0
    for d_idx, fn in enumerate(files):
        raw = open(os.path.join(folder, fn), encoding="utf-8", errors="replace").read()
        doc, seg_id = segment_document(
            raw, d_idx, fn, seg_id,
            split_on_commas=split_on_commas,
            exclude_numerals=exclude_numerals,
            preserve_linguistic_codes=preserve_linguistic_codes,
            linguistic_codes=codes_set,
            exclude_non_ascii_tokens=exclude_non_ascii_tokens,
            normalize_uk_us_spelling=normalize_uk_us_spelling,
            audit_log=audit,
        )
        docs.append(doc)
        audit["files"] += 1
        audit["total_segments"] += len(doc.segments)
        for seg in doc.segments:
            audit["total_tokens"] += len(seg.tokens)
            audit["valid_tokens"] += sum(1 for t in seg.tokens if t.is_valid)

    return docs, audit
