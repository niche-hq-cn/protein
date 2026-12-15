# 组件：`pdf-page-reading-order`

> 把一个 PDF **页对象**还原成"人能读的顺序"的纯文本：双栏按左栏到底再右栏、连字与断词接回、图/表引用就地打上页码锚点。
> **本文件是给 agent 读的调用契约**：读完这一页，不读源码也能正确调用它。

## 元信息

| 项 | 值 |
|---|---|
| 来自 | `textbook-to-note`（`pipelines/` 形态，上游见 `../../SOURCE.md`） |
| 职责边界 | 只做"单页文本抽取 + 阅读序还原 + 引用标注"，不解析表格、不 OCR、不切章、不写盘 |
| 语言 / 运行时 | Python 3.10+，依赖 PyMuPDF（纯 CPU） |
| 形态 | 函数库（4 个纯函数 + 2 个便捷封装） |
| 状态 | `draft` |
| 实跑验证 | 2026-12-15 跑通 `example.md`（合成双栏样例 + 上游 33 页真实教材） |

## 为什么它是这个产品的核心

这个产品的全部价值是"把教材变成可 grep、可引用的语料"，而这一步是唯一决定**语料对不对**的环节：
文本顺序错了，后面所有笔记、引用、检索都建立在错序文本上，且**不会报错**——只是错了。
其余环节（伪表清理、插图 QC、笔记写作）都是在这一步的产物上做加工或修补。

## 什么时候用

- 要把 PDF 转成可检索语料，且不能接受"右栏内容跑到左栏前面"
- 教材/论文里有双栏排版，或中缝不居中（偏心栏、装订边留白不对称）
- 语料要可 grep：PDF 的 `ﬁ`/`ﬂ` 连字、行尾断词会让搜索静默失配
- 每条引用都要能回到原书页码

## 什么时候别用

- 需要**结构化表格**（行列语义）→ 本组件只给带竖线的原始文本块，不抽表
- 扫描件/图片版 PDF（没有文本层）→ 输出为空，需先跑 OCR
- 需要切章、写文件、生成 markdown 文件树 → 那属转换主链编排，本组件只处理"一页"
- 只想判断"这一页有没有抽取失败" → 那是另一类检测器，不在这里

## 输入

| 字段 | 类型 | 必填 | 约束 | 示例 |
|---|---|---|---|---|
| `page` | PyMuPDF `Page` | 是 | 已打开文档的页对象（0-based 取页由调用方负责） | `doc[30]` |
| `page_num` | `int` | 是 | **1-based**，用于写进引用锚点 | `31` |

**可选参数**（默认值 = 上游默认值，逐条对齐）：

| 参数 | 默认 | 对应上游开关 | 说明 |
|---|---|---|---|
| `column_sort` | `True` | `T2N_COLUMN_SORT=1` | 关掉则完全不重排，等于 `page.get_text()` |
| `gutter_check` | `True` | `T2N_COLUMN_GUTTER_CHECK=1` | 用真实中缝复核，防偏心栏被按页面中心劈错 |
| `enable_runin` | `False` | `T2N_RUNIN_PAIRS`（默认未设=关） | 开则额外尝试术语表 run-in 配对 |

## 输出

| 字段 | 类型 | 说明 |
|---|---|---|
| `(text, refs)` | `tuple[str, int]` | `text` = 该页正文；`refs` = 该页**去重后**的图/表引用个数 |

正文里的引用形如：`Figure 33–3 <!-- REF: Figure 33–3 → see PDF page 42 -->`

**成功判据**：双栏页输出中"纵向回落"（y 变小）恰好发生 1 次（左栏→右栏交界）；单栏页输出与 `page.get_text()` 仅差清理与标注，不差顺序。
**不做的事**：不写盘、不改文档、不发网络请求、不加载模型。

## 调用方式

最小可复制写法（**与 `example.md` 完全一致**）：

```python
import sys; sys.path.insert(0, "src")
import pdf_page_reading_order as R

for n, text, refs in R.render_pages("book.pdf", [31]):
    print(n, refs, len(text))       # 31 3 3900
    print(text[:200])
```

