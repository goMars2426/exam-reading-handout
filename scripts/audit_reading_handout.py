#!/usr/bin/env python3
"""审计“阅读理解式”考试讲义章节。

检查项：
- \\kd{题型}{标题}{来源} 考点块；
- readpassage / grammarlist / keypoint；
- 七类句子成分关键词；
- 原题输入、原题 readsolve；
- 仿真题目数、答案数、loclabel 数；
- 每个答案去格式后的最小可见长度；
- 题目是否位于讲解框之后；
- 可选学科关键词 JSON。

用法：
    python audit_reading_handout.py ch1.tex ch2.tex \
        --min-answer-chars 55 --report audit.md
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED_ELEMENTS = [
    "同位语", "时间", "地点", "人物",
    "原因状语", "目的", "起因",
]

DEFINITION_MARKERS = (
    "也就是", "即", "称为", "叫做", "指的是", "表示",
    "用来", "用于", "属于", "是一种", "是一个", "是“", "是\"",
)

ENGLISH_TOKEN = re.compile(r"\b[A-Za-z][A-Za-z0-9_]*(?:\(\))?\b")
COMMON_TOKENS = {
    "A", "B", "C", "D", "T", "F", "AI", "ID", "UI", "URL", "URI",
    "JSON", "XML", "SQL", "API", "SDK", "PDF", "TeX", "LaTeX",
}


@dataclass
class BlockResult:
    index: int
    title: str
    ref: str
    orig: int = 0
    sim: int = 0
    answers: int = 0
    keypoints: int = 0
    passages: int = 0
    loclabels: int = 0
    solves: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def split_kd_blocks(text: str) -> list[tuple[str, str, str, str]]:
    matches = list(re.finditer(r"\\kd\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", text))
    blocks = []
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        blocks.append((
            match.group(1).strip(),
            match.group(2).strip(),
            match.group(3).strip(),
            text[match.end():end],
        ))
    return blocks


def count_sim_questions(body: str) -> int:
    total = 0
    for exlist in re.findall(r"\\begin\{exlist\}(.*?)\\end\{exlist\}", body, re.S):
        without_choices = re.sub(
            r"\\begin\{choices\}.*?\\end\{choices\}", "", exlist, flags=re.S
        )
        total += len(re.findall(r"\\item\b", without_choices))
    return total


def plain_tex_length(tex: str) -> int:
    # 去掉注释、命令名、行内代码分隔符、数学符号和空白；保留中文/英文正文计数。
    tex = re.sub(r"(?m)(?<!\\)%.*$", "", tex)
    tex = re.sub(r"\\[A-Za-z@]+", "", tex)
    tex = tex.replace("|", "")
    tex = re.sub(r"[\s{}$\\&^_~#]", "", tex)
    return len(tex)


def strip_protected_environments(text: str) -> str:
    protected = (
        "grammarlist", "itemize", "enumerate", "center",
        "longtable", "tabular", "codeblock", "choices",
    )
    pattern = r"\\begin\{(?:" + "|".join(protected) + r")\}.*?\\end\{(?:" + "|".join(protected) + r")\}"
    return re.sub(pattern, "", text, flags=re.S)


def english_term_warnings(body: str) -> list[str]:
    """建议性检查：白话正文中的英文词所在句或成分表是否像定义。"""
    passage_match = re.search(
        r"\\begin\{readpassage\}(.*?)\\end\{readpassage\}", body, re.S
    )
    if not passage_match:
        return []

    passage = passage_match.group(1)
    grammar_match = re.search(
        r"\\begin\{grammarlist\}(.*?)\\end\{grammarlist\}", passage, re.S
    )
    grammar = grammar_match.group(1) if grammar_match else ""
    prose = strip_protected_environments(passage)
    warnings: list[str] = []

    # 按中文句读切分；只检查较长的类名/方法名，避免普通选项字母噪声。
    sentences = re.split(r"[。；！？\n]", prose)
    for sentence in sentences:
        tokens = {
            t.rstrip("()") for t in ENGLISH_TOKEN.findall(sentence)
            if len(t.rstrip("()")) >= 4 and t.rstrip("()") not in COMMON_TOKENS
        }
        if not tokens or any(marker in sentence for marker in DEFINITION_MARKERS):
            continue
        undefined = []
        for token in sorted(tokens):
            # 成分表中若同时出现该词和定义标记，也算覆盖。
            if token in grammar and any(m in grammar for m in DEFINITION_MARKERS):
                continue
            undefined.append(token)
        if undefined:
            warnings.append("可能缺少就近同位语：" + ", ".join(undefined[:6]))
    return warnings[:8]


def load_keywords(path: str | None) -> dict:
    if not path:
        return {}
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("关键词 JSON 必须是对象：{考点标题片段: [关键词]}")
    return data


def keywords_for(title: str, table: dict) -> list[str]:
    for key, words in table.items():
        if key in title:
            return [str(w) for w in words]
    return []


def audit_file(
    path: Path,
    min_answer_chars: int,
    keyword_table: dict,
    english_warnings: bool = False,
    required_elements: list[str] | None = None,
) -> list[BlockResult]:
    if required_elements is None:
        required_elements = REQUIRED_ELEMENTS

    text = path.read_text(encoding="utf-8")
    blocks = split_kd_blocks(text)
    if not blocks:
        return [BlockResult(0, path.name, "", errors=["未找到任何 \\kd 考点块"])]

    results: list[BlockResult] = []
    for index, (kind, title, ref, body) in enumerate(blocks, start=1):
        result = BlockResult(index=index, title=title, ref=ref)
        result.passages = len(re.findall(r"\\begin\{readpassage\}", body))
        result.keypoints = len(re.findall(r"\\keypoint\s*\{", body))
        result.loclabels = len(
            re.findall(r"\\loclabel|前文定位|材料定位|教材定位", body)
        )
        result.solves = len(re.findall(r"\\begin\{readsolve\}", body))
        result.orig = len(re.findall(r"\\input\{parts/orig/(o\d+)\}", body))
        result.sim = count_sim_questions(body)

        answer_bodies = re.findall(r"\\begin\{ans\}(.*?)\\end\{ans\}", body, re.S)
        result.answers = len(answer_bodies)

        if result.passages == 0:
            result.errors.append("缺少 readpassage 题前白话前文")
        if result.keypoints == 0:
            result.errors.append("缺少 keypoint 必背题眼")

        missing_elements = [e for e in required_elements if e not in body]
        if missing_elements:
            result.errors.append(f"必备知识要素缺失：{missing_elements}")

        if result.loclabels < result.sim:
            result.errors.append(
                f"仿真 {result.sim} 题，但 loclabel 只有 {result.loclabels} 处"
            )

        if result.orig > 0 and result.solves == 0:
            result.errors.append("存在储备库原题，但缺少 readsolve 连贯讲题")

        if result.sim != result.answers:
            result.errors.append(
                f"仿真题目 {result.sim} 道，但 ans 答案块 {result.answers} 个"
            )

        for ans_index, answer in enumerate(answer_bodies, start=1):
            length = plain_tex_length(answer)
            if length < min_answer_chars:
                result.errors.append(
                    f"第 {ans_index} 个答案去格式后仅 {length} 字，"
                    f"少于 {min_answer_chars} 字，需补定位/错因/正确说法"
                )

        explanation_ends = [
            pos for pos in [body.find("\\end{readpassage}"), body.find("\\end{memo}")]
            if pos >= 0
        ]
        question_positions = [
            pos for pos in [
                body.find("\\input{parts/orig/"),
                body.find("\\begin{exlist}"),
            ] if pos >= 0
        ]
        if explanation_ends and question_positions:
            if min(question_positions) < min(explanation_ends):
                result.errors.append("题目出现在讲解框结束之前，未满足先讲后练")

        missing_keywords = [
            kw for kw in keywords_for(title, keyword_table) if kw not in body
        ]
        if missing_keywords:
            result.errors.append(f"学科关键词缺失：{missing_keywords}")

        if english_warnings:
            result.warnings.extend(english_term_warnings(body))
        results.append(result)

    return results


def render_markdown(path: Path, results: list[BlockResult], min_chars: int) -> str:
    total_errors = sum(len(r.errors) for r in results)
    total_warnings = sum(len(r.warnings) for r in results)
    orig = sum(r.orig for r in results)
    sim = sum(r.sim for r in results)
    lines = [
        f"# {path.name} 阅读理解式审计",
        "",
        f"- 考点块：{len(results)}",
        f"- 原题引用：{orig}",
        f"- 仿真题目：{sim}",
        f"- 答案最小可见长度：{min_chars}",
        f"- 错误：{total_errors}",
        f"- 英文同位语建议警告：{total_warnings}",
        "",
        "| # | 考点 | 原题 | 仿真 | 答案 | 前文 | 定位 | 讲题 | 错误 |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in results:
        lines.append(
            f"| {r.index} | {r.title} | {r.orig} | {r.sim} | {r.answers} | "
            f"{r.passages} | {r.loclabels} | {r.solves} | "
            f"{'；'.join(r.errors) if r.errors else '无'} |"
        )

    warning_blocks = []
    for r in results:
        if r.warnings:
            warning_blocks.append(f"### {r.index}. {r.title}")
            warning_blocks.extend(f"- {w}" for w in r.warnings)
    if warning_blocks:
        lines.extend(["", "## 同位语建议（非致命）", ""] + warning_blocks)

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapters", nargs="+", type=Path, help="章节 TeX 文件")
    parser.add_argument("--min-answer-chars", type=int, default=55)
    parser.add_argument(
        "--required-elements",
        type=str,
        default=",".join(REQUIRED_ELEMENTS),
        help="逗号分隔的必备要素关键词；传空字符串可关闭成分检查",
    )
    parser.add_argument("--expected-keywords", type=str, help="学科关键词 JSON")
    parser.add_argument(
        "--english-warnings",
        action="store_true",
        help="启用英文术语同位语启发式建议；可能有误报，不影响退出码",
    )
    parser.add_argument("--report", type=Path, help="把 Markdown 报告写入该路径")
    args = parser.parse_args()

    required_elements = [
        item.strip() for item in args.required_elements.split(",") if item.strip()
    ]

    try:
        keyword_table = load_keywords(args.expected_keywords)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"关键词配置错误：{exc}", file=sys.stderr)
        return 2

    all_markdown: list[str] = []
    failed = False
    for path in args.chapters:
        if not path.exists():
            print(f"ERROR: 文件不存在：{path}", file=sys.stderr)
            failed = True
            continue

        results = audit_file(
            path,
            args.min_answer_chars,
            keyword_table,
            english_warnings=args.english_warnings,
            required_elements=required_elements,
        )
        errors = sum(len(r.errors) for r in results)
        warnings = sum(len(r.warnings) for r in results)
        orig = sum(r.orig for r in results)
        sim = sum(r.sim for r in results)
        print(
            f"{path}: blocks={len(results)} orig={orig} sim={sim} "
            f"errors={errors} term_warnings={warnings}"
        )
        for result in results:
            for error in result.errors:
                print(f"  ERROR [{result.index} {result.title}] {error}")
        all_markdown.append(render_markdown(path, results, args.min_answer_chars))
        if errors:
            failed = True

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text("\n\n---\n\n".join(all_markdown), encoding="utf-8")
        print(f"report={args.report}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
