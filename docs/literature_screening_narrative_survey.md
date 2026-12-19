# 前人研究如何撰写“语料筛选”与“短语框架筛选”过程——15 篇代表性文献详尽调研

> **调研范围**：逐篇核查本地全文文献库中的 **15 项代表性研究**，覆盖三类直接可对标的文献：
> 1. **国际短语框架经典与顶刊论文（10 篇）**：Römer (2010)、Gray & Biber (2013)、Grabowski (2015)、Garner (2016)、Cunningham (2017)、Lu, Yoon & Kisselev (2018)、Golparvar & Barabadi (2020)、Liu et al. (2023)、Appel et al. (2024)、Yan et al. (2024)；
> 2. **人机写作对比顶刊论文（1 篇）**：Jiang & Hyland (2024, *Does ChatGPT Argue Like Students?*)；
> 3. **国内应用语言学优秀硕博学位论文（4 篇）**：吴思婷 (2024，川外，苏杭教授指导)、陈天歆 (2023，北外，许家金教授指导)、邵静 (2023，结论段短语框架)、侯淼 (2024，引言四词短语框架)。
>
> **核心发现一句话概括**：真正的应用语言学顶刊和优秀硕士论文，**从来不把筛选过程写成软件工程规格书或 PRISMA 临床漏斗**。它们的真实写法非常有章法：**语料构建讲清“从哪选、排掉什么体裁、分部边界怎么划、清了哪些版面噪声”（配 1 张语料表）；框架筛选则用 1–2 个自然段（约 120–250 英文词）按 `First / Second / Third / Finally` 列出 3–5 条最核心的标准，每条紧跟 1–2 个自己语料里的真实反例，点到为止、清晰克制。**

---

## 一、15 篇前人研究写法全景对照表

