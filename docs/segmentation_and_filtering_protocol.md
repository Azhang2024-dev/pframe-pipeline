# 短语框架切分、去重与人工清洗方法论操作规程（Segmentation, Deduplication & Filtering Protocol）

> **文档定位**：本文档是本论文第四章方法论（语料预处理、短语框架提取、跨长度去重与人工清洗）的**唯一权威操作规程与审计底稿**。每一条自动/人工剔除规则均标明：（1）精确操作定义、（2）学术文献来源、（3）本语料库实测例证与逐级筛选频次、（4）论文第 4 章可用英文学术表述。
>
> **对应代码仓库**：`pframe-pipeline`（GitHub: `https://github.com/Azhang2024-dev/pframe-pipeline`）
> **数据基线**：500 篇人类语言学期刊论文结论段（HCC） vs. 500 篇大语言模型生成结论段（ACC）；只读引用原始语料，严禁修改封存语料。

---

## 一、核心原则：三层裁决优先级（为什么不能“前人收过就照收”）

在确定一条候选短语框架是否入选最终清单时，本研究严格执行**三层递进裁决优先级**，人机两侧使用完全一致的尺子，杜绝选择性剔除：

| 优先级 | 裁决层级 | 约束力 | 核心判据与典型案例 |
|---|---|---|---|
| **第一层** | **本研究统一硬规则** | **一票否决**（高于任何单一前人名单） | ① 严禁跨句/跨括号/跨段；② 真实语料跨度被单一更长保留框架覆盖 **≥ 90%** 必删；③ 明显跨并列/跨短语语法残片（如 `of the * and`, `the * and the`）与“封闭词块+逗号后任意尾槽”（如 `on the one hand *`, `at the same time *`）必删。<br>• *例 1（高于 Gray & Biber 2013）*：Gray & Biber Table A1 因采取“零人工清洗”而留有 `of the * and`、`the * and the`、`in the * and`，本研究遵循 Lu et al. (2018, §2.2.2) 与 Wu (2024, §4.3.2) 予以剔除。<br>• *例 2（高于吴思婷 2024 单长度表）*：吴思婷仅抽 5 词故保留 `would be interesting to *`；本研究同时抽 4/5/6 词，该条 100% 落入 6 词 `it would be interesting to *` 内部，按多长度去重规则必删。 |
| **第二层** | **本语料实证独立性检验** | **决定同框在不同语料/长度中的去留** | 通过第一层后，直接回查本语料原文左右语境与跨长度覆盖率，判断其是否为独立句法骨架。<br>• *例 3（同框异判，完全由数据决定）*：`in * of the` 在人类语料中填词发散（`terms / case / view / light / context`），是独立 4 词框 → **保留**；但在机器语料中 **96.0%** 落入机器 5 词套句 `in light of the *` → **自动去重剔除**。<br>• *例 4（`be * to the` 实证回查）*：人类 `be * to the`（25 次）左侧前接 `to` 仅占 24%（6 次），其余分散在 `can` (20%)、`may` (16%)、`also` (12%)、`should` (12%)、`must` (8%)、`will` (4%)，跨长覆盖 0%，属独立被动/系表谓语骨架，并非 `to be * to the` 的残片。 |
| **第三层** | **前人文献判例背书** | **仅用于前两层均通过后的学派灰区** | 当一条框架既无硬伤、在语料中也独立，仅因不同学派界定松紧而存在争议（如句内状语逗号 `in this study *`、被动谓语 `be * to the`、首尾并列连词 `and the * of`、末位槽 `in the present study *`）时，参考 Gray & Biber (2013)、Lu et al. (2018)、邵静 (2023) 与吴思婷 (2024) 的收录判例统一拍板，并在论文第 4 章明示口径。 |

---

## 二、全流程七阶段筛选漏斗（PRISMA 式逐级核减表）

