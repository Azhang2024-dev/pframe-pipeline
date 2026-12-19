# 原文切分与去重核验报告（Segmentation Raw-Text Verification）
> 本报告直接回查 500 篇人类结论段与 500 篇机器结论段原始文本，逐项核验句界切分器、`>=90%` 真实跨度去重、缩写保护、拼写归一以及与旧版 508 条清单的差异。
## 1. 硬性边界断言（Zero Cross-Sentence / Zero Cross-Bracket Check）
- 全量核查保留候选框架的真实语料实例跨度：**21,088 条**
- 跨句号 / 跨分号 / 跨换行 / 跨括号 / 跨冒号 / 跨破折号违例数：**0**（目标：0）

## 2. 切分与清洗统计总览
| 指标 | 人类语料 (HCC, 500 篇) | 机器语料 (ACC, 500 篇) |
|---|---:|---:|
| 有效切分段数（句/括号子段） | 12,861 | 11,885 |
| 总扫描词元数 | 198,579 | 212,294 |
| 合法入算词元数（剔除数字/非ASCII/引文缩写后） | 195,318 | 211,555 |
| 记录的句内逗号数（用于标注跨逗号比例） | 11,016 | 12,328 |
| 英美拼写归一词型数 | 233 | 185 |
| 英美拼写归一形符数 | 762 | 964 |

### 边界拦截明细
| 边界类型 | 人类 | 机器 |
|---|---:|---:|
| `bracket` | 4,427 | 362 |
| `major_punct` | 1,196 | 1,261 |
| `newline` | 1,033 | 1,624 |
| `other_symbol` | 361 | 135 |
| `period` | 7,003 | 9,626 |
| `spaced_dash` | 3 | 0 |
| `unicode_punct` | 835 | 586 |

### 剔除非短语词元明细
| 剔除类别 | 人类 | 机器 |
|---|---:|---:|
| `citation_abbrev` | 692 | 7 |
| `non_ascii` | 257 | 122 |
| `numeral` | 2,312 | 610 |

## 3. 缩写点保护抽检与漏网检查
### 3.1 成功保护的缩写频次（不误切为句界）
- 人类受保护缩写：`{'al.': 245, 'e.g.': 244, 'i.e.': 99, 'p.': 58, 'cf.': 26, 'vs.': 16, 'etc.': 16, 'viz.': 8, 'u.s.': 5, 'fig.': 4, 'st.': 3, 'pp.': 3, 'ca.': 2, 'sect.': 2, 'para.': 2}`
- 机器受保护缩写：`{'u.s.': 8, 'al.': 7}`

原文抽样：
- `e.g.` (02555e5f0f5c4b40d20500469ac87d57ee11734a.txt): `ance of ethical transparency (e.g., De Costa, 2024; Plonsky, 2024; St`
- `al.` (02555e5f0f5c4b40d20500469ac87d57ee11734a.txt): `Sterling & Gass, 2017; Yaw et al., 2023), our findings illustrated t`
- `vs.` (026711f6be6f2eb55d3cc822c092a4edeb94ddb2.txt): ` conceptualization (schematic vs. visceral). ↵  ↵ Metaphorical mappings `
- `e.g.` (026711f6be6f2eb55d3cc822c092a4edeb94ddb2.txt): `n: forceful, moving entities (e.g., EMOTIONS ARE MOVING ENTITIES) eli`
- `e.g.` (026711f6be6f2eb55d3cc822c092a4edeb94ddb2.txt): `s, while states as locations (e.g., EMOTIONAL PHENOMENA ARE LOCATIONS`
- `al.` (026711f6be6f2eb55d3cc822c092a4edeb94ddb2.txt): `sitive approaches (Beavers et al. 2010; Croft et al. 2010). Aligned `
- `al.` (026711f6be6f2eb55d3cc822c092a4edeb94ddb2.txt): `Beavers et al. 2010; Croft et al. 2010). Aligned with Slobin's (2006`
- `e.g.` (028305f7d8f02f4bfefaf93973a6dfb29c841965.txt): `other attributes of learners (e.g., proficiency level) and teachers (`
- `e.g.` (028305f7d8f02f4bfefaf93973a6dfb29c841965.txt): `ficiency level) and teachers (e.g., education and teaching experience`
- `e.g.` (0332f64e729db81b5e4befad9a32275da8f52f82.txt): `n sequences like NN1 NN1 NN1 (e.g. operation desert storm) and NN1 NN`
- `e.g.` (0332f64e729db81b5e4befad9a32275da8f52f82.txt): `esert storm) and NN1 NN1 NN2 (e.g. blood sugar levels), as well as de`
- `e.g.` (0332f64e729db81b5e4befad9a32275da8f52f82.txt): `g IO (of ) like AT NN2 IO AT (e.g. the members of the). ↵  ↵ As part of t`

