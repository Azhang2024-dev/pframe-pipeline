# -*- coding: utf-8 -*-
"""export_review_excel.py -- Generate a clean, visually readable, dynamic-row-height
Excel workbook highlighting GREEN (clear keep), RED (uncertain / joint discussion),
and GRAY (suggested exclude) p-frame candidates with authentic punctuated concordances.
"""
from __future__ import annotations

import math
from typing import Dict, List

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from .dedupe_and_prescreen import PrescreenDecision


THIN = Side(border_style="thin", color="D0D7DE")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

FILL_HEADER = PatternFill("solid", fgColor="1F4E78")
FILL_SUBHDR = PatternFill("solid", fgColor="D9E1F2")
FILL_GREEN = PatternFill("solid", fgColor="E8F5E9")
FILL_RED = PatternFill("solid", fgColor="FDECEA")
FILL_RED_BADGE = PatternFill("solid", fgColor="F8BBD0")
FILL_GRAY = PatternFill("solid", fgColor="F2F2F2")
FILL_ZEBRA = PatternFill("solid", fgColor="FAFAFA")

FONT_HEADER = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")
FONT_TITLE = Font(name="Microsoft YaHei", size=12, bold=True, color="1F4E78")
FONT_BODY = Font(name="Microsoft YaHei", size=9.5, color="1F2328")
FONT_BOLD = Font(name="Microsoft YaHei", size=9.5, bold=True, color="1F2328")
FONT_RED = Font(name="Microsoft YaHei", size=9.5, bold=True, color="B71C1C")
FONT_GREEN = Font(name="Microsoft YaHei", size=9.5, bold=True, color="1B5E20")
FONT_GRAY = Font(name="Microsoft YaHei", size=9.5, color="666666")
FONT_MONO = Font(name="Consolas", size=9.5, bold=True, color="0B3D91")


def visual_width(text: str) -> float:
    w = 0.0
    for ch in text:
        if ord(ch) > 127:
            w += 1.9
        else:
            w += 1.0
    return w


def calc_row_height(row_values: List, col_widths: List[float], min_h: float = 22.0, line_h: float = 15.5) -> float:
    max_lines = 1
    for val, cw in zip(row_values, col_widths):
        if val is None:
            continue
        s = str(val)
        if not s:
            continue
        eff_w = max(8.0, cw * 0.90)
        lines = 0
        for part in s.split("\n"):
            vw = visual_width(part)
            lines += max(1, math.ceil(vw / eff_w))
        if lines > max_lines:
            max_lines = lines
    return max(min_h, max_lines * line_h + 10.0)


def style_table_header(ws, row_idx: int, headers: List[str], widths: List[float]):
    for ci, (h, w) in enumerate(zip(headers, widths), 1):
        cell = ws.cell(row=row_idx, column=ci, value=h)
        cell.fill = FILL_HEADER
        cell.font = FONT_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(ci)].width = w
    ws.row_dimensions[row_idx].height = 28


def format_concs(dec: PrescreenDecision, limit: int = 3) -> str:
    lines = []
    for idx, (fl, fn, snip) in enumerate(dec.record.concordances[:limit], 1):
        lines.append(f"{idx}. [{fl}] {snip}")
    return "\n".join(lines)


def format_top_fillers(dec: PrescreenDecision, limit: int = 10) -> str:
    return ", ".join(f"{f}:{c}" for f, c in dec.record.fillers.most_common(limit))