以下全部数值直接由 `run_pipeline.py` 在 1,000 篇原始文本上自动生成并核验（详见 `outputs/pipeline_summary.json`、`outputs/segmentation_audit.json` 与 `outputs/subsumed_90pct_trace.csv`）：

### 2.1 语料切分与词元清洗（Stage 1–2）

| 处理阶段 | 人类结论段 (HCC, 500篇) | 机器结论段 (ACC, 500篇) | 对应规则与文献依据 |
|---|---:|---:|---|
| 原始扫描词元总数 | 198,579 | 212,294 | 保留词内连字符（`second-language`）与词内撇号（`study's`） |
| 剔除数字词元（保留 `L1/L2/L3/LX`） | −2,312 | −610 | Lu et al. (2018, §2.1); Shao (2023, §4.2) |
| 剔除引文/拉丁元缩写（`et al.`, `e.g.`, `i.e.`, `p.`, `cf.` 等） | −692 | −7 | Lu et al. (2018, §2.1); Wu (2024, §4.3.2) |
| 剔除非 ASCII 特殊符号/乱码词元 | −257 | −122 | 防止 OCR/公式碎片污染槽位 |
| **最终合法入算词元数** | **195,318** | **211,555** | 全部 n-gram 仅在合法连续词元上滑动 |
| 句界与主要标点隔离分段数 | 12,861 段 | 11,885 段 | 严禁跨文档、跨段、跨 `. ? ! ; : () [] {} — – " /` |
| 记录的句内逗号数（不硬切但逐框记比例） | 11,016 | 12,328 | 兼顾 Wu (2024) 主口径与 Gray & Biber (2013) 严禁跨逗号敏感性检验 |
| 英美拼写归一（美→英，全量日志可查） | 233 词型 / 762 词次 | 185 词型 / 964 词次 | Garner (2016, p. 39); Chen (2023, §3.6) |

### 2.2 框架提取、去重与预筛漏斗（Stage 3–6）

提取统一阈值（`floor = 1`）：变体频次下限 = 1；框架总频次 ≥ 8（≈ 40/百万词）；文本分布范围 ≥ 5 篇；不同填充变体数 ≥ 2。

| 语料 | 长度 | 达阈总框数（全槽位） | 剔除首位槽 | 中+末位槽合格数（中 / 末） | ≥90%真实跨度去重剔除 | 审核候选池（上限150） | 绿标（明确保留） | 红标（待讨论） | 灰标（建议剔除） |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **人类 HCC** | `n=4` | 1,559 | −474 | 1,085 (555 / 530) | −10 | 150 | 111 | 30 | 9 |
| **人类 HCC** | `n=5` | 212 | −56 | 156 (81 / 75) | −9 | 147 | 111 | 24 | 12 |
| **人类 HCC** | `n=6` | 8 | 0 | 8 (2 / 6) | 0 | 8 | 3 | 3 | 2 |
| **机器 ACC** | `n=4` | 1,952 | −584 | 1,368 (694 / 674) | −26 | 150 | 77 | 67 | 6 |
| **机器 ACC** | `n=5` | 535 | −136 | 399 (193 / 206) | −45 | 150 | 65 | 81 | 4 |
| **机器 ACC** | `n=6` | 159 | −40 | 119 (62 / 57) | 0 | 119 | 55 | 54 | 10 |

> **硬校验结果**：在全部 724 条进入审核池的候选框架对应的 **21,088 条**原始语料实例中，跨句号 / 分号 / 换行 / 括号 / 冒号 / 破折号违例数为 **0**。

---

## 三、自动切分与预处理规则细则（Stage 1–4，代码 100% 可复现）

