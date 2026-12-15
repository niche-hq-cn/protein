# 组件：`fake-table-demote`

> 判定一段 markdown 竖线表格块是不是"假表格"，是就把它降级成不带竖线的纯文本行。
> **本文件是给 agent 读的调用契约**：读完这一页，不读源码也能正确调用它。

> **定位：备用组件（非核心）**。属清理环 —— 不做它，语料只是"表格数虚高"，正文仍正确可读，
> 因此不进核心表、不再往上加规则。真正的核心是
> [`pdf-page-reading-order`](../pdf-page-reading-order/component.md)。
> 降级理由与重新取用条件见 [`../../DECOMPOSITION-BACKLOG.md`](../../DECOMPOSITION-BACKLOG.md)。

## 元信息

| 项 | 值 |
|---|---|
| 来自 | `textbook-to-note`（`pipelines/` 形态，上游见 `../../SOURCE.md`） |
| 职责边界 | 只做"表格块判定 + 结构降级"，不抽表格、不改文字、不读写文件 |
| 语言 / 运行时 | Python 3.10+，纯标准库 |
| 形态 | 纯函数（另有 12 行 stdin/stdout 包装层） |
| 状态 | `standby`（备用：代码保留、示例可跑，不再扩展） |
| 实跑验证 | 2026-12-15 跑通 `example.md` |

## 什么时候用

- markdown 语料里的表格明显偏多，怀疑历史转换把页眉、目录行、图表坐标轴标签误判成了表格
- 要把表格送去解析前先做一次"这真是表格吗"的过滤，避免把散文当结构化数据喂下去
- 需要保留内容、只消除结构：降级后每个词仍能被 grep 到

## 什么时候别用

- 需要**抽取**表格结构（行列语义、跨行跨列）→ 本组件只做否决，不做抽取
- 输入是 PDF 原始页对象 → 这里只吃 markdown 字符串，PDF 侧线框检测在上游 `convert.py`，不在本组件
- 需要改写单元格文字、修错行、补表头 → 不做，会破坏"内容按构造不变"的保证

## 输入

| 字段 | 类型 | 必填 | 约束 | 示例 |
|---|---|---|---|---|
| `text` | `string` | 是 | UTF-8 的 markdown 片段或整篇；单元格内的 `\|` 未做转义处理 | `"\| THE DRUGS vviiii \|"` |
| `text` 中的块 | — | — | 仅识别 `\|...\|` 竖线块；可带 `**[Table on page N]**` 与 `<!-- ... -->` 前缀装饰 | |

**输入校验规则**（写死，不做隐式猜测）：

- 空字符串 → 原样返回空字符串，计数全 0，不抛错
- 非竖线格式（grid / HTML table）→ 不识别，原样返回
- 不合法编码在文件读入阶段就已失败（那是调用方的责任），本组件不做转码猜测

## 输出

| 字段 | 类型 | 说明 |
|---|---|---|
| `new_text` | `string` | 降级后的文本；未命中的块逐字节原样保留 |
| `counts` | `dict` | `{"single-column": n, "mostly-empty": n, "word-split": n, "kept": n}` |

**成功判据**：`counts` 四项之和等于输入中竖线块总数；`new_text` 里的每个词在 `text` 里都能找到（含降级块内的词）。
**不做的事**：不写盘、不改全局、不发起外部请求。

## 调用方式

最小可复制写法（**与 `example.md` 完全一致**）：

```python
import sys; sys.path.insert(0, "src")
from fake_table_demote import process_text

new_text, counts = process_text(open("doc.md", encoding="utf-8").read())
print(counts)          # {'single-column': 1, 'mostly-empty': 1, 'word-split': 1, 'kept': 2}
```

- 入口文件：`src/fake_table_demote.py`
- 入口符号：`process_text(text) -> (str, dict)`；单块判定用 `classify(block_text) -> str | None`；单块降级用 `demote(block_text) -> str`
- 依赖安装：无

## 失败模式

| 情况 | 表现 | 调用方该做什么 |
|---|---|---|
| 输入为空 | 返回 `("", {...全 0...})` | 无需处理 |
| 块以 `|` 开头但行内没有闭合 `|` | 不被识别为块，原样保留 | 若来源是上游转换器，正常产物不会出现这种形状 |
| 真表格被误降级 | 计数里 `single-column` / `mostly-empty` 增长 | 先看是否书自己编号（`Table 15.4` 会否决），再调 `EMPTY_CELL_RATIO` |
| 伪表漏过 | `kept` 增长 | 单行、空占比 60% 左右的块按规则确实保留；这是实测取舍，不是 bug |

> 失败**必须显式**：本组件对不认识的输入一律原样返回，绝不"猜一下"改写内容。

## 依赖

| 依赖 | 版本 | 是否必需 | 用途 |
|---|---|---|---|
| 无 | — | — | 纯标准库 `re` / `sys` / `argparse` |

## 可移植性：搬到别的项目要改什么

无。上游版本里对 `shared.config.OUTPUT_DIR`（语料根目录）、`pymupdf` / `pdfplumber` / `PIL` / `numpy` 导入检查、以及 `rglob("*.md")` 遍历语料的耦合已全部剥离；判定阈值与正则**逐字保留**。

## 与上游的差异

| 与 `upstream/` 里的原实现相比 | 说明 |
|---|---|
| 去掉的耦合 | 不再 import `shared.config`（原本只为拿语料根目录 `OUTPUT_DIR`）；不再做 PDF 依赖的包检查 |
| 换掉的依赖 | CLI 从"扫语料目录 + `--dry-run/--apply`"改为 stdin → stdout；批量遍历交给调用方 |
| 未实现的行为 | 上游的 `--book` / `--only-completed` / `--exclude-pending`（与本组件无关的批量编排，属整品页流水线职责）；写盘由调用方负责 |
| 行为一致性 | `classify` / `demote` / `process_text` 三个纯函数与上游同名函数逻辑一致，阈值 `EMPTY_CELL_RATIO=0.70`、`FRAGMENT_MIN_SPLITS=2`、`FRAGMENT_MAX_ROWS=4`、`FRAGMENT_EMPTY_RATIO=0.40` 与四条正则原样照搬 |

## 最小示例

见 [`example.md`](example.md)：`python src/fake_table_demote.py --stats < example_input.md`，预期输出 `single-column=1 mostly-empty=1 word-split=1 kept=2`。