### 3.2 未在缩写白名单中但后接小写词的句点（回查原文防误切）
- `human` `g.` (n=5): `[f417bba17461daf5d671c7947eacb3ebdc8fe14f.txt] d “endure, tolerate” and G. ausstehen (as well as Du. uitstaan`
- `human` `e.` (n=4): `[f417bba17461daf5d671c7947eacb3ebdc8fe14f.txt] he present case study on E. stand “endure, tolerate” and G`
- `human` `venus.` (n=3): `[ffae478755578968a00fc3797e2e8d299d09e7f4.txt] iants students sont have venus. come Some students came. b. T`
- `human` `du.` (n=2): `[f417bba17461daf5d671c7947eacb3ebdc8fe14f.txt] G. ausstehen (as well as Du. uitstaan and Swed. utstå), as mos`
- `human` `int.` (n=1): `[baedb8bf5636cf5480668bde10fd67e890d80dfe.txt] o by the OED (s.v. oops, int. and n.) and may indeed point`
- `human` `swed.` (n=1): `[f417bba17461daf5d671c7947eacb3ebdc8fe14f.txt] well as Du. uitstaan and Swed. utstå), as most clearly trans`

## 4. 英美拼写归一核查（Top 20，防止误改词）
| 语料 | 原美式拼写 | 归一英式拼写 | 词次 |
|---|---|---|---:|
| human | `analyzed` | `analysed` | 25 |
| human | `behaviors` | `behaviours` | 23 |
| human | `judgments` | `judgements` | 21 |
| human | `categorization` | `categorisation` | 18 |
| human | `behavior` | `behaviour` | 17 |
| human | `generalizability` | `generalisability` | 17 |
| human | `modeling` | `modelling` | 16 |
| human | `generalization` | `generalisation` | 15 |
| human | `analyze` | `analyse` | 14 |
| human | `characterized` | `characterised` | 14 |
| human | `conceptualization` | `conceptualisation` | 14 |
| human | `grammaticalization` | `grammaticalisation` | 14 |
| human | `recognize` | `recognise` | 12 |
| human | `organization` | `organisation` | 11 |
| human | `behavioral` | `behavioural` | 10 |
| human | `favor` | `favour` | 10 |
| human | `judgment` | `judgement` | 10 |
| human | `lexicalization` | `lexicalisation` | 10 |
| human | `centered` | `centred` | 9 |
| human | `realization` | `realisation` | 9 |
| human | `recognized` | `recognised` | 9 |
| human | `analyzing` | `analysing` | 8 |
| human | `characterizing` | `characterising` | 8 |
| human | `conventionalized` | `conventionalised` | 8 |
| human | `generalize` | `generalise` | 8 |

## 5. 新切分流水线 vs 旧版 508 条逐组变化

### human|n=4
- 旧版入选：100 条；新版去重后审核池：150 条（其中非灰标 141 条）
- 旧版条目在新流水线中的去向：`{'GREEN': 70, 'RED': 19, 'GRAY': 9, 'ELIMINATED_UPSTREAM': 2}`
- **被新切分/真90%去重直接清出审核池的旧版条目（2 条）**：
  - `at the same *` — `subsumed_by_longer_frame_ge90 (parent=at the same time *, cov=0.9211)`
  - `for future research *` — `below_review_pool_150`
- 新顺位递补进入前 100（非灰标）的代表条目：`in * study we`, `the case of *`, `between the * and`, `l1 and l2 *`, `light on the *`, `this study we *`, `we believe that *`, `one of the *`, `the effectiveness of *`, `as the * of`, `through the * of`

### human|n=5
- 旧版入选：100 条；新版去重后审核池：147 条（其中非灰标 135 条）
- 旧版条目在新流水线中的去向：`{'RED': 19, 'GRAY': 10, 'GREEN': 67, 'ELIMINATED_UPSTREAM': 4}`
- **被新切分/真90%去重直接清出审核池的旧版条目（4 条）**：
  - `in this study * have` — `subsumed_by_longer_frame_ge90 (parent=in this study we have *, cov=0.9167)`
  - `english for academic purposes *` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `it would be interesting *` — `subsumed_by_longer_frame_ge90 (parent=it would be interesting to *, cov=0.9)`
  - `for future research * the` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
- 新顺位递补进入前 100（非灰标）的代表条目：`our understanding of how *`, `the generalisability of * findings`, `this study has * that`, `this study has * the`, `to be * in the`, `with the * of the`, `to be able to *`, `when it comes to *`, `as * in this study`, `at the * of this`, `be * in terms of`, `beyond the scope of *`, `both l1 and l2 *`, `by the * of the`, `contribute to the * of`