- 入口文件：`src/pdf_page_reading_order.py`
- 主入口：`render_page_text(page, page_num, *, column_sort=True, gutter_check=True, enable_runin=False) -> (str, int)`
- 批量：`render_pages(pdf_path, page_numbers=None, **kwargs)` —— 生成器，逐页 yield `(页码, 正文, 引用数)`
- 单点函数：`clean_text` / `annotate_fig_refs` / `column_sorted_text` / `runin_paired_text`
- 依赖安装：`pip install pymupdf`

## 失败模式

降级链是**显式**的，每一层失败都有确定出口，不会静默给错序文本：

| 情况 | 表现 | 调用方该做什么 |
|---|---|---|
| 单栏页 | `column_sorted_text` 返回 `None` → 退回 `page.get_text()` | 无需处理；顺序本就正确 |
| 两侧行数不足 / 左右栏交叠 | 同上，判定"不是干净双栏"，不硬排 | 无需处理；宁可原序也不错排 |
| 偏心栏（中缝不在正中） | `find_text_gutter` 找到真实缝；若按中心分会把跨缝行排错 → `centre_split_misfiles` 否决排序 | 无需处理；这是有意保守 |
| 没有文本层（扫描件） | 返回空串、`refs=0` | 先跑 OCR，本组件不负责 |
| 旋转文字 | 留在输出里但不参与 run-in 配对、不参与中缝复核 | 无需处理 |
| 图/表编号用了异常破折号 | `SEP_CLASS` 已含 `-‐‑‒–—―−.` 八种 | 仍漏则改 `FIG_TABLE_PATTERNS` |

> 失败**必须显式**：拿不准是否双栏时一律返回原序，绝不猜测重排。

## 依赖

| 依赖 | 版本 | 是否必需 | 用途 |
|---|---|---|---|
| PyMuPDF（`pymupdf` / 旧名 `fitz`） | ≥1.24 或 2.x | 是 | 读页对象、`get_text("dict")` 几何信息、`open_pdf` |
| 标准库 `re` / `bisect` | — | 是 | 正则、基线二分 |

上游在此链路上依赖的 `pdfplumber` / `Pillow` / `numpy` 本组件**一个都不需要**——那些是表格与插图环节的依赖。

## 可移植性：搬到别的项目要改什么

无。上游 `convert.py` 里与本功能相关的环境变量开关（`T2N_COLUMN_SORT` / `T2N_COLUMN_GUTTER_CHECK` / `T2N_RUNIN_PAIRS`）已改为显式参数，
对 `shared.config`、`review_queue`、语料目录、批量编排的耦合全部剥离；阈值与正则**逐字保留**：
`COLUMN_TOL_FRAC=0.05`、`COLUMN_MIN_LINES=2`、`COLUMN_GUTTER_*`、`RUNIN_BASELINE_TOL=1.5`、`RUNIN_MAX_GAP_FRAC=0.04`、`RUNIN_MIN_PAIRS=3`、`LIGATURES`、`FIG_TABLE_PATTERNS`。

## 与上游的差异

| 与 `upstream/` 里的原实现相比 | 说明 |
|---|---|
| 去掉的耦合 | 不再读 `T2N_*` 环境变量（改参数）、不再 import `shared.config`（`SEP_CLASS` 内联，字符集一致）、不涉 `review_queue` 与批量编排 |
| 换掉的依赖 | 无。PyMuPDF 是上游本环节的原依赖 |
| 未实现的行为 | 上游 `render_page_text` 之外的整页入库、章节切分、页眉页脚剔除策略、失败检测（这些属转换主链，登记在 `../../DECOMPOSITION-BACKLOG.md`） |
| 行为一致性 | 降级顺序、band 交错算法、中缝检测、run-in 配对条件、清理正则与上游同名函数逐条对齐；默认参数组合下等价于上游默认配置 |

## 最小示例

见 [`example.md`](example.md)：`python examples/two_column_demo.py` —— 合成两栏页故意"先写右栏后写左栏"，组件输出断言为 `L1..L6 → R1..R6`，退出码 0 即通过。