### 规则 A1：文档与标点边界硬隔离（`src/segmenter.py`）
- **切分边界字符**：文档边界、段落换行（`\n`）、句末标点（`. ? ! ;`）、冒号（`:`）、全部成对括号（`() [] {}`）、破折号（`—`, `–`, 独立空格连字符 ` - `）、双引号、斜杠（`/`）、省略号（`…`）及符号（`% & + = < > * @`）。
- **学术缩写点保护**：保护白名单内的标准学术缩写（`et al.`, `e.g.`, `i.e.`, `vs.`, `cf.`, `etc.`, `p.`, `pp.`, `fig.`, `figs.`, `vol.`, `no.`, `ed.`, `eds.`, `u.s.`, `u.k.`, `ph.d.`, `m.d.`, `viz.`, `sect.`, `para.`, `ca.` 等）及多点缩略词（`U.S.A.`, `M.A.`），防止误切句界。
  - *边界防误判修补 1（`et al.` 与 `etc.`）*：`al.` 仅在前词为 `et` 时受保护；`etc.` 若后接大写字母则判为句末断开。
  - *边界防误判修补 2（单字母平台名 `X.`）*：取消泛化的单字母保护，禁止在普通小写词后保护单个大写字母+句点（解决原始文本中 `"platforms like X. First..."`、`"posted on X. Complementing..."` 误连跨句的问题）；仅允许紧邻双首字母缩写（`H. P.`）或前置大写人名后的中间名首字母。
- **学术依据**：Gray & Biber (2013, p. 112) 严禁跨标点；Lu et al. (2018, §2.1) 与 Shao (2023, §4.2) 预先剔除括号引文与公式；Yan et al. (2024, pp. 1694–1695) 排除所有被标点打断的序列。

### 规则 A2：句内逗号双口径追踪（主流程记录 + 严格敏感性检验）
- **主流程**：不在句内逗号处强行截断（与同导师吴思婷 2024 保持一致，避免误杀 `in this article, we *` 等结论段高频状语引导框架），但为每条候选框架精确计算 `cross_comma_pct`（跨句内逗号实例占比），并交给后续预筛区分“并列/分句逗号拼接（灰标）”与“句首状语逗号（红标共议）”。
- **严格敏感性检验（Mode 2 & Mode 4）**：自动重跑 `split_on_commas = True`（完全复刻 Gray & Biber 2013 与 Yan et al. 2024 严禁跨一切逗号的口径），证明人类变异性显著高于机器的核心结论在两种逗号口径下 100% 稳健。

### 规则 A3：变体层无下限（`floor = 1`）与框架层双阈值（`src/extractor.py`）
- **为什么禁止 `floor = 3`**：传统 `kfNgram` 默认变体频次下限 = 3，会人为砍掉所有出现 1–2 次的合法槽位填充词，系统性压低人类高变异框架的 TTR 并抹平人机差异（Forsyth & Grabowski, 2015; Lu et al., 2018; Yan et al., 2024）。
- **本研究设定**：变体层 `floor = 1`（保留全部单次合法填充词），复现性完全在**框架层**控制：总频次 ≥ 8（约 40 次/百万词，对齐 Gray & Biber 2013 的 40 pmw）、分布 ≥ 5 篇不同文本（对齐 Gray & Biber 2013 与 Lu et al. 2018 防止单篇刷屏）、不同填充变体 ≥ 2（排除绝对固定的连续词块 lexical bundles）。

### 规则 A4：英美拼写变体归一（`src/segmenter.py`）
- **目的**：避免同一学术词因期刊美式/英式拼写不同（如 `generalize / generalise`、`behavior / behaviour`、`modeling / modelling`）在槽位里分裂成两个词型，虚增 TTR（Garner, 2016, p. 39; Chen, 2023, §3.6）。
- **防误改护栏**：仅对高置信度学术拼写对与安全 `-ize/-ization` 词干执行美→英归一，显式排除 `-size/-prize/-seize/-citizen` 等词，并**专门移除了 `gray -> grey`** 以避免误改学者姓氏 *Gray*（如 Gray & Biber）。全部 418 条词型合并均记录在 `outputs/spelling_merges.csv` 供逐行复核。

