# 组件清单：textbook-to-note

> 这里放的是**拆解产物**：原产品里负责某一专门功能的模块，被还原成任何项目都能直接调用的单个组件。
> 每个子目录 = 一个组件，自带实现、契约、最小示例，**不依赖同目录其他组件的代码**（可以依赖它们产出的数据）。

> 注意区分同名的两级目录：
> - 顶层 `components/` 是**形态目录**，收的是"可直接嵌进项目的库/引擎"这类独立零件
> - 本目录是**某个产品的拆解产物**，路径形如 `<category>/<tool-id>/components/<component-id>/`
> 二者靠层级区分；拆解产物默认只在本产品页内使用。

## 组件表

> 当前 `decomposition.status = draft`，已拆出 1 个组件。按 `CONTRIBUTING.md` 纪律，一次只拆一个能跑通的组件，拆完一个补一行。

| 组件 | 职责（一句话） | 输入 → 输出 | 上游对应 | 依赖其他组件 | 状态 |
|---|---|---|---|---|---|
| [fake-table-demote](fake-table-demote/component.md) | 判定竖线表格块是不是真表格，把单列 / 空单元格为主 / 断词碎片三类伪表降级成纯文本行 | `markdown string` → `(new_text, counts)` | `upstream/converter/strip_fake_tables.py#classify` | 无 | 已实跑 2026-12-15 |

## 装配顺序

```
PDF/EPUB ──[阶段组件，未拆]──> 原样 markdown ──[fake-table-demote]──> 干净语料
                                                      │
                                                      └─> 传给笔记写作工作流（未拆，属 prompts 形态）
```

必须先跑：转换阶段（未拆）。可选：`fake-table-demote` 是纯清理环，可跳过，跳过则伪表留在语料里。

## 未拆出

| 部分 | 为什么没拆 | 现状 |
|---|---|---|
| 交互式笔记写作工作流 | `workflows/note-writing.md` 与 `skills/` 是靠提示词与 agent 行为约束的流程，不是可执行代码，应按 `prompts/` 形态另立零件 | 上游存在，本页只在 `PRODUCT-IDEA.md` 里引用其拓扑 |
| OCR 阶梯（Surya → PaddleOCR-VL → 本地视觉 → 前沿视觉） | 每一级都要独立 venv、GPU 显存分级或外部模型权重，属环境依赖；上游以 `converter/surya_adapter.py` 适配器接口提供，换引擎不改转换器 | 上游存在，本页登记为未拆 |
| 语义检索 / 索引（stage 3） | 上游明确"不带索引器也不调用索引器"，实现位于姊妹仓 ask-your-library（`server/corpus.py add`） | 不在本仓范围，`--resplit` 产出的 `t2n-corpus/1` 格式已登记 |
| 表格带外复核的模型侧二次判定 | 属于"带上你自己的模型"的判断环节，无确定性实现，给不了可跑通的契约 | 上游以 review queue + 标记的形式提供钩子，本页登记为未拆 |
| `openspec/` 变更档案与 `docs/` 配图 | 属文档与提案资产，无运行行为 | 随 `upstream/` 原样保存供溯源 |

## 怎么读

1. 先看某个组件的 `component.md` —— 输入、输出、调用方式、失败模式都在里面
2. 跑它的 `example.md`，确认本地能出结果
3. 要串起来，回到上级的 `PRODUCT-IDEA.md` 看组合拓扑
