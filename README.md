# exam-reading-handout

一个面向零基础考生的应试复习讲义制作 Skill，同时支持理工科题库和文科主观题。它把题库原题、OCR 文本、AI 仿真、旧讲义和错题记录整理成“答案能在题前白话文中定位”的复习资料，可输出 Markdown 或 XeLaTeX PDF。

## 适用场景

当你需要：

- 把选择题、判断题、填空题、简答题或编程题改成阅读理解式解析；
- 为文科名词解释、简答、论述、辨析、材料分析和案例分析整理采分点、答题模板与标准样卷；
- 直接生成挖空默写、静态自测、答案速查、错题卡、间隔复习表和迁移题，而不是要求用户在聊天中交互答题；
- 为理工科首次出现的英文类名、方法名、参数名补中文同位语；
- 按考点因果链重排题目，同时保留原题号、来源和匹配度；
- 给 AI 仿真题添加独立的“AI 仿真贴合度”标签；
- 生成题前白话文、句子成分表、必背题眼、前文定位和逐项错因；
- 默认用“菜婶式”接地气语气讲解概念和错题：先给生活类比，再回到原文定位、错因/采分点和可誊写答案；
- 审计章节结构、答案长度、原题讲题和仿真定位数量；
- 辅助拆分长段、改善 XeLaTeX 中文排版并保留可编辑 `.tex` 源码。

## 目录结构

```text
exam-reading-handout/
├── SKILL.md
├── assets/
│   ├── chapter_block.template.tex
│   ├── coverage_matrix.template.md
│   ├── diagram_review_matrix.template.md
│   └── humanities_block.template.md
├── references/
│   ├── caishen-voice-mode.md
│   ├── diagram-review-workflow.md
│   ├── generation-pipeline.md
│   ├── humanities-mode.md
│   ├── latex-patterns.md
│   ├── learning-science.md
│   ├── repair-prompt-library.md
│   ├── static-output-patterns.md
│   └── source-handoff.md
└── scripts/
    ├── audit_reading_handout.py
    └── split_reading_paragraphs.py
```

## 安装

把整个 `exam-reading-handout` 文件夹复制到当前 AI Agent 的用户技能目录，例如：

```text
<workspace>/.user_skills/exam-reading-handout/
```

重启或重新加载技能后，当用户要求“按考点整理题库”“讲成能在题前找到答案”“每个英文名词都解释”“多分行”“生成 XeLaTeX 复习讲义”，或要求“菜婶模式/接地气讲题”时即可触发。题前白话和错题讲解默认采用菜婶语气，正式样卷仍保持书面表达。

## 文科模式

文科题目不硬套编程概念，而使用：

```text
背景 → 主体/对象 → 原因/目的 → 内容/过程 → 性质/特征 → 意义/局限
```

每道主观题配套“审题提示、材料/前文定位、采分点、答题模板、标准作答样卷、易错提醒”。可直接从 `assets/humanities_block.template.md` 开始。

## 菜婶接地气讲题语气

题前白话、概念解释和错题分析默认使用“菜婶式”讲解：先用买菜、做饭、排队、记账、快递、打车等生活场景建立理解，再回到教材定义、题目/材料定位、错误选项混淆机制或文科采分点，最后单独给出可誊写答案。

这不是让标准答案变成段子：样卷、评分细则、公式、代码命令和长方法名仍保持准确书面。用户明确要求“正式一点”“精简”“只要答案”“不要比喻”时，关闭或收窄口语层。完整骨架、示例和提示词见 `references/caishen-voice-mode.md`。

## 分步流水线与覆盖矩阵

为避免提示词文件增多后遗漏要求，批量生成和整章改造统一走 `references/generation-pipeline.md`：

```text
来源盘点 → 学科/题型判断 → 前置词与双锚白话 → 结构化可视化
→ 完整样例/题目解析 → 静态提取练习 → 口径与类比边界
→ 排版编译 → 审计目检 → 覆盖矩阵与修订记录
```

流水线把附录 D、附录 E、静态输出和图表核对要求合并为 G1—G13 门禁。每章输出覆盖矩阵，标明每个考点的方法落地位置；不适用项必须写原因，教材冲突和 OCR 不确定项进入存疑清单。模板见 `assets/coverage_matrix.template.md`。

## 图表生成与核对

技术图不直接交给文生图模型出成品，而按“原材料语义清单 → 结构稿 → 原图差异表 → 标准/教材口径核查 → 可编辑 SVG/TikZ → PDF 导出 → XeLaTeX 编译目检”执行。流程图可核查 ISO 5807，UML 图核查 OMG UML 2.5.1，业务流程图核查 BPMN 2.0.2/ISO IEC 19510；教材和真题的简化记法优先用于应试答案。详见 `references/diagram-review-workflow.md` 和 `assets/diagram_review_matrix.template.md`。