### 规则 A5：槽位策略（主流程删首留尾 + 仅中位槽敏感性检验）
- **主流程（`exclude_initial`）**：剔除首位可变槽（`* X Y Z`），保留中位槽与末位槽。理由：首位可变槽高频横跨前一分句结尾，语言结构最松散（Lu et al., 2018, §2.2.1; Wu, 2024, §4.3.1）。
- **敏感性检验（`medial_only`）**：同时按 Römer (2010)、Garner (2016)、Chen (2023) 与 Yan et al. (2024) 的“仅保留中位槽”口径跑通对照，确认人机全部方向性差异完全不变且中位槽口径下差距更突出。

---

## 四、跨长度真实跨度去重规则（Stage 5：`src/dedupe_and_prescreen.py`）

### 规则 D1：真实语料 token 跨度 ≥ 90% 单一父框架去重
- **操作定义**：自顶向下按长度递减（`n = 6 → 5 → 4`）检查：对于任意较短候选框架 $S$（长度 $n$）与任意较长已保留框架 $L$（长度 $n_2 > n$），统计 $S$ 的全部真实语料出现跨度 `(doc_idx, seg_idx, start_i)` 中，有多少比例被 $L$ 的真实出现跨度 `(doc_idx, seg_idx, j)` 完全包含（满足 $j \le i$ 且 $i + n \le j + n_2$）。若**单一**更长保留框架 $L$ 对 $S$ 的覆盖率 **≥ 90%**，则剔除 $S$。
- **为什么优于旧版代码**：旧版 `build_final.py` 仅做字符串层面的“通配符 `*` 必须对齐”匹配，漏掉了 20 条不同槽位偏移的真包含冗余框（例如机器 `n=4` 的 `in * of the` 有 **96.0%** 落在 `n=5` 的 `in light of the *` 内、`at the * time` 有 **98.1%** 落在 `at the same time *` 内、`a wider * of` 有 **98.5%** 落在 `a wider range of *` 内）。
- **学术依据**：Appel et al. (2024, p. 4)、Lu et al. (2018, §2.2.2)、Garner (2016, p. 39)——剔除被更长框架几乎完全吞并的子框，同时保留独立高频学术骨架（如 `the * of the` 不受单一更长框 ≥90% 吞并）。

### 规则 D2：执行顺序铁律（人工剔除无效长框必须在最终跨长度去重之前生效）
- **自查发现的关键边界漏洞**：在初筛预演中发现，若 5 词灰标无效框（如 `on the other hand *`、`on the one hand *`、`at the same time *`）先参与去重或跨长重叠计算，会误伤合法的 4 词独立框架（例如 `at the same time *` 把 `at the same *` 顶掉；`on the other hand *` 与 `on the one hand *` 联合覆盖了 `on the * hand` 的 95.1%）。
- **定稿执行顺序规定**：当研究者完成红/灰标人工裁决后，**最终生成论文定稿清单时，必须先将人工判定“剔除”的长框架移出保留池，再重跑一次自顶向下 ≥ 90% 真实跨度去重**，确保任何已被淘汰的无效长框架绝不吞并或污染合法短框架。

---

## 五、人工清洗四类明文剔除规则（GRAY：建议默认剔除）

以下四类直接对齐 **Wu (2024, §4.3.2)**、**Lu et al. (2018, §2.2.2)**、**Shao (2023, §4.4.1–4.4.2)** 与 **Yan et al. (2024, p. 1695)** 的明文剔除标准：

