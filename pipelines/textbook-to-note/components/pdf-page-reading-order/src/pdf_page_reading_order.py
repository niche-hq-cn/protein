"""
pdf-page-reading-order — 把 PDF 的一页还原成"人能读的顺序"的纯文本

职责边界（只做这一件事）：
    输入一个已打开的 PDF 页对象 → 输出该页的可 grep 正文 + 该页图/表引用个数。
    不解析表格、不做 OCR、不切章、不写文件、不碰 GPU。

来源：drpwchen/textbook-to-note @ 7a06429a309faf75e49a0de72ed3bc926001754e
      upstream/converter/convert.py 的 render_page_text() 整链：
        column_sorted_text() / runin_paired_text() / clean_text() / annotate_fig_refs()
      常量取自同一文件与 upstream/shared/config.py（SEP_CLASS）。

依赖：PyMuPDF（import 名 pymupdf，旧版为 fitz）。纯 CPU、纯标准库 + 一个 PDF 库。
      不需要 pdfplumber、Pillow、numpy。

上游的可选开关在此改为显式参数（默认值 = 上游默认值，逐条对齐）：
    T2N_COLUMN_SORT=1             → column_sort=True
    T2N_COLUMN_GUTTER_CHECK=1     → gutter_check=True
    T2N_RUNIN_PAIRS=0（默认关）   → enable_runin=False
"""

from __future__ import annotations

import bisect
import re

try:                     # pymupdf >= 1.24 的新包名
    import pymupdf as fitz  # noqa: F401  (仅供 open_pdf 使用)
except ImportError:      # 旧版 PyMuPDF
    import fitz           # noqa: F401

__all__ = [
    "render_page_text",
    "render_pages",
    "open_pdf",
    "clean_text",
    "annotate_fig_refs",
    "column_sorted_text",
    "runin_paired_text",
]

# ---------------------------------------------------------------------------
# 常量：与上游逐字一致
# ---------------------------------------------------------------------------

# 出版社编号用的破折号五花八门（"Figure 33–3" 用 en dash）。只认 [-.] 会让整本书的
# 图引用识别失效。字符集与 upstream/shared/config.py 的 DASH_CHARS 一致。
DASH_CHARS = "-‐‑‒–—―−"
SEP_CLASS = "[" + DASH_CHARS + ".]"

# ---------------------------------------------------------------------------
# 1. 文本清理
# ---------------------------------------------------------------------------

# PDF 文本层会把连字压成单个码位。留着会静默破坏搜索：
# 语料里有 116 处 "speciﬁc"，搜 "specific" 命中 0。显式映射而非 NFKC，
# 以免动到科学记号（μ、−、上标）。
LIGATURES = {
    'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl',
    'ﬃ': 'ffi', 'ﬄ': 'ffl', 'ﬅ': 'st', 'ﬆ': 'st',
}
LIGATURE_RE = re.compile('[' + ''.join(LIGATURES) + ']')


def clean_text(text: str) -> str:
    """去掉控制字符、软连字符、连字，并把断行接回句子。"""
    # 控制字符（保留 \n 与 \t）
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text)
    # 连字展开，让语料可 grep
    text = LIGATURE_RE.sub(lambda m: LIGATURES[m.group()], text)
    # 软连字符
    text = text.replace('\xad', '')
    # 断词连字符接回："hyphen-\nated" → "hyphenated"
    text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)
    # 句中换行接回："end of line\nstart" → "end of line start"
    text = re.sub(r'([a-z,;])\n([a-z])', r'\1 \2', text)
    return text


# ---------------------------------------------------------------------------
# 2. 图/表引用标注
# ---------------------------------------------------------------------------

