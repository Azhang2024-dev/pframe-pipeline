# 短语框架提取与筛选方法说明（论文第四章备忘底稿）

> 本文档按应用语言学实证论文（参考吴思婷 2024 §4.3、陈天歆 2023 §3.6、邵静 2023 §4.4 及 Lu et al. 2018 §2.2）的常规写法，平实记录本研究的切分、提取、去重和人工筛选步骤，方便后续直接整理进论文第四章，也便于答辩时查证每个决定是怎么做的。

---

## 一、语料预处理与提取设置

在正式提取短语框架前，先对 500 篇人类结论段和 500 篇机器结论段做统一清理，避免标点和格式干扰：

1. **按句子和括号边界切分**：提取时不跨越篇目、段落、句末标点（`. ? ! ;`）、冒号、括号、破折号和引号（参考 Gray & Biber, 2013, p. 112；Lu et al., 2018, §2.1；邵静, 2023, §4.2；Yan et al., 2024, p. 1695）。常见学术缩写（如 *et al.*, *e.g.*, *i.e.*, *vs.*, *p.*, *U.S.*）中的点不当作句末断开；但在普通词后面的单字母平台名（如 *on X. First...*）仍正常断句。
2. **句内逗号的处理**：主分析不强行在句内逗号处断开，以免把结论段常见的句首状语框架（如 *in this article, we \**）全部切掉（与吴思婷, 2024 一致）；但同时统计每条候选的跨逗号比例，并另跑了一组“所有逗号一律断开”的对照检验（参考 Gray & Biber, 2013；Yan et al., 2024），确认人机变异性对比方向完全不变。
3. **非词项清理与英美拼写合并**：
   - 剔除纯数字、非英文符号和引文缩写（如 *e.g.*, *et al.*），保留学科常用的习得代码（*L1*, *L2*, *L3*, *LX*）；保留词内连字符（如 *second-language*）和所有格撇号（如 *study's*）。
   - 参照 Garner (2016, p. 39) 和陈天歆 (2023, §3.6)，合并明确的英美拼写变体（如 *generalize / generalise*、*behavior / behaviour*、*modeling / modelling*），避免同一个词因为拼写习惯不同被算成两个变体；姓氏类词（如 *Gray*）不做替换。
4. **长度、槽位与频次阈值**：
   - 同时提取 4 词、5 词、6 词单空槽框架；
   - 参照 Lu et al. (2018, §2.2.1) 和吴思婷 (2024, §4.3.1)，**去掉首位可变槽**（因为首位槽经常横跨前一小句结尾），保留中位槽和末位槽；另做一组“仅留中位槽”的对照检验（参考 Römer, 2010；Garner, 2016；陈天歆, 2023），结果方向一致；
   - 变体层不设最低频次门槛（即 `floor = 1`，保留单次出现的合法填充词，参考 Gray & Biber, 2013；Forsyth & Grabowski, 2015；Yan et al., 2024），复现性在框架层控制：**总频次 ≥ 8**（约 40 次/百万词）、**至少出现在 5 篇不同文章中**、**至少有 2 个不同填充词**。

---

## 二、跨长度去重与人工筛选规则

自动提取出候选清单后，按以下四条标准进行去重和人工筛选（人机两侧标准完全一致）：

1. **去掉没有完整意义的残片与跨短语拼接**（参考 Römer, 2010；Lu et al., 2018, §2.2.2；吴思婷, 2024, §4.3.2）：
   - 删去横跨并列结构或介词短语边界、看不出完整句法或语篇功能的片段，例如 *of the \* and*、*the \* and the*、*of the \* and the*、*and \* as well as*、*in the \* and*、*paper we have \**。
   - **说明**：Gray & Biber (2013) Table A1 当年采取纯归纳、未做人工剔除，因此表里保留了 *of the \* and* 和 *the \* and the*；本研究借用 Gray & Biber 的三分类结构体系，但在候选清洗上遵循后来 Lu et al. (2018) 与吴思婷 (2024) 的人工筛选规范，将这类残片统一删去。
2. **去掉“固定词块 + 逗号后任意续接”的尾槽框架**（参考 Lu et al., 2018, §2.2.2；吴思婷, 2024, §4.3.2）：
   - 前面固定部分本身已经是完整的过渡词块，后面的空槽只是逗号后随便接的新句子开头，例如 *on the one hand \**、*on the other hand \**、*at the same time \**、*at the same time the \**。
   - 同理，因并列枚举逗号或插入语逗号拼接成的伪序列（如 *larger and more diverse samples \**、*they do not however establish \**）也予以剔除。
3. **去掉被更长框架几乎完全包含的重复短框**（参考 Garner, 2016, p. 39；Lu et al., 2018, §2.2.2；Appel et al., 2024, p. 4）：
   - 如果一条 4 词或 5 词框架在原文中 **90% 及以上**的出现位置，都直接落在某一条保留下来的更长框架里面，就删去短框，避免同一句型在不同长度里重复计数。
   - 例如：人类 5 词的 *would be interesting to \** 全部（100%）落在 6 词 *it would be interesting to \** 里，因此只留 6 词；机器 4 词的 *in \* of the* 有 96%（119/124 次）落入机器 5 词 *in light of the \** 里，故在机器侧去重，而人类侧的 *in \* of the* 搭配多样（*terms, case, view, light, context*），自然保留。
   - **先后顺序注意**：人工确认要删掉的无效长框（如 *on the other hand \**、*at the same time \**）必须先剔除，再做最终的跨长度去重，这样才不会误伤合法的 4 词框架（如 *on the \* hand*）。
