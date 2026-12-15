# 组件清单：textbook-to-note

> 这里放的是**拆解产物**：原产品里负责某一专门功能的模块，被还原成任何项目都能直接调用的单个组件。
> 每个子目录 = 一个组件，自带实现、契约、最小示例，**不依赖同目录其他组件的代码**（可以依赖它们产出的数据）。

> 注意区分同名的两级目录：
> - 顶层 `components/` 是**形态目录**，收的是"可直接嵌进项目的库/引擎"这类独立零件
> - 本目录是**某个产品的拆解产物**，路径形如 `<category>/<tool-id>/components/<component-id>/`
> 二者靠层级区分；拆解产物默认只在本产品页内使用。

## 只拆核心

判定标准一条：**不做它，这个产品还是不是它？** 是 → 核心组件，进主表；不是 → 只登记在
[`../DECOMPOSITION-BACKLOG.md`](../DECOMPOSITION-BACKLOG.md)，等真要用了再拆。

本产品的价值是"把教材变成顺序正确、可 grep、可引用的语料"，唯一不可省的一环是阅读序还原：
顺序错了，后面所有笔记与引用都建立在错序文本上，而且**不会报错**。

## 核心组件表

> 当前 `decomposition.status = draft`：核心环已拆出，转换主链的其余部分见 backlog。

| 组件 | 职责（一句话） | 输入 → 输出 | 上游对应 | 依赖其他组件 | 状态 |
|---|---|---|---|---|---|
| [pdf-page-reading-order](pdf-page-reading-order/component.md) | 把 PDF 一页还原成人能读的顺序：双栏左栏到底再右栏、偏心栏用真实中缝复核、连字与断词接回、图/表引用打页码锚点 | `pymupdf.Page` → `(text, refs)` | `upstream/converter/convert.py#render_page_text` | 无 | 已实跑 2026-12-15 |

## 备用组件（非核心，不再扩展）

| 组件 | 职责 | 为什么不算核心 | 状态 |
|---|---|---|---|
| [fake-table-demote](fake-table-demote/component.md) | 判定竖线表格块是不是真表格，把伪表降级成纯文本行 | 属清理环：不做也能用，只是表格统计虚高，不影响正文正确性 | 已实跑，保留代码，停放 |

## 装配顺序

```
PDF ──[pdf-page-reading-order]──> 顺序正确的正文 + 引用锚点
                                        │
                                        ├─> [转换主链其余环节，未拆，见 backlog]
                                        │        └─ 切章、写文件、页眉页脚处理
                                        │
                                        └─> [fake-table-demote]（可选清理环，可跳过）
                                                 └─> 笔记写作工作流（未拆，属 prompts 形态）
```

必须先跑核心组件；`fake-table-demote` 是可选清理，跳过则伪表留在语料里。

## 未拆

完整清单、理由与取用条件见 [`../DECOMPOSITION-BACKLOG.md`](../DECOMPOSITION-BACKLOG.md)。要点：

| 类别 | 代表项 |
|---|---|
| 边缘清理与修补 | 页眉页脚剔除、表格复核模型判定、插图 QC 几何匹配、EPUB 分支 |
| 重环境依赖 | OCR 阶梯（Surya / PaddleOCR-VL / 视觉模型）、表格结构抽取（pdfplumber） |
| 非代码流程资产 | 笔记写作工作流（prompts 形态）、章节切分配置、`openspec/` 与 `docs/` |
| 明确不做 | 语义检索/索引器（在姊妹仓）、在线托管服务 |

## 怎么读

1. 先看某个组件的 `component.md` —— 输入、输出、调用方式、失败模式都在里面
2. 跑它的 `example.md`，确认本地能出结果
3. 要串起来，回到上级的 `PRODUCT-IDEA.md` 看组合拓扑