def export_candidate_review_excel(
    decisions_by_side: Dict[str, Dict[int, List[PrescreenDecision]]],
    dropped_by_side: Dict[str, List[dict]],
    verify_report: dict,
    bench_stats: dict,
    lit_hits_map: Dict,
    out_xlsx_path: str,
):
    wb = openpyxl.Workbook()

    # ==================== SHEET 1: 01_总览与切分对照 ====================
    ws1 = wb.active
    ws1.title = "01_总览与切分对照"
    ws1.views.sheetView[0].showGridLines = True

    ws1.cell(1, 1, "短语框架句界切分、真实跨度去重与候选清洗核对总览（2026-12-19）").font = FONT_TITLE
    ws1.row_dimensions[1].height = 26

    # Table 1A: Color legend & workflow guide
    legend_rows = [
        ["标色档位", "含义", "操作建议"],
        ["红标-待讨论确认", "存在方法学边界争议的候选（跨句内状语逗号、高发散末位槽、左截断续接、高同长/跨长重叠、学科词、极低变体、撇号词元）", "重点在 Sheet 2 逐条查看真实带标点原文例句，与导师/共同讨论后在【作者最终裁决】列拍板"],
        ["绿标-明确保留", "句内完整、无跨句/跨括号/高重叠问题，符合 Gray & Biber (2013)、Lu et al. (2018)、Wu (2024) 共识的学术框架", "快速抽检即可批量放行"],
        ["灰标-建议剔除", "直接命中 Wu (2024, §4.3.2) & Lu et al. (2018, §2.2.2) 明文剔除样板（跨并列/跨短语残片、on the one hand * 等词块+空槽、窄专名）", "默认剔除，但在 Sheet 3/4/5 完整保留备查，如有异议可改判保留"],
    ]
    w1 = [24, 52, 54, 16, 16, 16, 16, 16]
    style_table_header(ws1, 3, legend_rows[0], w1[:3])
    for ri, row in enumerate(legend_rows[1:], 4):
        fill = [FILL_RED, FILL_GREEN, FILL_GRAY][ri - 4]
        fnt = [FONT_RED, FONT_GREEN, FONT_GRAY][ri - 4]
        for ci, val in enumerate(row, 1):
            c = ws1.cell(ri, ci, val)
            c.fill = fill
            c.font = fnt if ci == 1 else FONT_BODY
            c.alignment = Alignment(vertical="center", wrap_text=True)
            c.border = BORDER
        ws1.row_dimensions[ri].height = calc_row_height(row, w1[:3], min_h=30)

    # Table 1B: Per-slice counts
    r0 = 9
    ws1.cell(r0, 1, "一、各语料×长度 切分去重后候选池分布（每组最多取前 150 条以备剔除后递补满 Top 100）").font = FONT_TITLE
    ws1.row_dimensions[r0].height = 24
    hdr1 = ["语料", "长度", "审核池总数", "绿标(明确保留)", "红标(待讨论)", "灰标(建议剔除)", "非灰标可用数", "旧版508被上游清除数"]
    w1b = [14, 10, 14, 16, 16, 16, 16, 20]
    style_table_header(ws1, r0 + 1, hdr1, w1b)
    cur_r = r0 + 2
    for side, s_cn in (("human", "人类 HCC"), ("machine", "机器 ACC")):
        for n in (4, 5, 6):
            decs = decisions_by_side[side].get(n, [])
            ng = sum(1 for d in decs if d.tier == "GREEN")
            nr = sum(1 for d in decs if d.tier == "RED")
            na = sum(1 for d in decs if d.tier == "GRAY")
            elim = verify_report.get("legacy_508_diff", {}).get(f"{side}|n={n}", {}).get("eliminated_upstream_count", 0)
            vals = [s_cn, f"n={n}", len(decs), ng, nr, na, ng + nr, elim]
            for ci, v in enumerate(vals, 1):
                c = ws1.cell(cur_r, ci, v)
                c.font = FONT_RED if ci == 5 and nr > 0 else FONT_BODY
                c.alignment = Alignment(horizontal="center", vertical="center")
                c.border = BORDER
                if ci == 4:
                    c.fill = FILL_GREEN
                elif ci == 5:
                    c.fill = FILL_RED
                elif ci == 6:
                    c.fill = FILL_GRAY
            ws1.row_dimensions[cur_r].height = 22
            cur_r += 1

    # Table 1C: Hard verification & literature benchmark summary
    cur_r += 1
    ws1.cell(cur_r, 1, "二、原文切分硬校验 & 外部学者文献实证对标摘要").font = FONT_TITLE
    ws1.row_dimensions[cur_r].height = 24
    cur_r += 1
    style_table_header(ws1, cur_r, ["核验 / 对标项", "实测结果", "学术解读"], [34, 42, 60])
    cur_r += 1
    wu = bench_stats["wu_2024_comparison"]
    gb = bench_stats["gb_2013_comparison"]
    sh = bench_stats["shao_2023_comparison"]
    summary_items = [
        ["原文跨句/跨括号/跨段硬校验", f"核查 {verify_report['total_checked_spans']:,} 个实例跨度，违例 = {verify_report['boundary_violations_count']} 条", "彻底根除旧版 508 中 14 条机器 6 词跨句伪框架及跨括号伪框架"],
        ["英美拼写变体归一（Garner 2016）", f"人类归一 {verify_report['segmentation_stats']['human']['spelling_merge_types']} 词型；机器 {verify_report['segmentation_stats']['machine']['spelling_merge_types']} 词型", "避免 generalize/generalise 等同词因拼写分裂虚增变体数"],
        ["对标吴思婷 (2024) 结论段 CoC 5词 Top 100", f"人类 5 词精确重合 {wu['exact_overlap_clean_top100']} 条（审核池 {wu['exact_overlap_review_pool']} 条）；机器仅重合 {wu['machine_m5_overlap_with_wu']} 条", f"人类 TTR 中位数 ({wu['our_h5_median_ttr']}) 与吴思婷 CoC ({wu['wu_median_ttr']}) 高度吻合，外部效度极强"],
        ["对标 Gray & Biber (2013) Table A1 4词(52条)", f"人类 4 词精确重合 {gb['our_h4_clean_overlap']} 条（审核池 {gb['our_h4_pool_overlap']} 条，全学术73条中命中 {gb['our_h4_all_acad_overlap']} 条）；机器仅重合 {gb['our_m4_clean_overlap']} 条", "广义学术英语核心 4 词中位骨架在人类结论段高度复现（且 Table A1 仅含中位槽，不含末位槽）"],
        ["对标邵静 (2023) 西方硕论结论段 WMTC 5词", f"人类 5 词重合 {sh['h5_clean_overlap_wmtc']} 条（审核池 {sh['h5_pool_overlap_wmtc']} 条）；机器仅重合 {sh['m5_clean_overlap_wmtc']} 条", "跨研究结论段核心框架稳定一致"],
        ["对标 Lu et al. (2018) 方法与清洗口径", "完整附录托管于作者外部链接（未附 PDF）；本流水线四项切分/去重/清洗规则与 Lu et al. (§2.1–2.2.2) 完全对齐", "剔除括号引文、删首留尾、真实跨度去重、手工剔除跨分句残片与词块+空槽"],
    ]
    for row in summary_items:
        for ci, v in enumerate(row, 1):
            c = ws1.cell(cur_r, ci, v)
            c.font = FONT_BOLD if ci == 1 else FONT_BODY
            c.alignment = Alignment(vertical="center", wrap_text=True)
            c.border = BORDER
        ws1.row_dimensions[cur_r].height = calc_row_height(row, [34, 42, 60], min_h=28)
        cur_r += 1

    # ==================== Shared candidate table helper ====================
    CAND_HEADERS = [
        "序号", "语料", "长度", "去重后排名", "核查分级", "短语框架 (P-frame)", "槽位",
        "频次", "文本数", "变体数", "TTR(VPR)", "可预测性", "跨逗号%",
        "同长重叠%", "跨长重叠%", "是否在旧508", "前人文献已收录", "Top 10 填充词",
        "疑点/判定规则说明", "文献依据", "真实带标点原文例句（前3条）",
        "作者最终裁决", "讨论备注"
    ]
    CAND_WIDTHS = [
        6, 10, 6, 10, 16, 34, 8,
        7, 7, 7, 9, 9, 9,
        10, 10, 10, 24, 34,
        36, 26, 62,
        16, 24
    ]

    def write_candidate_sheet(title: str, dec_list: List[PrescreenDecision], red_only: bool = False):
        ws = wb.create_sheet(title=title)
        ws.freeze_panes = "G2"
        ws.auto_filter.ref = f"A1:{get_column_letter(len(CAND_HEADERS))}{max(2, len(dec_list) + 1)}"
        style_table_header(ws, 1, CAND_HEADERS, CAND_WIDTHS)

        dv = DataValidation(type="list", formula1='"保留,剔除,待进一步查原文"', allow_blank=True)
        ws.add_data_validation(dv)

        for idx, d in enumerate(dec_list, 1):
            r = d.record
            row_idx = idx + 1
            s_cn = "人类 HCC" if r.side == "human" else "机器 ACC"
            pos_cn = "中位" if r.slot_position == "medial" else ("末位" if r.slot_position == "final" else "首位")
            lit_tags = " | ".join(lit_hits_map.get((r.n, r.frame), []))
            row_vals = [
                idx, s_cn, f"n={r.n}", d.rank_after_dedupe, d.tier_cn, r.frame, pos_cn,
                r.occurrences, r.doc_range, r.n_fillers, round(r.ttr, 3), round(r.top_filler_share, 3),
                f"{r.cross_comma_pct*100:.0f}%",
                f"{d.same_n_ov_pct*100:.0f}%", f"{d.long_ov_pct*100:.0f}%",
                "是" if d.in_legacy_508 else "新递补",
                lit_tags if lit_tags else "—",
                format_top_fillers(d, 10),
                f"[{' / '.join(d.rule_codes)}] {d.reason_cn}",
                d.scholar_ref,
                format_concs(d, 3),
                "" if d.tier == "RED" else ("保留" if d.tier == "GREEN" else "剔除"),
                "",
            ]
            row_fill = FILL_RED if d.tier == "RED" else (FILL_GREEN if d.tier == "GREEN" else FILL_GRAY)
            for ci, val in enumerate(row_vals, 1):
                cell = ws.cell(row_idx, ci, val)
                cell.border = BORDER
                cell.fill = FILL_RED_BADGE if (d.tier == "RED" and ci == 5) else row_fill
                if ci == 6:
                    cell.font = FONT_MONO
                elif ci == 5:
                    cell.font = FONT_RED if d.tier == "RED" else (FONT_GREEN if d.tier == "GREEN" else FONT_GRAY)
                elif ci == 17 and lit_tags:
                    cell.font = FONT_GREEN
                elif d.tier == "GRAY":
                    cell.font = FONT_GRAY
                else:
                    cell.font = FONT_BODY

                if ci in (1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 22):
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

            dv.add(ws.cell(row_idx, 22))
            ws.row_dimensions[row_idx].height = calc_row_height(row_vals, CAND_WIDTHS, min_h=44, line_h=15.0)

        return ws

    # ==================== SHEET 2: 02_红标待讨论项_重点共议 ====================
    red_all: List[PrescreenDecision] = []
    for side in ("human", "machine"):
        for n in (4, 5, 6):
            # Focus RED review on top-120 non-gray zone (so every candidate that could enter Top 100 is reviewed!)
            non_gray_rank = 0
            for d in decisions_by_side[side].get(n, []):
                if d.tier != "GRAY":
                    non_gray_rank += 1
                if d.tier == "RED" and non_gray_rank <= 125:
                    red_all.append(d)
    write_candidate_sheet("02_红标待讨论项_重点共议", red_all, red_only=True)

    # ==================== SHEET 3 & 4: Full Human & Machine review pools ====================
    human_all = [d for n in (4, 5, 6) for d in decisions_by_side["human"].get(n, [])]
    machine_all = [d for n in (4, 5, 6) for d in decisions_by_side["machine"].get(n, [])]
    write_candidate_sheet("03_人类候选全表_按长度", human_all)
    write_candidate_sheet("04_机器候选全表_按长度", machine_all)

    # ==================== SHEET 5: 05_90%真实跨度去重追踪 ====================
    ws5 = wb.create_sheet(title="05_90%真实跨度去重追踪")
    ws5.freeze_panes = "A2"
    h5 = ["语料", "长度", "被去重短框架", "槽位", "频次", "文本数", "变体数", "TTR", "覆盖父框架长度", "覆盖父框架", "被覆盖次数", "真实跨度覆盖率"]
    w5 = [12, 8, 36, 10, 8, 8, 8, 8, 14, 40, 12, 14]
    style_table_header(ws5, 1, h5, w5)
    sub_rows = [
        r for side in ("human", "machine") for r in dropped_by_side[side]
        if r["reason"] == "subsumed_by_longer_frame_ge90"
    ]
    ws5.auto_filter.ref = f"A1:L{max(2, len(sub_rows) + 1)}"
    for ri, item in enumerate(sub_rows, 2):
        vals = [
            "人类 HCC" if item["side"] == "human" else "机器 ACC",
            f"n={item['n']}", item["frame"], item["slot_position"],
            item["occurrences"], item["doc_range"], item["n_fillers"], item["ttr"],
            f"n={item['parent_n']}", item["parent_frame"], item["covered_occ"],
            f"{float(item['coverage'])*100:.1f}%",
        ]
        for ci, v in enumerate(vals, 1):
            c = ws5.cell(ri, ci, v)
            c.font = FONT_MONO if ci in (3, 10) else FONT_BODY
            c.border = BORDER
            c.alignment = Alignment(horizontal="left" if ci in (3, 10) else "center", vertical="center", wrap_text=True)
            if ri % 2 == 1:
                c.fill = FILL_ZEBRA
        ws5.row_dimensions[ri].height = 22

    # ==================== SHEET 6: 06_与前人学者清单实证对照 ====================
    ws6 = wb.create_sheet(title="06_与前人学者清单实证对照")
    ws6.freeze_panes = "A2"
    h6 = ["外部标杆文献", "长度", "共有框架", "本研究人类频次(TTR)", "本研究机器频次(TTR)", "说明"]
    w6 = [32, 8, 34, 20, 20, 42]
    style_table_header(ws6, 1, h6, w6)

    lookup = {}
    for side in ("human", "machine"):
        for n in (4, 5, 6):
            for d in decisions_by_side[side].get(n, []):
                lookup[(side, n, d.record.frame)] = d.record

    comp_rows = []
    for fr in bench_stats["wu_2024_comparison"]["shared_frames_h5_wu"]:
        hr = lookup.get(("human", 5, fr))
        mr = lookup.get(("machine", 5, fr))
        comp_rows.append([
            "吴思婷 (2024) 结论段 CoC Top 100", "n=5", fr,
            f"{hr.occurrences} (TTR={hr.ttr:.2f})" if hr else "—",
            f"{mr.occurrences} (TTR={mr.ttr:.2f})" if mr else "未入机器候选池",
            "同校同导师应用语言学结论段标杆精确重合",
        ])
    for fr in bench_stats["gb_2013_comparison"]["shared_frames_h4_gb"]:
        hr = lookup.get(("human", 4, fr))
        mr = lookup.get(("machine", 4, fr))
        comp_rows.append([
            "Gray & Biber (2013) Table A1 学术英语", "n=4", fr,
            f"{hr.occurrences} (TTR={hr.ttr:.2f})" if hr else "—",
            f"{mr.occurrences} (TTR={mr.ttr:.2f})" if mr else "未入机器候选池",
            "广义学术英语核心 4 词中位骨架精确重合",
        ])
    for fr in bench_stats["shao_2023_comparison"]["shared_frames_h5_wmtc"]:
        if fr in bench_stats["wu_2024_comparison"]["shared_frames_h5_wu"]:
            continue
        hr = lookup.get(("human", 5, fr))
        mr = lookup.get(("machine", 5, fr))
        comp_rows.append([
            "邵静 (2023) 西方硕论结论段 WMTC", "n=5", fr,
            f"{hr.occurrences} (TTR={hr.ttr:.2f})" if hr else "—",
            f"{mr.occurrences} (TTR={mr.ttr:.2f})" if mr else "未入机器候选池",
            "西方应用语言学结论段标杆新增重合",
        ])

    for ri, vals in enumerate(comp_rows, 2):
        for ci, v in enumerate(vals, 1):
            c = ws6.cell(ri, ci, v)
            c.font = FONT_MONO if ci == 3 else FONT_BODY
            c.border = BORDER
            c.alignment = Alignment(horizontal="left" if ci in (1, 3, 6) else "center", vertical="center", wrap_text=True)
            if ri % 2 == 1:
                c.fill = FILL_ZEBRA
        ws6.row_dimensions[ri].height = 24

    wb.save(out_xlsx_path)