| 文献 | 研究对象与语料规模 | 语料筛选与文本清理怎么写 | 短语框架筛选列了几条 | 是否报删前/删后数量 | 写法最值得借鉴之处 |
|---|---|---|---|---|---|
| **Römer (2010)** | 语言学书评 BRILC（1,500 篇，350 万词） | 说明为何用整篇而非抽样片段（引 Sinclair 1991）；未细写格式清理 | 2 条：删无意义单位（引 Stubbs 2007）；仅留中位槽 | 报筛后总库约 8,000 条（高频≥200次子集） | 奠定“机器不能全自动识别意义单位，必须看索引行人工筛选”的经典说法 |
| **Gray & Biber (2013)** *IJCL* | 学术英语（530 万词）vs 美国口语（450 万词） | 说明沿用 Longman 语料库以对标 Biber (2009)；只用一句话交代切分边界（不跨标点含逗号、不跨话轮） | **不做人工剔除**（纯归纳法，只设 40 pmw + ≥5 篇 + 中位槽） | 报不同阈值下总框数，无人工剔除数 | 用 1 句话把“不跨标点（含逗号）”说得极其干净 |
| **Grabowski (2015)** *ESP* | 医药四类体裁（182 万词） | 语料来源细节放脚注（Footnote 2）；正文论证小专业语料合理性 | 自动排除跨句/分句标点与数字；仅留中位槽；取每类前 50 条 | 无（直接取 Top 50） | 详细解释为何变体层设 `floor=1`（不走词块→框架老路） |
| **Garner (2016)** *IJLC* | 德国学习者 EFCAMDAT（28,472 篇，217 万词） | 说明排除 C2（量太小）；坦诚交代局限（学生可能抄提示词、同一人写多篇无法剥离） | **5 条**：元数据、首尾槽、5词查4词重叠、无意义单位、拼写纠错合并 | 无（筛后取每级 Top 100） | **国内硕士论文最常模仿的 5 步人工清洗范本**；坦诚交代语料局限很加分 |
| **Cunningham (2017)** *JEAP* | 8 本数学顶刊（128 篇，229 万词） | **2 句话写完文本清理**：删页眉/摘要/文献/附录，保留数学符号；配期刊明细表 | 删纯符号/标点/版权声明；合并首尾滑窗重叠；同类数学变量归并 | 无（走 keyness sMAPE ≥ 1.95 缩减） | 清楚交代为何保留数学符号（学科特征），以及重叠合并的表示法 |
| **Lu et al. (2018)** *JEAP* | 6 门社科 30 刊引言（600 篇，51.8 万词） | 影响因子+每学科 2 位专家背书；1 句话交代清理（人工查转码错，删括号引文、脚注、公式）；说明无标题首节也纳入 | 删首位槽 + **3 条人工标准**（残片/跨分句、长框包含、词块+空槽）+ 全员一致才删 | **报总数**：5词 594→370；6词 167→84 | **应用语言学论文引言/分部框架筛选的“黄金模板”**，简明有力、无一句废话 |
| **Golparvar & Barabadi (2020)** *Lingua* | 13 本高教期刊讨论段（422 篇，50.4 万词） | JCR 排名前 13；**严格界定体裁边界**：只要独立 `"Discussion"` 且为 IMRDC 结构，排掉合并节及综述/理论文章 | **3 条**：专名/符号/年份/标点、去首尾槽、查 5 词去 4 词重叠（注：`floor=1`） | 无（走 keyness sMAPE ≥ 1.95） | 对“只要独立分节、排除合并分节和非实证论文”的交代非常规范 |
| **Liu et al. (2023)** *ESP* | 4 学科 20 本顶刊图注（200 篇，1,190 条图注） | 5 年影响因子前 5 + 学科专家确认代表性 + 只收实证研究（排除理论研究） | 仅留中位槽 + **1 句话列 4 类人工剔除**（主题词、随机数字、计量单位、Figure 1 类无意义串） | 无（报双人编码一致率 97%–98%） | 篇幅最克制的顶刊写法：人工筛选 1 段不到 60 词，干净利落 |
| **Appel et al. (2024)** *JEAP* | 日本本科生议论文（高/低分组各 157 篇） | 详细交代极端分组法：双人评分 **100% 一致**才入选，删中间分 3 分和字数过长/过短作文 | **2 条**：最大长度原则去重叠（短框在长框内即删）+ 删仅 1 变体的固定词块 | 无 | 语料筛选讲得极有说服力（双评一致 + 控字数 + 两组均值 505 vs 506 词几乎相等） |
| **Yan et al. (2024)** *TESOL Q.* | 中国 EFL 作文 1,061 篇 + GiG 本族语 300 篇 | 两位研究生按 CEFR 独立评分、分歧请第三人仲裁；交代为何合并 pre-A1–A2 和 C1–C2（保证词量均衡） | 仅留中位槽 + **2 条人工修订**（被标点打断者一律删、无完整意义者删） | 无（取各组 Top 100） | 直接指出 AntConc 无 `floor=3` 截断的优势；人工修订只写 2 条但举例极准 |
| **Jiang & Hyland (2024)** *Applied Linguistics* | 英国大学生 LOCNESS（145 篇）vs ChatGPT-4（145 篇） | **人机对比典范**：专门 1 段交代提示词模板（角色+体裁+字数，仅换主题词）和模型版本 | **2 条**：人工删主题依赖名词短语（如 *in the United Kingdom*）+ 重叠串看上下文决定合并或分计 | 无（报双人 10% 抽样一致率 97%–98%） | 展示顶刊如何自然、克制地交代 AI 语料生成与词块人工清洗 |
| **吴思婷 (2024)** 川外硕论（苏杭导师） | *Applied Linguistics* 10 年（322 篇，5 分部 190 万词） | 排掉 Forum/Reviews/Corrigenda；人工查转码错；删页眉/标题/摘要/脚注/文献/附录/致谢；引 Yang & Allison 细讲分部切分 | 删首位槽 + **4 条人工筛选**（无意义单位、跨分句、词块+空槽、纯数字/年份） | 无（筛后取各分部 Top 100） | **与本研究同校同导师的最直接范本**：篇幅适中、结构清晰、逻辑连贯 |
| **陈天歆 (2023)** 北外硕论（许家金导师） | TECCL 中学/大学各 1,000 篇 vs LOCNESS+NESSIE | 说明 3 个公共语料库代表性、随机抽样工具（Filelister 等）、为何未收小学组（样本不足 1,000） | **完全复刻 Garner (2016) 5 条**：元数据、仅内槽、5词查4词重叠、无意义单位、拼写纠错 | 无（筛后取每组 Top 100） | 语言极平实、不炫技，一步接一步（Step 1–Step 5）非常像真人论文 |
| **邵静 (2023)** 硕论（结论段） | 中西应用语言学硕论结论各 92 篇（约 11 万词/组） | 学科评估 B- 以上 + 覆盖七大区三类高校；西方取 QS 前 350/500 + 母语者；**3 条论文入选标准 + 3 步文本清理** | 全留首/中/尾槽，对首/尾槽加词性一致性要求；人工删主题词、不完整框、跨两分句框 | 报最终保留数（CMTC 582/342; WMTC 159/81） | **唯一把中西方结论段边界差异讲得很细的硕士论文**（西方常把局限放讨论段末） |
| **侯淼 (2024)** 硕论（引言） | 国内硕/博/国际期刊引言各约 20 万词 | 分层随机（区域+三类高校）；国际期刊按 JIF 选 10 刊（引 Nwogu 1997 代表性/可及性，不区分作者母语）；**1 句话交代手工删文内引文** | 仅内槽 + 5词查4词重叠 + **3 条人工筛选**（无意义单位、纯数字变体、主题词） | **报删前删后数**：4,494→2,792 等 | 极清楚地论证了“国际期刊为何不区分作者是否英语母语者”（引 Hyland 2015） |