### human|n=6
- 旧版入选：8 条；新版去重后审核池：8 条（其中非灰标 6 条）
- 旧版条目在新流水线中的去向：`{'RED': 3, 'GRAY': 2, 'GREEN': 3}`

### machine|n=4
- 旧版入选：100 条；新版去重后审核池：150 条（其中非灰标 144 条）
- 旧版条目在新流水线中的去向：`{'GREEN': 40, 'RED': 45, 'ELIMINATED_UPSTREAM': 11, 'GRAY': 4}`
- **被新切分/真90%去重直接清出审核池的旧版条目（11 条）**：
  - `in light of *` — `subsumed_by_longer_frame_ge90 (parent=in light of the *, cov=0.9154)`
  - `in * of the` — `subsumed_by_longer_frame_ge90 (parent=in light of the *, cov=0.9597)`
  - `at the same *` — `subsumed_by_longer_frame_ge90 (parent=at the same time *, cov=0.9717)`
  - `at the * time` — `subsumed_by_longer_frame_ge90 (parent=at the same time *, cov=0.981)`
  - `be interpreted in *` — `subsumed_by_longer_frame_ge90 (parent=be interpreted in light of *, cov=0.9406)`
  - `the study's scope *` — `below_review_pool_150`
  - `a wider * of` — `subsumed_by_longer_frame_ge90 (parent=a wider range of *, cov=0.9848)`
  - `these conclusions * be` — `subsumed_by_longer_frame_ge90 (parent=these conclusions should be *, cov=0.9412)`
  - `the * time the` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `the findings show *` — `subsumed_by_longer_frame_ge90 (parent=the findings show that *, cov=0.9268)`
  - `this * examined how` — `subsumed_by_longer_frame_ge90 (parent=this study examined how *, cov=0.9474)`
- 新顺位递补进入前 100（非灰标）的代表条目：`findings should be *`, `several limitations qualify *`, `the results * that`, `this paper has *`, `would help * how`, `with the * of`, `the * in which`, `future research * examine`, `the findings * not`, `would * clarify how`, `attention to the *`, `need not be *`, `the analysis also *`, `is * with the`, `do not * a`

### machine|n=5
- 旧版入选：100 条；新版去重后审核池：150 条（其中非灰标 146 条）
- 旧版条目在新流水线中的去向：`{'RED': 53, 'GRAY': 3, 'ELIMINATED_UPSTREAM': 4, 'GREEN': 40}`
- **被新切分/真90%去重直接清出审核池的旧版条目（4 条）**：
  - `should be interpreted in *` — `subsumed_by_longer_frame_ge90 (parent=should be * in light of, cov=0.9663)`
  - `at the same * the` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `findings should be interpreted *` — `subsumed_by_longer_frame_ge90 (parent=findings should be interpreted in *, cov=0.9362)`
  - `such work * help clarify` — `subsumed_by_longer_frame_ge90 (parent=such work would help clarify *, cov=0.96)`
- 新顺位递补进入前 100（非灰标）的代表条目：`examine larger and more *`, `findings do not * that`, `further research could test *`, `illustrates the value of *`, `is not simply a *`, `not be * as a`, `offers a * way to`

### machine|n=6
- 旧版入选：100 条；新版去重后审核池：119 条（其中非灰标 109 条）
- 旧版条目在新流水线中的去向：`{'RED': 42, 'GREEN': 39, 'ELIMINATED_UPSTREAM': 14, 'GRAY': 5}`
- **被新切分/真90%去重直接清出审核池的旧版条目（14 条）**：
  - `light of the study's scope *` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `light of the study's * the` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `light of the * scope the` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `of the study's scope the *` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `several limitations qualify * conclusions the` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `several limitations qualify these conclusions *` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `several limitations qualify these * the` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `limitations qualify these conclusions the *` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `light of the study's limitations *` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `of the study's * the analysis` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `the study's scope the analysis *` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `of the study's limitations the *` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `the study's scope the corpus *` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
  - `and * at the same time` — `dropped_by_sentence_or_bracket_boundary_below_threshold`
- 新顺位递补进入前 100（非灰标）的代表条目：`these * should not be taken`, `this does not mean that *`, `this pattern is * with the`, `this study set out to *`, `understood in light of the *`, `a broader range of * and`, `consistent with the view that *`, `demonstrates the value of combining *`, `examine a broader range of *`, `findings are consistent with the *`, `findings may not * to other`, `findings may not generalise to *`, `is * with the possibility that`, `pattern is consistent with the *`, `point to the importance of *`