FIG_TABLE_PATTERNS = [
    # "Figure 2.3a and b" / "Figure 5.1A to C" 吃掉面板字母；
    # "Figure 1.4 and Figure 1.5" 不能吃掉后面的 F（否则标记会把词劈开）。
    rf'(?:Fig(?:ure)?\.?\s*\d+{SEP_CLASS}\d+[A-Za-z]*(?:\s*(?:and|to|,)\s*[A-Za-z](?![A-Za-z]))?)',
    rf'(?:(?:TABLE|Table)\s*\d+{SEP_CLASS}\d+[A-Za-z]*)',
    rf'(?:Box\s*\d+{SEP_CLASS}\d+)',
    rf'(?:圖\s*\d+{SEP_CLASS}\d+)',
    rf'(?:表\s*\d+{SEP_CLASS}\d+)',
]
FIG_TABLE_RE = re.compile('|'.join(FIG_TABLE_PATTERNS))


def annotate_fig_refs(text: str, page_num: int) -> tuple[str, int]:
    """在每个图/表引用后插一条 HTML 注释，指回原 PDF 页码；返回 (新文本, 去重后引用数)。"""
    refs_found = set()

    def replacer(match):
        ref = match.group(0).strip()
        refs_found.add(ref)
        return f'{ref} <!-- REF: {ref} → see PDF page {page_num} -->'

    annotated = FIG_TABLE_RE.sub(replacer, text)
    return annotated, len(refs_found)


# ---------------------------------------------------------------------------
# 3. 双栏阅读序还原
# ---------------------------------------------------------------------------

COLUMN_TOL_FRAC = 0.05
COLUMN_MIN_LINES = 2


def column_order_boxes(items: list, page_w: float, page_x0: float = 0.0,
                       min_items: int = 4, gutter_x: float | None = None) -> list | None:
    """把页内行框重排成阅读序：先左栏到底，再右栏到底；横跨两栏的行按纵向位置切段。

    items: [(x0, y0, x1, y1, payload), ...]，payload 原样随行带走。
    页面上不够 min_items 行、或左右任一侧不足 COLUMN_MIN_LINES 行、或两栏有交叠 → 返回 None
    （调用方应退回单栏处理，而不是硬排）。
    """
    if len(items) < min_items:
        return None
    center = gutter_x if gutter_x is not None else page_x0 + page_w / 2.0
    tol = page_w * COLUMN_TOL_FRAC
    full, left, right = [], [], []
    for it in items:
        x0, _, x1, _, _ = it
        if x0 < center - tol and x1 > center + tol:   # 横跨中缝：标题、通栏段落、跨栏表
            full.append(it)
        elif (x0 + x1) / 2.0 < center:
            left.append(it)
        else:
            right.append(it)
    if len(left) < COLUMN_MIN_LINES or len(right) < COLUMN_MIN_LINES:
        return None
    # 左栏越过中缝、或右栏侵入中缝 → 不是干净的两栏，拒绝排序
    if max(l[2] for l in left) > center + tol or min(r[0] for r in right) < center - tol:
        return None
    full.sort(key=lambda l: l[1])

    def band(it):
        return sum(1 for f in full if f[1] <= it[1])

    ordered = []
    for bi in range(len(full) + 1):
        ordered.extend(sorted((l for l in left if band(l) == bi), key=lambda l: l[1]))
        ordered.extend(sorted((r for r in right if band(r) == bi), key=lambda r: r[1]))
        if bi < len(full):
            ordered.append(full[bi])
    return ordered


# 中缝不一定在正中：扫描页面上真正没有字穿过的那条竖缝。
COLUMN_GUTTER_LINE_FRAC = (0.25, 0.60)      # 只拿宽度在此区间的行当"栏行"
COLUMN_GUTTER_SEARCH = (0.30, 0.75)         # 只在页面这个横向区间找缝
COLUMN_GUTTER_MAX_CROSS_FRAC = 0.10         # 穿过该缝的栏行比例上限
COLUMN_GUTTER_MIN_PT = 4.0                  # 缝宽下限（pt）
COLUMN_GUTTER_MIN_SIDE = 5                  # 缝两侧各需的栏行数下限
COLUMN_GUTTER_MISFILED_MIN = 1              # 被误排到对面的跨缝行数达到这个值 → 判定排序不可信