---

## 二、前人怎么讲“筛选合格语料与文本清理”？（5 个常见板块与原话范例）

仔细读完 15 篇原文会发现，前人在“语料筛选”上**最下功夫的地方其实不在写代码细节，而在证明“我的语料代表性强、两组可比、边界划得合理”**。常见写法固定由以下 5 块组成：

### 1. 交代语料来源、权威性与抽样原则（1–2 段 + 1 张语料表）
- **选刊/选校怎么说服读者**：国际顶刊和国内硕论几乎都用**影响因子（JIF）+ 学科排名 / 专家背书**：
  - **Lu et al. (2018, §2.1)**：*"The journals were selected based on their impact factors, with their representativeness confirmed by two experts in each discipline. For each journal, we first sampled 20 issues in the period 2012-2016 and subsequently sampled one RA per issue."*
  - **Liu et al. (2023, §4.1)**：*"We sought out five journals in each discipline that had achieved the top ranking in their field according to the 5-year impact factor... Specialist experts from each discipline were then consulted to confirm that these papers were suitably representative for our study."*
  - **侯淼 (2024, §3.2)**：直接援引 Nwogu (1997) 的两个经典原则（representativity and accessibility），并用 Hyland (2015) 解释为什么国际期刊不按作者是否母语者做二次筛选（*"academic English is not anyone's mother tongue... their research papers are of high quality and the language used in their articles are recognized by the disciplinary community"*）。

### 2. 明确写“排除掉哪些不合格文本”（通常 3–5 句话）
这一步最能体现研究者的严谨，而且完全没有 AI 味：
- **排除非实证/非正文栏目的文章**：
  - **吴思婷 (2024, §4.2.1)**：*"sampled every full-length research article per issue excluding the Forum, Reviews, and Corrigenda portion in this journal."*
  - **Golparvar & Barabadi (2020, §3.1)**：*"RAs with an empirical methodology were included and the discussion section of meta-analysis, review, and theoretical publications were excluded from the corpus."*
  - **邵静 (2023, §4.2)**：*"Firstly, only empirical studies were included in the research corpus in case research types might affect the results..."*