| 规则代码 | 剔除类别 | 操作定义与学术依据 | 本语料库当前命中明细（全量列出） |
|---|---|---|---|
| **`C1_FRAGMENT` / `C1_COORD_FRAGMENT`** | **跨短语 / 跨并列 / 左截断语法残片** | 明显横跨两个并列名词短语或介词短语边界、缺乏独立短语/分句完整性的残片（如两端悬空介词/并列连词、截断半截主语）。<br>*依据*：Wu (2024, §4.3.2) 显式点名删 `of the * and the`、`and * as well as`；Lu et al. (2018, §2.2.2) 删语法不完整片段。 | **人类 `n=4` (9条)**：`of the * and`, `the * and the`, `of * in the`, `of the * in`, `and * of the`, `in the * and`, `and * in the`, `to * in the`, `paper we have *`<br>**人类 `n=5` (6条)**：`of the * and the`, `of the * in the`, `of * study is that`, `of this study * the`, `and * as well as`, `light on the * of`<br>**机器 `n=4` (6条)**：`range of * and`, `of the * and`, `to the * and`, `the * and the`, `in the * and`, `and * of the`<br>**机器 `n=5` (3条)**：`together these * suggest that`, `together * findings suggest that`, `and a * set of`<br>**机器 `n=6` (2条)**：`work would help clarify how *`, `together these findings suggest that *` |
| **`C2_COMMA_SPLICE`** | **高比例跨并列/插入语逗号拼接** | 非句首状语引导框架、但句内跨逗号比例 **≥ 80%**，实为并列枚举逗号或插入语（如 `, however,`）拼接而成的伪连续串。<br>*依据*：Yan et al. (2024, p. 1695); Wu (2024, §4.3.2)。 | **人类 `n=5` (2条)**：`paper we have * the`, `this article we have *`<br>**机器 `n=5` (2条，重叠于 C1)**<br>**机器 `n=6` (8条)**：`larger and more diverse samples *`, `at the same time * findings`, `larger and more diverse corpora *`, `they do not however * that`, `they do not however establish *`, `larger and more varied corpora *`, `should not however be * as` 等 |
| **`C3_BUNDLE_WILDCARD`** | **封闭词块 + 逗号后任意空槽** | 前导串本身已是语义/句法完全自足的固定连接词块（如 *on the one hand,* / *on the other hand,* / *at the same time,*），末位槽 `*` 仅承接逗号后任意新分句开头，无真实构式选择限制。<br>*依据*：Wu (2024, §4.3.2) 与 Lu et al. (2018, §2.2.2) 共同点名剔除样板。 | **人类 `n=5` (4条)**：`at the same time *`, `on the other hand *`, `on the one hand *`, `on the * hand the`<br>**人类 `n=6` (2条)**：`at the same time the *`, `on the other hand the *`<br>**机器 `n=5` (1条)**：`at the same time *`<br>**机器 `n=6` (1条)**：`at the same time the *` |
| **`C4_NARROW_TOPIC`** | **过窄子领域专有名称 + 空槽** | 高度绑定单一子领域专有名称或缩略语的词串（如 `english for academic purposes *`，旧版 508 残留）。<br>*依据*：Shao (2023, §4.4.2); Lu et al. (2018, §2.2.2)。（注：经新句界切分后，该条已自动跌出阈值被上游清除。） | 已在上游自动清除（保留规则以备后续核查） |

---

## 六、待研究者共同裁决的 8 类红标边界规则（RED：写入方法论讨论口径）

所有红标候选均在 `outputs/候选短语切分与清洗核对表_2026-12-19.xlsx`（`Sheet 2` 共 238 条：人类 56 条 / 机器 182 条）中逐条附带真实带标点原文例句与前人文献收录标记。