## 教学方法与静态输出

本 Skill 不做对话式刷题陪练，也不默认开发网页、数据库或提醒系统；学习方法全部转成可写入 Markdown/TeX 并编译为 PDF 的文本模块。

- `references/learning-science.md` 集中整理附录 D 七条讲解依据、附录 E.3 六步解释顺序、附录 E 十条制作原理，以及检索练习、间隔练习、生成效应、自我解释、交错练习、样例学习、认知负荷和反馈纠错的证据边界。
- `references/static-output-patterns.md` 提供挖空默写、样例淡出、交错题组、静态错题卡、间隔复习表和答案分离版结构。
- `references/repair-prompt-library.md` 提供附录 E.3 六步解释顺序、附录 E 十条制作原理、圈词补讲、长句拆解、分类纠错、文科主观题、费曼式讲稿、菜婶讲题和静态练习包提示词。
- `references/caishen-voice-mode.md` 定义默认接地气讲解层、关闭条件、输出骨架、类比边界和 Cursor/Intent/文科概念示例。

费曼技巧只作为“白话讲清—补缺口—例子—标准表述—纸面提取”的内容组织参考；它不是费曼本人提出且被单一实验完全验证的固定流程。

## 为什么不是全 Python 程序

这个 Skill 的主体是可阅读、可修改的 Markdown 工作流；Python 只承担批量审计、格式转换、题库解析和构建等确定性工作。语义讲解、考点取舍和答案生成仍由 AI 按规则完成。除非确实出现重复批量处理、结构化数据处理或自动构建需求，否则不默认开发 Web 应用、数据库或 GUI。

## 审计脚本

审计脚本面向使用 `\kd{题型}{考点}{来源}`、`readpassage`、`grammarlist`、`keypoint`、`readsolve`、`loclabel`、`exlist`、`ans` 等宏的 XeLaTeX 章节。文科 Markdown 模板目前以结构引导为主；若文科 XeLaTeX 自定义了不同宏，可通过 `--required-elements` 调整必备关键词，或传空字符串关闭固定成分检查。

```powershell
python scripts/audit_reading_handout.py ch1.tex ch2.tex `
  --min-answer-chars 55 `
  --report audit.md
```

可选参数：

- `--expected-keywords keywords.json`：按考点标题配置必须出现的学科关键词。
- `--required-elements "背景,主体,意义"`：覆盖默认必备要素；传空字符串可关闭固定成分检查。
- `--english-warnings`：输出英文术语可能缺少同位语的启发式建议；可能误报，不影响退出码。

## 短段拆分脚本

```powershell
# 只预览，不写回
python scripts/split_reading_paragraphs.py ch1.tex --dry-run

# 实际处理
python scripts/split_reading_paragraphs.py ch1.tex
```

该脚本只做机械排版辅助，会跳过列表、表格、代码块和 `\Verb` 内容，并检查花括号数量。处理后仍需人工抽查并重新编译 XeLaTeX。

## 内容边界

- 本仓库只包含通用 Skill 规则、模板和脚本，不包含任何真实题库、考生信息、来源压缩包或个人路径。
- AI 仿真贴合度不是题库匹配度，也不是考试命中率。
- 脚本不替代教师对答案口径、考纲范围和争议题的最终确认。

## 版本

- v0.4.3：把“菜婶接地气讲题”设为讲解区默认语气，明确口语类比与书面样卷分离、正式输出时关闭类比，并接入 G3/G4 门禁、提示词库和覆盖矩阵。
- v0.4.2：新增图表生成核对 SOP、图表差异/标准核查模板和 G13 图表门禁，要求交付可编辑 SVG/TikZ、PDF 导出和 XeLaTeX 目检结果。
- v0.4.1：把附录 E.3 六步解释顺序和附录 E 十条制作原理集中补入 `learning-science.md`，与附录 D 放在同一参考文件。
- v0.4.0：新增 A—N 分步生成流程图、G1—G12 统一门禁和考点覆盖矩阵模板，解决提示词增多后无法保证逐项落地的问题。
- v0.3.3：显式补入附录 D 七条讲解方法依据。
- v0.3.2：显式补入附录 E.3 概念解释六步顺序和附录 E 十条制作原理清单。
- v0.3.1：明确只做静态文本/PDF 输出，新增挖空默写、样例淡出、错题卡和间隔表等静态学习模块。
- v0.3.0：新增学习科学证据说明、增量补讲/费曼式讲稿提示词库和 Python 脚本边界。
- v0.2.0：新增文科主观题模式、Markdown 考点模板和可配置必备要素检查。
- v0.1.0：从实际 XeLaTeX 应试讲义项目中提炼的首个通用版本。