- **排除质量/长度异常或评分有分歧的样本**：
  - **Appel et al. (2024, §4.1)**：*"Although a large number of essays were initially evaluated, most of these were not included in the final corpora due to either grading inconsistencies or word counts that were deemed too high/low for the current project... essays were only added to each corpus if both raters placed the essay in question into the same category."*
  - **Garner (2016, §4.1)**：非常坦诚地交代哪些没用、哪些控不了：*"It should be noted that texts at the highest level, Level 16 (corresponding to C-2 in the CEFR), were not used in this study due to the comparatively small size of this section."* 接着还主动交代学生可能抄提示词、无法识别重复作者——这种克制而诚实的表述在评审眼里极受信任。

### 3. 交代“子语篇/结论段边界怎么划”（做论文分部研究必写！）
只要研究的是引言、讨论或结论段，前人都会专门花 1–2 段解释**遇到不规范标题或合并章节时怎么办**：
- **严卡独立标题派（Golparvar & Barabadi, 2020, §3.1）**：*"only those articles having a separate section entitled 'Discussion' were chosen and the articles having sections such as 'Results and Discussion' and 'Discussion and conclusion' were not included in the corpus."*
- **按交际功能灵活识别派（Lu et al., 2018; 吴思婷, 2024; 邵静, 2023）**：
  - **Lu et al. (2018, §2.1)**：交代无标题首节也纳入，因为其修辞功能与引言相同。
  - **吴思婷 (2024, §4.2.2)**：援引 Yang & Allison (2003, 2004) 将标题分为 *major standard headings*、*varied functional headings*（如 *Concluding Remarks*）和 *content headings*（如 *Limitations of the Study*），说明怎样据此把结论段单独抽进 CoC。
  - **邵静 (2023, §4.2)**：先剔除讨论与结论完全混写、无法拆分的论文；再专门说明西方硕论有时把 *limitations, future directions, and implications* 放在讨论段末尾，因此将其并入结论语料以保证中西可比性。

### 4. 人机对比研究怎么讲“AI 语料生成与质量控制”
**Jiang & Hyland (2024, §4.1)** 是 *Applied Linguistics* 等级顶刊的现成范本，只用了 **2 个非常平实的自然段**：
- 第一段说明人类对照组来源（LOCNESS 145 篇英国大学生议论文及具体话题）；
- 第二段说明如何设计提示词（参考 prompt 文献，给出角色、语境、体裁和字数要求），**原文直接贴出一条完整示例 prompt**，然后用两句话收尾：*"We used the same prompt template with different topics specified in the bracketed topic slot. This helped to avoid variation in the generated outputs. ChatGPT 4.0 was applied for the essay generation..."*——绝不过度堆砌技术参数，但关键的可复现信息（模型、提示词模板、词数对照表）一个不落。

### 5. 文本预处理与版面噪声清理（注意：前人都写得极短！）
这是最容易被 AI 写成“工程文档”的地方，看看真实顶刊和硕士论文到底写了多长：
- **Lu et al. (2018, §2.1)**（总共 1 句话）：*"All files were manually checked for errors resulting from the conversion process, and information unnecessary for p-frame identification were eliminated, including parenthetical citations, footnotes, and mathematical formulas."*
- **Cunningham (2017, §2.1)**（总共 2 句话）：*"Each file was further prepared by removing elements not of interest to this study that might otherwise interfere with the analysis: header, abstract, references and appendices... Unlike McGrath and Kuteeva (2012), mathematical symbols were not removed, being instead viewed as integral parts of the text."*
- **吴思婷 (2024, §4.2.1)**（总共 2 句话）：*"All files are manually checked for errors resulting from the conversion process. Elements that are not of interest to this study were removed including the header of RAs, section headings, abstract, footnotes, references, appendices, and acknowledgments."*
- **邵静 (2023, §4.2)**（总共 3 句话）：*"Firstly, the titles or subtitles were deleted. Secondly, the complete citation had to be deleted except in the case in which the citation was inserted in the authors' words. Thirdly, the content in brackets were deleted, especially when they were not in the final part of a sentence."*