| 规则代码 | 争议边界类型 | 触发判据 | 学派分歧与实证例证 | 待拍板口径 |
|---|---|---|---|---|
| **`R1_ADVERBIAL_COMMA`** | **句内状语逗号框架** | 跨句内逗号占比 30%–79.9%，或句首状语短语跨逗号 ≥ 80%（如 `in this study *`, `in this paper *`, `in this * we`, `in the present study *`, `taken together the *`） | **保留派**：Wu (2024, App. Table 5) 保留 `in the present study *`、`in this article we *`<br>**严格派**：Gray & Biber (2013) & Yan et al. (2024) 严禁跨一切逗号 | **口径 1**：保留句首状语逗号框（同 Wu 2024） vs. 严禁跨逗号（同 GB2013） |
| **`R2_FINAL_BUNDLE_OPEN`** | **相对自足短语 + 末位槽** | 末位槽且前导词**不是**强句法补语引导词（非介词/冠词/补语连词/助动词），如 `the present study *`, `the current study *`, `of this study *`, `as well as *` | **保留派**：Wu (2024) 保留多个结论段主语/介词短语+尾槽<br>**谨慎派**：Garner (2016) / Shao (2023) 警惕词块+开放尾槽 | **口径 2**：看原文填充是否集中于特定语法类（如谓语动词）再留，还是按强补语标准剔除 |
| **`R3_LEFT_TRUNCATED`** | **疑似左截断续接框架** | 以 `be / not / has / findings / conclusions / study / understanding / analysis / interpreted` 等开头 | **已实证分流**：<br>• 人类 `be * to the` / `be * in the` 左侧分散于多种情态词+`to`，为独立被动谓语（GB2013 & 邵静 2023 收录）；<br>• 机器 `findings should be *`、`not establish that *`、`be * in light of the`（87% 前接 `should`）属超长套句截断 | **口径 3**：统一按左接词独立性/完整性判别，或在 `n=6` 封顶处保持透明不人为偏删机器框 |
| **`R4_HIGH_CROSS_OV` / `R4_SAME_LEN_PERM`** | **高跨长/等长滑窗重叠** | 单一更长框覆盖 75%–89.9%（逼近 90% 线），或联合覆盖 ≥ 92%，或等长变位框单一重叠 ≥ 75% | 如机器 `be taken to *`（89.3% 被 `should not be taken to *` 覆盖）；机器 `n=6` 同一 7 词套句的多个滑窗切片 | **口径 4**：严格守 90% 线（最客观、不人为动线），把等长/近 90% 滑窗重叠作为机器模板化的家族现象分析 |
| **`R5_DOMAIN_WORD`** | **应用语言学学科词** | 含 `language / linguistic / english / l1 / l2 / learners / teaching / applied` 等学科词 | Wu (2024) 保留 `the * of applied linguistics`；Shao (2023) 剔除过窄主题词 | 语料本身即应用语言学学科专库，学科常规框架（如 `l1 and l2 *`、`the * of applied linguistics`）可保留并说明 |
| **`R6_NEAR_FROZEN`** | **极低变体（近固定词块）** | 仅 2 个变体且主填充词占比 ≥ 90%（次变体仅 1–2 次） | 核查次变体是否为真实合法学术词，而非拼写错误或边缘噪音 | 回查原文：次变体真实合法则按 `floor=1` 保留，否则剔除 |
| **`R7_COORDINATOR_EDGE`** | **首尾并列连词框架** | 非残片但首/尾带 `and`（如 `and the * of`、`the relationship between * and`、`in terms of * and`） | Gray & Biber Table A1 保留 `and the * of`；Wu (2024) 保留 `the relationship between * and`、`in terms of * and` | 语义功能明确（关系/维度列举）者保留；单纯跨并列碎片剔除 |
| **`R8_APOSTROPHE_TOKEN`** | **含撇号所有格词元** | 如机器 `study's` 计为 1 词（仅 1 条触发） | 符合 AntGram / kfNgram 词内撇号切分惯例 | 建议保留并在 4.3 节明示词元化口径 |

---

## 七、论文第 4 章方法论写作模板与答辩标准口径

### 7.1 第 4.3 / 4.4 节可直接改写使用的英文学术表述（British English）

