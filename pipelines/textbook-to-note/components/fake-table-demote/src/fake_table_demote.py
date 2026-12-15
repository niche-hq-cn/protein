#!/usr/bin/env python3
"""把"看起来像表格、其实不是表格"的 markdown 块降级回纯文本行。

同一段内容在语料里可能以两种假表格形态出现，两者都来自 PDF 线框检测的误判：

  single-column   单列表格 `| THE DRUGS vviiii |` —— 页眉、目录行、书眉。
                  一列的"表格"就是一行文字两边加了竖线。某本书 104 个"表"里 33 个是这种。
  mostly-empty    图表坐标轴标签被线框检测捕获，例如应力-应变曲线被抽出成
                  `|  |  | Toe region |  | Damage region |`。判据：空单元格占比 > 70%。

不删除任何内容：单元格文字原样改写成普通行，所以按块内任意词 grep 仍然命中，
只去掉竖线脚手架与随附的 QC 标记。

本组件是原实现中纯文本判定的那一半：输入一段 markdown 字符串，输出降级后的字符串。
不读盘、不碰 PDF、不依赖任何第三方包。

用法：
  python fake_table_demote.py < input.md > output.md    # 过滤 stdin
  python fake_table_demote.py --stats < input.md        # 只在 stderr 打印计数
"""

from __future__ import annotations

import argparse
import re
import sys

EMPTY_CELL_RATIO = 0.70

# 图表的文字层被线框切成多块时，会把单词拆到不同单元格：
#   |  |  |  | Hyster | esis area |      <- "Hysteresis"
#   | Unloa | ding pat | h |  |  |       <- "Unloading path"
# 但"被拆开"本身不足以判定：真实表格的表头也会跨列（"Fiber type" 横跨两列，
# 这在真实的神经纤维分类表上验证过，早期更宽松的规则会毁掉它）。
# 区分二者的是体量：图表的标签簇只有几行，真实表格不是。
# 实测分离度 —— 图表块：2-3 行 / 2-3 处断词 / 50-67% 空；被拆表头的真实表格：6-16 行。
# 三个条件必须同时成立。
FRAGMENT_MIN_SPLITS = 2
FRAGMENT_MAX_ROWS = 4
FRAGMENT_EMPTY_RATIO = 0.40

_WORD_END = re.compile(r"[A-Za-z]$")
_WORD_CONT = re.compile(r"^[a-z]")

# "Table 15.4", "TABLE 3", "Tabelle 2.1"（德文教材）, "Tableau 1"（法文）
_TABLE_LABEL = re.compile(r"\b(?:Table|TABLE|Tabelle|Tableau)\s+[A-Z]?\d", re.I)

# 一个表格块，加上转换器写在它紧上方的可选装饰：`**[Table on page N]**` 标签
# 与任意 `<!-- ... -->` QC/续接标记。它们属于这张表，降级时不能把它们孤立留下。
BLOCK_RE = re.compile(
    r"(?:^\*\*\[Table on page \d+\]\*\*\n)?"
    r"(?:^<!--[^\n]*-->\n)*"
    r"(?P<rows>(?:^\|[^\n]*\|[ \t]*\n)+)",
    re.M)


def _rows(block_text: str) -> list[list[str]]:
    """把块文本切成二维单元格数组；分隔行（|---|:--:|）跳过。"""
    out = []
    for line in block_text.strip().splitlines():
        if set(line.strip()) <= set("|-: "):      # separator row
            continue
        out.append([c.strip() for c in line.strip().strip("|").split("|")])
    return out


def classify(block_text: str) -> str | None:
    """这块不是真表格就返回原因字符串，是真表格返回 None。"""
    rows = _rows(block_text)
    if not rows:
        return None
    # 否决权：书自己把它编号成 "Table 15.4"。不管形状多像伪表，作者说了它是表，
    # 这压过下面所有启发式。随机书样本上约 1.3% 的块因此被救回，而这些正是最不该丢的：
    # 合法的单列清单表 "Table 52.1"，或表头被切碎的真六列表（"Post|ure  X-ra|ys"）。
    # "Box 3.1" 故意不否决：边框侧栏是散文，降级成文本才是对的。
    if _TABLE_LABEL.search(" ".join(rows[0])):
        return None
    ncols = max(len(r) for r in rows)
    if ncols <= 1:
        return "single-column"
    cells = [c for r in rows for c in r]
    if not cells:
        return None
    empty_ratio = sum(1 for c in cells if not c) / len(cells)
    if empty_ratio > EMPTY_CELL_RATIO:
        return "mostly-empty"
    splits = 0
    for row in rows:
        for left, right in zip(row, row[1:]):
            if left and right and _WORD_END.search(left) and _WORD_CONT.match(right):
                splits += 1
    if (splits >= FRAGMENT_MIN_SPLITS and len(rows) <= FRAGMENT_MAX_ROWS
            and empty_ratio >= FRAGMENT_EMPTY_RATIO):
        return "word-split"
    return None


def demote(block_text: str) -> str:
    """把块的文字重新发成不带竖线的普通行。内容按构造保持不变。"""
    lines = []
    for row in _rows(block_text):
        text = " ".join(c for c in row if c).strip()
        if text:
            lines.append(text)
    return ("\n".join(lines) + "\n") if lines else ""


def process_text(text: str) -> tuple[str, dict]:
    """对整段 markdown 逐块判定并降级，返回 (新文本, 计数)。"""
    counts = {"single-column": 0, "mostly-empty": 0, "word-split": 0, "kept": 0}
    out, pos = [], 0
    for m in BLOCK_RE.finditer(text):
        reason = classify(m.group("rows"))
        if reason is None:
            counts["kept"] += 1
            continue
        counts[reason] += 1
        out.append(text[pos:m.start()])
        out.append(demote(m.group("rows")))
        pos = m.end()
    out.append(text[pos:])
    return "".join(out), counts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="demote fake markdown tables back to plain text")
    ap.add_argument("--stats", action="store_true", help="print counts to stderr")
    args = ap.parse_args(argv)
    text = sys.stdin.read()
    new, counts = process_text(text)
    if args.stats:
        sys.stderr.write(
            "single-column=%d mostly-empty=%d word-split=%d kept=%d\n"
            % (counts["single-column"], counts["mostly-empty"],
               counts["word-split"], counts["kept"]))
    sys.stdout.write(new)
    return 0


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):
        if getattr(_stream, "errors", None) == "strict" and hasattr(_stream, "reconfigure"):
            _stream.reconfigure(errors="replace")
    raise SystemExit(main())