> **启示**：在正文里写文本清洗，**2–4 句话把删了什么、留了什么说清楚就够了**；至于缩写白名单具体有多少个、正则怎么处理 `X.` 之类的实现细节，放代码仓库或最多在脚注/附录提一句即可，绝不能塞进正文第四章！

---

## 三、前人怎么讲“筛选合格短语框架（人工清洗）”？（6 条通用标准与原话对照）

通读 15 篇文献的 `Manual Filtering / Manual Refinement / Manual Revision` 小节后，几乎所有研究都在同一套 **6 条常见标准**里挑选 2–5 条来写，而且普遍采用最质朴的 **`First, ... Second, ... Third, ... Finally, ...`** 段落结构。

### 标准 1：不跨标点 / 不跨句界与分句边界
- **Gray & Biber (2013, p. 112)**：*"store each four-word sequence that did not cross (i) punctuation boundaries (including commas) in the written corpus, and (ii) turn boundaries in the spoken corpus."*
- **Grabowski (2015, p. 270)**：*"only those PFs based on contiguous sequences of four words that are neither divided by sentence or clause boundaries (i.e. by full-stops, semi-colons or commas etc.) nor contain numbers will be analyzed in the study."*
- **Yan et al. (2024, p. 1694–1695)**：*"First, any p-frames that were separated by punctuation were excluded (e.g., last \* I went in Last year, I went to Shanghai.)."*
- **Lu et al. (2018, §2.2.2)**：*"crossed clausal boundaries (e.g. organized as follows the \* section) were excluded."*
- **吴思婷 (2024, §4.3.2)**：*"Second, frames that crossed clausal boundaries were removed (e.g., of the \* and the, and \* as well as, in this article \* have)."*
- **邵静 (2023, §4.4.2)**：*"the phrase frames that crossed two clauses were deleted (e.g. the \* of this study the)."*

### 标准 2：剔除无完整语义或无语篇功能的残片（几乎全员引用 Römer 2010）
- **Römer (2010, p. 306)**：直接引用 Stubbs (2007, p. 181)：*"there is no purely automatic way of identifying phrasal units of meaning."* 并举例删去 *in which the*, *of the book the*, *the other hand the*, *of the \**，同时说明必须通过索引行（concordance analysis）把高频项放回原文看它是不是独立语义单位。
- **Garner (2016, §4.2)**：*"Fourth, similar to Römer (2010), any 4-frames that did not constitute meaningful units were removed. For example, the p-frame the \* twice a (e.g. the floor twice a, the dogs twice a), while highly frequent in A2 texts, was removed as it did not constitute a phrase with a distinct pragmatic or discourse function."*
- **陈天歆 (2023, §3.6)**、**吴思婷 (2024, §4.3.2)**、**侯淼 (2024, §3.3.2)**：几乎一字不差地沿用 Römer (2010) + Garner (2016) 的表述框架（*"First/Fourth, following Römer (2010), any p-frames that did not constitute meaningful units were removed. For example, [本语料反例], despite its high frequency in ..., was discarded as it did not constitute a phrase with a distinct pragmatic or discourse function."*）。
- **Yan et al. (2024, p. 1695)**：举例删去 *to the \* of*，理由是回看语料发现它多来自 5 词结构 *thanks to the development/help of*，拆成 4 词语义不完整。

