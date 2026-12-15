# 最小示例：`fake-table-demote`

> 目标：**不改一行代码**，一条命令跑出结果。
> 如果这条命令在你的机器上跑不通，这个组件就还是 `draft`。

## 环境

| 项 | 值 |
|---|---|
| 运行时 | Python 3.11（3.10+ 即可） |
| 安装 | 无需安装，纯标准库（只用 `re` / `sys` / `argparse`） |
| 外部依赖 | 无 |

## 跑

在组件目录下：

```bash
python src/fake_table_demote.py --stats < example_input.md
```

## 预期输出

`example_input.md` 里放了三类伪表 + 两个必须保留的真表。三种伪表被降级、真表原样留下，计数打到 stderr：

```
single-column=1 mostly-empty=1 word-split=1 kept=2
```

stdout（降级后的正文，与上面计数对应）：

```
# 示例输入：四种形态各一个，其中三个应被降级、两个必须保留

## 1. 单列伪表（页眉被线框检测成表）—— 应降级

THE DRUGS vviiii

## 2. 空单元格为主（图表坐标轴标签）—— 应降级

Toe region
Damage region

## 3. 断词碎片（标签被切成几段）—— 应降级

Hyster esis area
Unloa ding pat h

## 4. 真实表格 —— 必须保留

| Fiber type | Conduction velocity (m/s) | Diameter (um) |
|---|---|---|
| Aalpha | 80-120 | 12-20 |
| Adelta | 12-30 | 2-5 |
| C | 0.5-2 | 0.4-1.2 |

## 5. 被编号过的单列清单表 —— 必须保留（编号否决）

| Table 52.1 Essential amino acids |
|---|
| Histidine |
| Isoleucine |
```

## 验证记录

| 日期 | 环境 | 命令 | 结果 |
|---|---|---|---|
| 2026-12-15 | Windows 11 + Python 3.11 | `python src/fake_table_demote.py --stats < example_input.md` | 通过，计数 `single-column=1 mostly-empty=1 word-split=1 kept=2`，两个真表原样保留 |

## 已知限制

- 只处理**已经是 markdown 竖线表格**的块；从 PDF 抽出表格不在本组件范围（那是上游 `pdfplumber` / `docling` 侧的活）
- 单列块一律判为伪表（除被 `Table N` 编号否决的情况）：上游同理，单列"表格"在教材里几乎总是页眉或目录行
- `mostly-empty` 看的是**块内**空单元格比例：一整块只有一行、且非空单元格过半时不会触发（实测过 `|  |  | Toe region |  | Damage region |` 单行 60% 空，按规则保留）
- 空白行 `|  |  |  |  |` 计入块内单元格，会拉高空占比 —— 这是上游行为，未改
- 不处理嵌套表格、不支持非竖线格式（grid / HTML table）
