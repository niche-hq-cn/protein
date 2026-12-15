"""
最小示例：验证 pdf-page-reading-order 能把"内容流顺序 ≠ 视觉阅读序"的两栏页排回正序。

做法：用 PyMuPDF 造一页 6+6 行的两栏 PDF，**故意先写右栏、后写左栏**
（真实 PDF 里常见：排版器把整栏内容流一次性写出，与读者左→右的阅读序不一致）。
于是：
    page.get_text()  → 右栏 6 行在前，左栏 6 行在后   （错的序）
    本组件           → 左栏 6 行在前，右栏 6 行在后   （对的序）

运行：
    python examples/two_column_demo.py
退出码 0 = 断言全部通过；非 0 = 失败并打印原因。
"""

import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import pymupdf as fitz                      # noqa: E402
import pdf_page_reading_order as R          # noqa: E402

PAGE_W, PAGE_H = 595, 842                   # A4，pt
FONT = 11
LEFT_TOP = 100                              # 首行基线 y
STEP = 24                                   # 行距（> 行高，保证每行独立成行）
LEFT_X, RIGHT_X = 60, 320


def build_pdf(path: pathlib.Path) -> None:
    """右栏先写、左栏后写，制造被打乱的阅读序。"""
    left = [f"L{i} left column body line number {i} of six" for i in range(1, 7)]
    right = [f"R{i} right column body line number {i} of six" for i in range(1, 7)]
    doc = fitz.open()
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    for i, txt in enumerate(right):                       # 先写右栏
        page.insert_text((RIGHT_X, LEFT_TOP + i * STEP), txt, fontsize=FONT)
    for i, txt in enumerate(left):                        # 后写左栏
        page.insert_text((LEFT_X, LEFT_TOP + i * STEP), txt, fontsize=FONT)
    doc.save(str(path))
    doc.close()


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        pdf = pathlib.Path(td) / "two_column_sample.pdf"
        build_pdf(pdf)

        doc = R.open_pdf(str(pdf))
        page = doc[0]

        plain = [ln.strip() for ln in page.get_text().split("\n") if ln.strip()]
        text, refs = R.render_page_text(page, 1)
        ordered = [ln.strip() for ln in text.split("\n") if ln.strip()]
        doc.close()

        print("--- 1) 纯 page.get_text()（内容流顺序）---")
        for ln in plain:
            print("   ", ln)
        print()
        print("--- 2) render_page_text()（本组件）---")
        for ln in ordered:
            print("   ", ln)
        print()

        failures = []
        if len(plain) != 12 or len(ordered) != 12:
            failures.append(f"行数不对：plain={len(plain)} ordered={len(ordered)}（应各 12）")
        else:
            # 内容流里右栏在前
            if not plain[0].startswith("R1"):
                failures.append(f"样例构造失败：plain 首行应为 R1，实为 {plain[0]!r}")
            # 组件输出应左栏在前
            if not ordered[0].startswith("L1"):
                failures.append(f"阅读序未生效：ordered 首行应为 L1，实为 {ordered[0]!r}")
            if not ordered[-1].startswith("R6"):
                failures.append(f"阅读序未生效：ordered 末行应为 R6，实为 {ordered[-1]!r}")
            # 左栏必须连续：L1..L6 相邻
            seq = [ln.split()[0] for ln in ordered]
            if seq != [f"L{i}" for i in range(1, 7)] + [f"R{i}" for i in range(1, 7)]:
                failures.append(f"顺序不对：{seq}")

        if failures:
            print("FAIL")
            for f in failures:
                print("  -", f)
            return 1
        print("PASS  阅读序已还原：L1..L6 → R1..R6（输入流为 R1..R6 → L1..L6）")
        return 0


if __name__ == "__main__":
    sys.exit(main())