### 标准 3：槽位位置取舍与“封闭词块 + 任意尾槽”
这里学界有清晰的**两条路线**，前人都会用 2–3 句话站队并给理由：
- **路线 A（只留中位槽，直接排除首尾槽）**：Römer (2010)、Gray & Biber (2013)、Grabowski (2015)、Garner (2016)、Golparvar & Barabadi (2020)、Liu et al. (2023)、陈天歆 (2023)、侯淼 (2024)、Yan et al. (2024)。标准理由是：首/尾可变槽（`*BCD`, `ABC*`）本质上是更短的连续词块（lexical bundles）或更长框架的残片，空槽常被无规律虚词填充，不便做定性分析。
- **路线 B（去掉首槽，保留中位和末位槽，再手工剔除“词块+任意尾槽”）**：**Lu et al. (2018, §2.2.1–2.2.2)** 与 **吴思婷 (2024, §4.3.1–4.3.2)**。
  - **Lu et al. (2018)**：*"we decided to discard p-frames with an initial variable slot as most of them crossed phrasal or clausal boundaries (e.g. \* a growing body of)... Finally, frames which could be better represented as a lexical bundle (e.g. on the one hand \*, where the slot can be filled by virtually any word) were also excluded."*
  - **吴思婷 (2024)**：*"Third, frames were excluded which contain fragments that can be better understood as a lexical bundle and any words can fill in the slot (e.g., on the one hand \* with variants of and, the, or, he, china, etc.)."*
- **路线 C（全留首/中/尾槽，手工要求槽位词性一致）**：**邵静 (2023, §4.4.1)** 认为全删首尾槽会丢失信息，因此保留三类，但要求首/尾槽大部分变体须同词性、具一定语义倾向（不能什么词都能填）。

### 标准 4：重叠与跨长度包含去重
不同研究处理重叠的讲法都非常直白，基本不写复杂公式，而是**用 1–2 个真例子把原则讲明白**：
- **单长度研究（用 5 词查 4 词，留高频者）**：Garner (2016)、Golparvar & Barabadi (2020)、陈天歆 (2023)、侯淼 (2024)：
  - *"Third, possible 4-frame overlap was checked by examining lists of 5-frames. For example, the p-frames the fourth \* of and fourth \* of my were found to be members of the same 5-frame the fourth \* of my. In cases of overlap, only the 4-frame with the highest overall frequency was kept."*（Garner, 2016, §4.2）
- **多长度研究（删掉被更长框架包含的短框）**：
  - **Lu et al. (2018, §2.2.2)**：*"Second, frames which could be subsumed under larger frames were discarded. For example, the article is \* as was removed as it was part of the article is \* as follows."*
  - **Appel et al. (2024, §4.2.1)**：*"we eliminated this overlap by only keeping bundles of maximal length. In other words, in any case where a shorter PF was identified that could be placed within the boundaries of a longer sequence, the shorter sequence was removed from the analysis."*
- **上下文判断派（Jiang & Hyland, 2024, §4.3）**：*"For overlapping sequences where two 3-word bundles are actually part of a 4-word string (e.g. is crucial for and crucial for the), we read a wider context to decide whether to merge the two or count them separately."*

### 标准 5：剔除元数据、数字、专名与过窄主题词
- **数字与时间/章节编号**（特别注意吴思婷和侯淼的“理由话术”，极好用！）：
  - **吴思婷 (2024, §4.3.2)**：*"Finally, frames were removed if their variants were mainly numbers that indicate time (e.g., over the past \* years with variants of 50, 30, fifty, etc.), or the frame itself contained unmeaningful numbers (e.g., et al 2011 \* and). The p-frames stated above would have excessively high overall variability scores and would not be accurate measures of the lexical diversity across different part-genres."*
  - **侯淼 (2024, §3.3.2)**：引 Tan & Römer (2022)，举例删 *chapter \* is the*（填词全是 *one/two/three/four/five*），同样强调这类框会虚高变异性得分。
  - **Liu et al. (2023, §4.3)**：1 句话并列删掉 4 类——*topic-specific frames (e.g., chromosome \* in), frames with random numbers (e.g., of \* 2), frames that express time, place, pressure, temperature, length, etc. (e.g., ml \* of, hr \* for) and meaningless frames composed of the words figure, fig (e.g., Figure 1 \* a).*
- **文本/主题高度依赖词**：
  - **Jiang & Hyland (2024, §4.3)**：*"manually excluding those with text-dependent noun phrases (e.g. 'in the United Kingdom')."*
  - **邵静 (2023, §4.4.2)**：*"the topic-related phrase frames were deleted."*
  - **侯淼 (2024, §3.3.2)**：删 *of Chinese \* learners*、*EFL learners' of*。