4. **去掉过窄的学科专名拼接与明显无意义的拼写/格式噪音**（参考邵静, 2023, §4.4.2；陈天歆, 2023, §3.6）：
   - 例如只绑定某一具体子方向缩写或专名的框架（如 *english for academic purposes \**）。

---

## 三、前人文献收录与边缘争议怎么判？

筛选中会遇到一些“不算明显残片，但不同学者做法不一样”的边界条目（Excel 中已全部标红，方便逐条核对）。我们的处理原则很简单：

- **硬标准优先**：明显跨句、明显残片、或者 90% 以上被更长保留框架包含的，哪怕前人单长度或未清洗名单里出现过，本研究也不收录。
- **看本语料原文决定独立性**：例如 *be \* to the* 和 *be \* in the*，先回查人类原文左接词，发现 *be \* to the* 前面只有 24% 是 *to*，其余分散在 *can / may / should / must / will / could also* 等多个情态动词上，并不是 *to be \* to the* 的截断，而是独立的被动谓语结构，同时 Gray & Biber (2013) 和邵静 (2023) 也都收录了这类结构，因此有理据保留。
- **待最终拍板的 4 类边界口径**（定好后全表统一执行，并写入第四章）：
  1. 句首状语带逗号框架（如 *in this study \**、*in this paper \**、*in this \* we*）：是否与吴思婷 (2024) 一致保留？
  2. 相对完整的短语 + 末位槽（如 *the present study \**、*the current study \**、*as well as \**）：是否保留？
  3. 机器侧高频左截断结构（如 *findings should be \**、*not establish that \**、*be \* in light of the*）：是统一按语境筛选，还是严格只靠 90% 去重线不人为多删机器框？
  4. 带并列连词的明确语义框架（如 Gray & Biber 收录的 *and the \* of*、吴思婷收录的 *the relationship between \* and*）：是否保留？

---

## 四、各阶段数量变化记录（备查）

> 注：以下为初筛统计，待上述 4 类红标口径拍板并完成人工审校后，更新为最终定稿数字。

- **人类结论段（500 篇）**：清理后入算词次 195,318；英美拼写合并 233 词型（762 词次）。达阈中+末位槽框架：4 词 1,085 条、5 词 156 条、6 词 8 条；90% 跨长度去重分别去掉 10 条、9 条、0 条。
- **机器结论段（500 篇）**：清理后入算词次 211,555；英美拼写合并 185 词型（964 词次）。达阈中+末位槽框架：4 词 1,368 条、5 词 399 条、6 词 119 条；90% 跨长度去重分别去掉 26 条、45 条、0 条。

---

## 五、论文第四章参考写法（英文，仿吴思婷 2024 / 陈天歆 2023 风格）

### Automatic Extraction and Manual Filtering

P-frames of four, five, and six words with a single variable slot were extracted from the two corpora using a custom Python script. To prevent sequences from crossing sentence or clause boundaries, extraction stopped at document, paragraph, sentence, colon, bracket, and dash breaks (Gray & Biber, 2013; Lu et al., 2018; Shao, 2023). Common academic abbreviations such as *et al.*, *e.g.*, *i.e.*, and *vs.* were protected so that their periods did not split a sentence. Numerals and special symbols were excluded, whereas discipline codes (*L1*, *L2*, *L3*, and *LX*) were kept. Following Garner (2016) and Chen (2023), obvious American and British spelling variants (such as "generalize" and "generalise", or "behavior" and "behaviour") were merged so that spelling habits did not inflate slot counts.

Following Gray and Biber (2013) and later discussions of frequency thresholds (Forsyth & Grabowski, 2015; Yan et al., 2024), no minimum frequency limit was set for individual slot fillers. Instead, recurrence was controlled at the frame level. Each p-frame had to occur at least 8 times (about 40 times per million words), appear in at least 5 texts, and take at least 2 distinct fillers. In line with Lu et al. (2018) and Wu (2024), frames with an initial variable slot were excluded because they often cross clause boundaries. Frames with medial or final slots were kept for further screening.

The extracted lists were then cleaned through manual filtering and overlap removal. First, following Römer (2010), Lu et al. (2018), and Wu (2024), incomplete fragments cutting across phrase or coordination boundaries were removed (e.g., *of the \* and the*, *the \* and the*, and *and \* as well as*). Second, fixed transitional bundles followed by an open final slot across a comma were excluded (e.g., *on the one hand \** and *at the same time \**). In these cases, the final slot simply picks up the opening word of the following clause.

Third, shorter frames that overlapped heavily with a retained longer frame were removed to avoid double counting across lengths (Garner, 2016; Lu et al., 2018; Appel et al., 2024). Specifically, a shorter frame was excluded if 90% or more of its occurrences fell inside a single retained longer frame. For instance, *would be interesting to \** was removed from the human 5-word list because every instance occurred within the 6-word frame *it would be interesting to \**. Similarly, *in \* of the* stayed in the human 4-word list because it took varied fillers (*terms, case, view, light*), but it was removed from the machine list because 96% of its occurrences came from *in light of the \**. Invalid longer frames were removed before final overlap checking so that excluded strings did not remove valid shorter frames such as *on the \* hand*.

Finally, previous studies differ on whether to allow commas inside a frame or final variable slots (Gray & Biber, 2013; Garner, 2016; Wu, 2024; Yan et al., 2024). Additional checks were therefore run under stricter settings that split at every comma and kept medial slots only. All main contrasts between the human and AI corpora remained consistent across these settings.