def _column_lines(items: list, page_w: float) -> list:
    lo, hi = COLUMN_GUTTER_LINE_FRAC
    return [it for it in items if lo * page_w <= it[2] - it[0] <= hi * page_w]


def find_text_gutter(items: list, page_w: float, page_x0: float = 0.0) -> float | None:
    """返回页面真实中缝的 x 坐标；找不到可信中缝返回 None。"""
    if page_w <= 0:
        return None
    cols = _column_lines(items, page_w)
    if not cols:
        return None
    lo, hi = (page_x0 + f * page_w for f in COLUMN_GUTTER_SEARCH)
    edges = sorted({lo, hi, *(e for c in cols for e in (c[0], c[2]) if lo < e < hi)})
    spans = []
    for a, b in zip(edges, edges[1:]):
        spans.append((a, b, sum(1 for c in cols if c[0] <= a and c[2] >= b)))
    low = min(s[2] for s in spans)
    if low > COLUMN_GUTTER_MAX_CROSS_FRAC * len(cols):
        return None
    best, run = None, None
    for a, b, n in spans:
        if n == low:
            run = (run[0], b) if run else (a, b)
            if best is None or run[1] - run[0] > best[1] - best[0]:
                best = run
        else:
            run = None
    if best[1] - best[0] < COLUMN_GUTTER_MIN_PT:
        return None
    gx = (best[0] + best[1]) / 2.0
    if (sum(1 for c in cols if c[2] <= gx) < COLUMN_GUTTER_MIN_SIDE
            or sum(1 for c in cols if c[0] >= gx) < COLUMN_GUTTER_MIN_SIDE):
        return None
    return gx


def centre_split_misfiles(items: list, page_w: float, page_x0: float = 0.0) -> bool:
    """以真实中缝复核：若有跨缝行被按页面中心误分到某一栏，说明中心排序不可信。"""
    gx = find_text_gutter(items, page_w, page_x0)
    if gx is None:
        return False
    cols = _column_lines(items, page_w)
    left = [c for c in cols if c[2] <= gx]
    right = [c for c in cols if c[0] >= gx]
    center, tol = page_x0 + page_w / 2.0, page_w * COLUMN_TOL_FRAC

    def misfiled(c, across):
        return (c[0] < center - tol and c[2] > center + tol
                and any(o[1] < c[3] and c[1] < o[3] for o in across))

    n = sum(1 for c in left if misfiled(c, right)) + sum(1 for c in right if misfiled(c, left))
    return n >= COLUMN_GUTTER_MISFILED_MIN


def column_sorted_text(page, column_sort: bool = True, gutter_check: bool = True) -> str | None:
    """按双栏阅读序返回整页文本；单栏页或判定为不可信时返回 None（调用方退回 get_text）。"""
    if not column_sort:
        return None
    d = page.get_text("dict")
    lines = []
    upright = []
    for blk in d.get("blocks", []):
        if blk.get("type") != 0:            # 0 = 文本块，1 = 图片块
            continue
        for ln in blk.get("lines", []):
            txt = "".join(s.get("text", "") for s in ln.get("spans", []))
            if not txt.strip():
                continue
            bb = ln["bbox"]
            it = (bb[0], bb[1], bb[2], bb[3], txt)
            lines.append(it)
            dx, dy = ln.get("dir", (1.0, 0.0))
            if abs(dx - 1.0) <= 1e-3 and abs(dy) <= 1e-3:   # 只拿正立的行做中缝复核
                upright.append(it)
    ordered = column_order_boxes(lines, page.rect.width, page.rect.x0)
    if ordered is None:
        return None
    if gutter_check and centre_split_misfiles(upright, page.rect.width, page.rect.x0):
        return None
    return "\n".join(l[4] for l in ordered)