### 标准 6：拼写变体处理与人工筛选防偏见
- **拼写合并**：Garner (2016) 与陈天歆 (2023) 都在最后一条（*Lastly...*）用 2 句话说明检查并合并拼写错误或变体，并举 1 个例子（如 *teusday → tuesday*）。
- **防主观偏见**：
  - **Lu et al. (2018, §2.2.2)**：一句话极高级——*"To avoid researcher bias, only items marked as 'exclude' by all researchers were excluded."*
  - **Jiang & Hyland (2024, §4.3)** 与 **Liu et al. (2023, §4.3)**：独立编码 10% 或全量后报告一致率（97%–98%），分歧当面讨论解决。

---

## 四、对比启示：为什么真人论文读起来“自然可信”，而 AI 写法一眼穿帮？

把这 15 篇真人文献和常见的 AI 生成方法论放在一起对比，差距非常明显：

| 对比维度 | 真人顶刊 / 优秀硕论的实际写法 | 容易露馅的 AI 工程腔写法 |
|---|---|---|
| **小节篇幅** | 语料清理 2–4 句话；人工筛选 **1–2 段（120–250 英文词）** | 动辄五六个子标题、三大张表格、上千字“协议说明书” |
| **规则命名** | 用最朴素的序数词：`First, ... Second, ... Third, ... Finally, ...` | 给规则编代码号（`A1`, `C1_FRAGMENT`, `R2_FINAL_BUNDLE_OPEN`）或套用 `铁律 / 护栏 / 一票否决 / 三层架构` |
| **数字汇报粒度** | 只报最核心的数字：语料篇数/词数表；最多再报一个“筛选前总数 → 筛选后总数”（如 Lu et al. 594→370），取 Top 100 的研究甚至不逐条报删了多少 | 像医学 PRISMA 综述一样，给每条细则逐项列减法漏斗（`−2,312`, `−692`, `−257`, `−474`…） |
| **说理方式** | **先引 1–2 篇前人文献，再用 1–2 个自己语料里的真例子说明**（如 *of the \* and the*、*on the one hand \**） | 堆砌抽象方法论名词（`token-span containment`, `boundary-bounded`, `orthographic consolidation`, `sensitivity regime`） |
| **交代争议与局限** | 非常克制、平实，用 1–2 句话点明（如 Garner 坦承未收 C2、无法排除同一作者；邵静说明西方硕论局限位置不同） | 过度防御、把所有潜在审稿质疑写成“三层防线”或“问答话术” |

---

## 五、给本研究论文第四章的实操建议（什么写正文，什么留后台）

结合同导师 **吴思婷 (2024)**、**Lu et al. (2018)**、**Garner (2016)** 和人机对比标杆 **Jiang & Hyland (2024)** 的真实尺度，我们第四章最地道、最不显 AI 味的写法是：

1. **4.2 语料构建（约 2–3 段 + 1 张语料表）**：
   - 人类语料：选刊依据（影响因子/学科代表性）→ 筛选标准（只收实证论文、明确结论段边界，引用 Yang & Allison 2003/2004 与吴思婷 2024）→ **2 句话写完文本清理**（删页眉、标题、脚注、参考文献与附录，核查转码错误）。
   - 机器语料：完全仿照 **Jiang & Hyland (2024, §4.1)**——说明模型与配对输入方式、贴一条简明提示词示例、说明生成后同样做了格式清理，最后用一张简洁的语料统计表（篇数、总词数、篇均词数）收尾。
2. **4.3.1 自动提取设置（约 2 段）**：
   - 依次说明 4 个常规决策：工具（自编 Python 脚本，并一句说明不跨句/括号标点、保留常见缩写、合并英美拼写变体）→ 长度（4/5/6 词）→ 槽位（删首槽留中/尾槽，引 Lu et al. 2018; Wu 2024）→ 阈值（变体 `floor=1` + 框架 ≥8 次、≥5 篇、≥2 变体，引 Gray & Biber 2013; Forsyth & Grabowski 2015; Yan et al. 2024）。
