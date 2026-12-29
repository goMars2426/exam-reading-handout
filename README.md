# exam-reading-handout

一个面向零基础/文科型考生的应试复习讲义制作 Skill。它把题库原题、OCR 文本、AI 仿真、旧讲义和错题记录整理成“答案能在题前白话文中定位”的 XeLaTeX 中文复习资料。

## 适用场景

当你需要：

- 把选择题、判断题、填空题、简答题或编程题改成阅读理解式解析；
- 为每个首次出现的英文类名、方法名、参数名补中文同位语；
- 按考点因果链重排题目，同时保留原题号、来源和匹配度；
- 给 AI 仿真题添加独立的“AI 仿真贴合度”标签；
- 生成题前白话文、句子成分表、必背题眼、前文定位和逐项错因；
- 审计章节结构、答案长度、原题讲题和仿真定位数量；
- 辅助拆分长段、改善 XeLaTeX 中文排版并保留可编辑 `.tex` 源码。

## 目录结构

```text
exam-reading-handout/
├── SKILL.md
├── assets/
│   └── chapter_block.template.tex
├── references/
│   ├── latex-patterns.md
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

重启或重新加载技能后，当用户要求“按考点整理题库”“讲成能在题前找到答案”“每个英文名词都解释”“多分行”“生成 XeLaTeX 复习讲义”时即可触发。

## 审计脚本

脚本要求章节使用 `\kd{题型}{考点}{来源}` 组织考点，并配合 `readpassage`、`grammarlist`、`keypoint`、`readsolve`、`loclabel`、`exlist`、`ans` 等 LaTeX 环境/命令。

```powershell
python scripts/audit_reading_handout.py ch1.tex ch2.tex `
  --min-answer-chars 55 `
  --report audit.md
```

可选参数：

- `--expected-keywords keywords.json`：按考点标题配置必须出现的学科关键词。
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

- v0.1.0：从实际 XeLaTeX 应试讲义项目中提炼的首个通用版本。
