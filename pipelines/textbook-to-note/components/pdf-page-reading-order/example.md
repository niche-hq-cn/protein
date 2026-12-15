# 最小示例：`pdf-page-reading-order`

三个示例都实跑过，输出照抄下文。环境：Windows 11 / Python 3.11.8 / pymupdf 2.2。

```bash
pip install pymupdf
```

## 示例 A：合成两栏页（判别力最强，不需要外部文件）

```bash
python examples/two_column_demo.py      # 在本组件目录下执行
```

脚本用 PyMuPDF 造一页 6+6 行的两栏 PDF，**故意先写右栏、后写左栏**，模拟真实 PDF 里"内容流顺序 ≠ 视觉阅读序"。

实际输出：

```
--- 1) 纯 page.get_text()（内容流顺序）---
    R1 right column body line number 1 of six
    R2 right column body line number 2 of six
    R3 right column body line number 3 of six
    R4 right column body line number 4 of six
    R5 right column body line number 5 of six
    R6 right column body line number 6 of six
    L1 left column body line number 1 of six
    L2 left column body line number 2 of six
    L3 left column body line number 3 of six
    L4 left column body line number 4 of six
    L5 left column body line number 5 of six
    L6 left column body line number 6 of six

--- 2) render_page_text()（本组件）---
    L1 left column body line number 1 of six
    L2 left column body line number 2 of six
    L3 left column body line number 3 of six
    L4 left column body line number 4 of six
    L5 left column body line number 5 of six
    L6 left column body line number 6 of six
    R1 right column body line number 1 of six
    R2 right column body line number 2 of six
    R3 right column body line number 3 of six
    R4 right column body line number 4 of six
    R5 right column body line number 5 of six
    R6 right column body line number 6 of six

PASS  阅读序已还原：L1..L6 → R1..R6（输入流为 R1..R6 → L1..L6）
```

退出码 `0` = 断言全过。断言内容：行数 12、输入首行为 `R1`、输出首行为 `L1`、输出末行为 `R6`、输出序列严格等于 `L1..L6, R1..R6`。

## 示例 B：真实教材 33 页

输入：`upstream/examples/sample/OpenStax_Anatomy-and-Physiology-Ch1_1e_2013.pdf`（上游自带样例，MIT 仓内原样保留）。

```python
import sys; sys.path.insert(0, "src")
import pdf_page_reading_order as R
rows = list(R.render_pages("upstream/examples/sample/OpenStax_Anatomy-and-Physiology-Ch1_1e_2013.pdf"))
print(len(rows), sum(len(t) for _, t, _ in rows), sum(r for _, _, r in rows))
```

实际输出：

```
pages: 33
total chars: 86976
total refs: 40
p01 chars= 1278 refs=1
p02 chars= 4154 refs=3
p03 chars= 3954 refs=1
...
p32 chars= 3701 refs=0
p33 chars= 3033 refs=0
```

双栏判定结果：33 页中 4 页（p27 / p31 / p32 / p33）判定为可重排，其余 29 页自动退回 `page.get_text()`
（该教材正文多为单栏，p32 为真实多栏试题页，191 行、纵向回落 1 次 = 正常左栏→右栏交界）。

单页输出节选（p02，`refs=3`）：

```
physiology is not only fundamental to any career in the health professions, bu
Familiarity with the human body can help you make healthful choices and prompt
This chapter begins with an overview of anatomy and physiology and a preview o
1.1 | Overview of Anatomy and Physiology
By the end of this section, you will be able to:
•
```

## 示例 C：两个单点函数

```python
import sys; sys.path.insert(0, "src")
import pdf_page_reading_order as R

print(repr(R.clean_text("speciﬁc")))                  # 连字展开
print(repr(R.clean_text("hyphen-\nated")))            # 断词接回
print(repr(R.clean_text("end of line\nstart")))       # 句中换行接回
print(R.annotate_fig_refs("See Figure 33–3 and Table 1-2 and 圖 5-1.", 42))
```

实际输出：

```
'specific'
'hyphenated'
'end of line start'
(3, 'See Figure 33–3 <!-- REF: Figure 33–3 → see PDF page 42 --> and Table 1-2 <!-- REF: Table 1-2 → see PDF page 42 --> and 圖 5-1 <!-- REF: 圖 5-1 → see PDF page 42 -->.')
```

注意 `Figure 33–3` 用的是 en dash（`–`），只认 `[-.]` 的实现会在这种书上整体失效——`SEP_CLASS` 收了八种破折号。

## 自己拿一本书试

```bash
python src/pdf_page_reading_order.py 你的书.pdf 1 2 3
```

输出形如 `--- page 31 | fig/table refs: 3 | chars: 3900 ---` 后接正文。单页异常（空、乱序）时优先怀疑：扫描件无文本层、或该页是图多字少的整页插图。