> **Boundary-bounded extraction and variant-floor policy**
> To prevent spurious cross-sentential and cross-clausal sequences, n-gram extraction was strictly isolated by document, paragraph, sentence-ending punctuation (`. ? ! ;`), colons, brackets/parentheses, dashes, and quotation marks (Gray & Biber, 2013; Lu et al., 2018; Shao, 2023; Yan et al., 2024), while preserving standard academic abbreviations (e.g., *et al.*, *e.g.*, *i.e.*, *vs.*) and linguistic proficiency codes (*L1*, *L2*, *L3*, *LX*). Following Gray and Biber’s (2013) fully inductive framework and subsequent methodological critiques of variant frequency floors (Forsyth & Grabowski, 2015; Lu et al., 2018; Yan et al., 2024), no minimum frequency threshold was imposed on individual slot fillers (variant floor = 1). Recurrence was enforced at the frame level at a minimum frequency of 8 occurrences (approximately 40 per million words), distribution across at least 5 different texts, and at least 2 distinct slot fillers. Unambiguous US–UK orthographic variants (e.g., *generalize/generalise*, *behavior/behaviour*) were consolidated following Garner (2016) so that spelling conventions would not artificially inflate slot type counts.
>
> **Slot selection, cross-length subsumption, and manual filtering**
> In line with Lu et al. (2018) and Wu (2024), frames with an initial variable slot were excluded because they frequently straddle clause boundaries, whereas medial and final slots were retained. To eliminate cross-length redundancy without discarding independent high-frequency skeletons, shorter frames whose actual corpus spans were subsumed at or above 90% by a single longer retained frame were removed top-down from 6-word to 4-word lists (Appel et al., 2024; Lu et al., 2018). Finally, candidate lists underwent documented manual filtering aligned with Lu et al. (2018, §2.2.2) and Wu (2024, §4.3.2) to remove syntactically incomplete fragments, cross-comma splices, and self-contained lexical bundles followed by an unrestricted final wildcard (e.g., *on the one hand \**, *at the same time \**). Because manual removal of invalid longer frames precedes final cross-length subsumption, excluded longer strings never suppress legitimate shorter frames (such as *on the \* hand*). Sensitivity checks across all four combinations of punctuation boundary (major punctuation vs. strict comma-splitting) and slot policy (medial + final vs. medial-only) verified that all directional human–AI contrasts remained consistent.

### 7.2 盲审与答辩高频质询标准回应

1. **问：为什么 Gray & Biber (2013) Table A1 收录了 `of the * and` 和 `the * and the`，你们却删掉了？**
   - **答**：Gray & Biber (2013) 的研究目标是广义语域归纳，明确声明不做人工剔除；而应用语言学与学术写作导向的后续研究（Lu et al., 2018, §2.2.2; Wu, 2024, §4.3.2）均在提取后引入人工语义完整性清洗，点名剔除跨短语并列残片。本研究借用 Gray & Biber (2013) 的三分结构分类体系，同时在候选清洗上遵循 Lu et al. (2018) 与 Wu (2024) 的现行规范，并在仓库中完整保留全部被剔除清单供复核。
2. **问：为什么 `in * of the` 在人类清单里保留了，在机器清单里却没有？是不是双重标准？**
   - **答**：恰恰相反，这是完全同一把量化尺子（真实语料跨度 ≥90% 单一父框架去重）的客观结果。在人类语料中，`in * of the` 独立覆盖 `terms / case / view / light / context` 等多种搭配，不被任何单一 5 词框吞并；而在机器语料中，`in * of the` 有 96.0%（119/124）全部落入机器高频 5 词框架 `in light of the *` 内部，触发 ≥90% 自动去重线。
3. **问：为什么把句内逗号单独做敏感性检验，而不是像某些论文那样一概允许或一概禁止？**
   - **答**：学界在句内逗号上本就存在两派惯例——同方向结论段研究（Wu, 2024）保留 `in the present study *`、`in this article we *` 等句首状语逗号框架，而 Gray & Biber (2013) 与 Yan et al. (2024) 严禁跨任何逗号。我们通过主流程显式标注跨逗号占比 + 敏感性检验复跑全标点切分，直接用数据证明核心结论不受逗号学派选择影响。
