#!/usr/bin/env python3
"""把阅读框/讲题框/答案中的中文长段机械拆短。

这是排版辅助，不是语义改写。它会：
- 只处理 readpassage、readsolve、ans 环境；
- 按中文句号/问号/叹号拆段；
- 跳过 \\Verb、lstlisting、verbatim 等受保护内容；
- 跟踪花括号深度，不把命令参数内部拆开；
- 不在手动换行 \\\\ 附近制造空段。

处理后必须重新编译并抽查。用法：
    python split_reading_paragraphs.py ch1.tex ch2.tex [--dry-run]
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

TARGET_ENVS = ("readpassage", "readsolve", "ans")
PROTECTED_ENVS = {
    "grammarlist", "itemize", "enumerate", "choices", "longtable",
    "tabular", "tabularx", "codeblock", "lstlisting", "verbatim",
}
SENTENCE_END = "。！？"


def mask_protected(text: str) -> tuple[str, dict[str, str]]:
    """把不能拆的环境和行内代码替换成占位符。"""
    store: dict[str, str] = {}

    def save(match: re.Match) -> str:
        key = f"__PROTECTED_{len(store)}__"
        store[key] = match.group(0)
        return key

    # 先保护 LaTeX 注释，避免把注释行按句号拆成多个注释块。
    text = re.sub(r"(?m)(?<!\\)%.*$", save, text)
    env_pattern = r"\\begin\{(" + "|".join(PROTECTED_ENVS) + r")\}.*?\\end\{\1\}"
    text = re.sub(env_pattern, save, text, flags=re.S)
    text = re.sub(r"\\Verb\|.*?\|", save, text)
    text = re.sub(r"\\verb\|.*?\|", save, text)
    return text, store


def restore_protected(text: str, store: dict[str, str]) -> str:
    for key, value in store.items():
        text = text.replace(key, value)
    return text


def split_plain_paragraph(paragraph: str) -> str:
    stripped = paragraph.strip()
    if not stripped or "\n\n" in paragraph:
        return paragraph

    # 手动换行所在行不拆，避免 \\\\ 后出现空行导致 no line here to end。
    if r"\\\\" in stripped:
        return paragraph

    depth = 0
    pieces: list[str] = []
    start = 0
    i = 0
    while i < len(stripped):
        ch = stripped[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth = max(0, depth - 1)
        elif depth == 0 and ch in SENTENCE_END:
            # 保留结束标点和可能的右引号。
            end = i + 1
            if end < len(stripped) and stripped[end] in "”’\"":
                end += 1
            sentence = stripped[start:end].strip()
            if sentence:
                pieces.append(sentence)
            start = end
            i = end
            continue
        i += 1

    tail = stripped[start:].strip()
    if tail:
        pieces.append(tail)

    if len(pieces) <= 1:
        return paragraph
    return "\n\n".join(pieces) + "\n"


def process_environment(match: re.Match) -> str:
    begin, body, end = match.group(1), match.group(3), match.group(4)
    masked, store = mask_protected(body)

    # 按空行分段；只处理普通文本段，保护占位符所在段通常保持原样。
    paragraphs = re.split(r"\n\s*\n", masked)
    new_paragraphs = [split_plain_paragraph(p) for p in paragraphs]
    new_body = "\n\n".join(new_paragraphs)
    new_body = restore_protected(new_body, store)

    # 清理环境首尾多余空行。
    new_body = re.sub(r"^\s+", "\n", new_body, count=1)
    new_body = re.sub(r"\s+$", "\n", new_body, count=1)
    return f"{begin}{new_body}{end}"


def process_file(path: Path, dry_run: bool = False) -> int:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(\\begin\{(" + "|".join(TARGET_ENVS) + r")\})(.*?)(\\end\{\2\})",
        re.S,
    )
    new_text, count = pattern.subn(process_environment, text)

    # 花括号深度安全检查：若机械处理破坏括号，则不写回。
    if new_text.count("{") != text.count("{") or new_text.count("}") != text.count("}"):
        raise RuntimeError(f"{path}: 花括号数量变化，已阻止写入，请人工处理")

    if not dry_run and new_text != text:
        path.write_text(new_text, encoding="utf-8")
    changed = "would change" if dry_run else "changed"
    print(f"{path}: environments={count}, {changed}={new_text != text}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    for path in args.files:
        if not path.exists():
            print(f"ERROR: 文件不存在：{path}")
            return 1
        process_file(path, args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