3. **4.3.2 人工筛选与去重（控制在 1–2 段、4 条标准，约 200–260 英文词）**：
   - `First,` 删跨短语/并列的不完整残片（引 Römer 2010; Lu et al. 2018; Wu 2024，举 *of the \* and the*、*the \* and the*）；
   - `Second,` 删“完整过渡词块 + 逗号后开放尾槽”以及并列逗号拼接串（引 Lu et al. 2018; Wu 2024，举 *on the one hand \**、*at the same time \**）；
   - `Third,` 删被单一保留长框覆盖 90% 及以上的重叠短框（引 Garner 2016; Lu et al. 2018; Appel et al. 2024，举 *would be interesting to \** 和 *in \* of the* 一两个真例子）；
   - `Fourth,` 删纯数字、非词项或过窄专名拼接（引 Shao 2023; Wu 2024）；
   - 最后用 **2 句话**自然收尾：说明我们也对照了更严格的“严禁跨逗号”和“仅留中位槽”口径，主要人机差异方向保持一致。
4. **其余所有高颗粒度审计材料（21,088 条零跨句校验、418 条拼写合并表、90 条去重追踪表、四口径对照表）**：
   - **全部留在 GitHub 仓库与本地 Excel 备查**，正文一字不炫技；盲审或答辩专家真问到了，直接亮数据秒回——这才是真正成熟的应用语言学研究者的做法。

---

## 六、可直接借鉴的真人原句表达库（均摘自上述 15 篇原文）

- **交代文本清理**：
  - *"All files were manually checked for errors resulting from the conversion process, and information unnecessary for p-frame identification were eliminated, including..."* (Lu et al., 2018, §2.1)
  - *"Elements that are not of interest to this study were removed, including..."* (Cunningham, 2017, §2.1; Wu, 2024, §4.2.1)
- **交代标点边界**：
  - *"...store each sequence that did not cross punctuation boundaries in the written corpus."* (Gray & Biber, 2013, p. 112)
  - *"First, any p-frames that were separated by punctuation were excluded (e.g., ...)."* (Yan et al., 2024, p. 1694)
- **引出人工筛选**：
  - *"Once these candidate lists were generated, they were subjected to further manual refinement / manual filtering."* (Garner, 2016, §4.2; Liu et al., 2023, §4.3; Chen, 2023, §3.6)
  - *"As Stubbs (2007, p. 181) notes, 'there is no purely automatic way of identifying phrasal units of meaning.'"* (Römer, 2010, p. 306)
- **交代残片与跨分句剔除**：
  - *"First, following Römer (2010), p-frames that did not constitute meaningful units were removed. For example, ..., despite its high frequency, was discarded as it did not constitute a phrase with a distinct pragmatic or discourse function."* (Garner, 2016; Wu, 2024; Hou, 2024)
  - *"Second, frames that were linguistically incomplete or crossed clausal boundaries (e.g., ...) were excluded."* (Lu et al., 2018, §2.2.2)
- **交代词块 + 尾槽剔除**：
  - *"Finally, frames which could be better represented as a lexical bundle (e.g., on the one hand \*, where the slot can be filled by virtually any word) were also excluded."* (Lu et al., 2018, §2.2.2)
- **交代重叠去重**：
  - *"Second, frames which could be subsumed under larger frames were discarded. For example, ... was removed as it was part of ..."* (Lu et al., 2018, §2.2.2)
  - *"In any case where a shorter PF fell within the boundaries of a longer sequence, the shorter sequence was removed from the analysis."* (Appel et al., 2024, §4.2.1)
- **交代拼写合并**：
  - *"Lastly, variants were checked for spelling differences, with American and British spelling variants combined so that..."* (改编自 Garner, 2016, §4.2; Chen, 2023, §3.6)
- **交代人机提示词控制**：
  - *"We used the same prompt template with different topics specified in the bracketed slot. This helped to avoid variation in the generated outputs."* (Jiang & Hyland, 2024, §4.1)