# ---------------------------------------------------------------------------
# 4. run-in 术语/释义配对（词汇表页）
# ---------------------------------------------------------------------------
# 生数字体排的术语表会把词条排成 run-in：加粗术语与释义首行同基线，释义悬挂缩进续行。
# 有的排版器（OpenStax 的 "Key Terms" 页，实测）把内容流写成"先全部术语、再全部释义"，
# 于是纯 get_text() 会把术语堆在一起、释义漂到别处。此函数把释义搬回术语后面。
#
# 一对 = 全行加粗（术语）+ 不以加粗开头（释义）且同基线、起点在术语右侧不超过
# RUNIN_MAX_GAP_FRAC 页宽；被两个术语争夺的释义直接丢弃；同一行右侧还有第三个单元格
# （说明是表格）则不成对。整页有效对不足 RUNIN_MIN_PAIRS 时不动这一页。
#
# 上游默认关闭（T2N_RUNIN_PAIRS 未设 = 纯 get_text，逐字节一致）。
RUNIN_BASELINE_TOL = 1.5      # pt：术语与释义首行的基线容差
RUNIN_MAX_GAP_FRAC = 0.04     # 释义起点最多在术语右侧这么多页宽
RUNIN_MIN_PAIRS = 3           # 少于这么多有效对 → 不动这一页


def _span_bold(span) -> bool:
    """按字体 flag（bit 4）判粗体；字体没设 flag 时按字体名判。"""
    return bool(span.get("flags", 0) & 16) or bool(
        re.search(r"bold|black|heavy|semibold|demi", span.get("font", ""), re.I))


def runin_paired_text(page) -> str | None:
    """返回已把 run-in 术语/释义配好对的整页文本；不足 RUNIN_MIN_PAIRS 对时返回 None。"""
    d = page.get_text("dict")
    lines = []   # 内容流顺序：{block, bbox, base, text, upright, bold_all, bold_start}
    for bi, blk in enumerate(d.get("blocks", [])):
        if blk.get("type") != 0:
            continue
        for ln in blk.get("lines", []):
            spans = ln.get("spans", [])
            txt = "".join(s.get("text", "") for s in spans)
            if not txt.strip() or not spans:
                continue
            inked = [s for s in spans if s.get("text", "").strip()]
            lines.append({"block": bi, "bbox": ln["bbox"], "base": spans[0]["origin"][1],
                          "text": txt,
                          # 旋转文字留在输出里，但不参与配对
                          "upright": tuple(round(v, 3) for v in ln.get("dir", (1.0, 0.0)))
                          == (1.0, 0.0),
                          "bold_all": all(_span_bold(s) for s in inked),
                          "bold_start": _span_bold(inked[0])})
    if len(lines) < 2 * RUNIN_MIN_PAIRS:
        return None

    max_gap = page.rect.width * RUNIN_MAX_GAP_FRAC
    cand = {}
    by_base = sorted(range(len(lines)), key=lambda i: lines[i]["base"])
    bases = [lines[i]["base"] for i in by_base]

    def row(i):
        lo = bisect.bisect_left(bases, lines[i]["base"] - RUNIN_BASELINE_TOL)
        hi = bisect.bisect_right(bases, lines[i]["base"] + RUNIN_BASELINE_TOL)
        return by_base[lo:hi]

    def followed(i):
        """行 i 右侧同一基线上还有别的行起点（说明是表格单元格）。"""
        x1 = lines[i]["bbox"][2]
        return any(-1.0 <= lines[k]["bbox"][0] - x1 <= max_gap for k in row(i) if k != i)

    for ti, t in enumerate(lines):
        best = None
        for di in row(ti):
            dl = lines[di]
            if di == ti or not (t["upright"] and dl["upright"]):
                continue
            # run-in 的签名：加粗术语 + 不以加粗开头的释义
            # （图注面板字母与标签同粗细，所以这条能排除掉它们）
            if not t["bold_all"] or dl["bold_start"]:
                continue
            gap = dl["bbox"][0] - t["bbox"][2]
            if -1.0 <= gap <= max_gap and (best is None or gap < best[0]):
                best = (gap, di)
        if best is not None and not followed(best[1]):
            cand[ti] = best[1]
    # 被两个术语同时认领的释义有歧义：两对都不留
    def_count = {}
    for di in cand.values():
        def_count[di] = def_count.get(di, 0) + 1
    pairs = {ti: di for ti, di in cand.items() if def_count[di] == 1}
    separated = [ti for ti, di in pairs.items() if di != ti + 1]
    if len(separated) < RUNIN_MIN_PAIRS:
        return None

    # 每个被分开的释义，带走它自己的首行 + 同块后续行，直到遇到下一个释义或术语
    starts = {pairs[ti] for ti in separated}
    terms = set(separated)
    entry_of, consumed = {}, set()
    for ti in separated:
        di = pairs[ti]
        body = [di]
        k = di + 1
        while (k < len(lines) and lines[k]["block"] == lines[di]["block"]
               and k not in starts and k not in terms and k not in pairs):
            body.append(k)
            k += 1
        entry_of[ti] = body
        consumed.update(body)

    out = []
    for i, ln in enumerate(lines):
        if i in consumed:
            continue
        if i in entry_of:
            body = "\n".join(lines[k]["text"].strip() for k in entry_of[i])
            out.append(f"\n**{ln['text'].strip()}** {body}\n")
        else:
            out.append(ln["text"])
    text = "\n".join(out)
    return re.sub(r"\n{3,}", "\n\n", text)


# ---------------------------------------------------------------------------
# 5. 一页的完整文本：降级顺序与上游 render_page_text 一致
# ---------------------------------------------------------------------------

def render_page_text(page, page_num: int, *, column_sort: bool = True,
                     gutter_check: bool = True, enable_runin: bool = False) -> tuple[str, int]:
    """返回 (该页正文, 该页图/表引用数)。

    顺序：
      1) 双栏阅读序（column_sorted_text）；单栏页/不可信页返回 None
      2) 若开了 run-in 配对且上一步失败，试 runin_paired_text
      3) 都失败 → 纯 page.get_text()（与上游未开这些开关时逐字节一致）
    然后统一 clean_text() + annotate_fig_refs()。
    """
    ordered = column_sorted_text(page, column_sort=column_sort, gutter_check=gutter_check)
    if ordered is None and enable_runin:
        ordered = runin_paired_text(page)
    if ordered is None:
        page_text = clean_text(page.get_text().strip())
    else:
        page_text = clean_text(ordered.strip())
    return annotate_fig_refs(page_text, page_num)


# ---------------------------------------------------------------------------
# 6. 便捷封装
# ---------------------------------------------------------------------------

def open_pdf(pdf_path: str):
    """打开 PDF，返回 PyMuPDF 文档对象（调用方负责 close，或用 with 语法）。"""
    return fitz.open(pdf_path)


def render_pages(pdf_path: str, page_numbers=None, **kwargs):
    """逐页产出 (页码, 正文, 图引用数)。page_numbers 为 1-based 列表，None = 全书。"""
    doc = open_pdf(pdf_path)
    try:
        nums = page_numbers if page_numbers is not None else range(1, doc.page_count + 1)
        for n in nums:
            if not (1 <= n <= doc.page_count):
                continue
            text, refs = render_page_text(doc[n - 1], n, **kwargs)
            yield n, text, refs
    finally:
        doc.close()


if __name__ == "__main__":  # 极小 CLI，只为手动试跑
    import sys
    if len(sys.argv) < 2:
        sys.exit("usage: python pdf_page_reading_order.py <pdf> [page ...]")
    pages = [int(a) for a in sys.argv[2:]] or None
    for n, text, refs in render_pages(sys.argv[1], pages):
        print(f"--- page {n} | fig/table refs: {refs} | chars: {len(text)} ---")
        print(text)
