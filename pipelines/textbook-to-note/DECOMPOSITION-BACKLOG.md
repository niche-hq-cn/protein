# 未拆 / 备用清单：textbook-to-note

> 本文件只做登记，不承诺拆解。**已经被证明不是核心的部分不做组件**，理由与取用条件写在下面；
> 哪天真要用，按本表找到上游位置，再按 `CONTRIBUTING.md` 的组件纪律单独拆。
>
> 判定标准只有一条：**不做它，这个产品还是不是它？**
> 不做阅读序还原 → 语料是错序的乱码，产品不成立（已拆，见 `components/pdf-page-reading-order/`）。
> 不做伪表降级 → 语料里多几个假表格，仍可读可用（非核心，保留备用）。

## 一、已拆但降为备用（保留代码，不再扩展）

| 项 | 上游位置 | 为什么不作核心 | 真要用时的取用条件 |
|---|---|---|---|
| `fake-table-demote` | `upstream/converter/strip_fake_tables.py#classify` | 属清理环。它影响的是语料"表格数虚高"，不影响正文正确性；不做也能用，只是表格统计难看 | 语料里表格数明显虚高、或要把表格送去结构化解析前需要过滤时，直接用现成的 `components/fake-table-demote/` |

> 该组件代码与示例保留在仓库内（已推送，不删除以免破坏历史），但**不再作为本产品的核心组件继续细化**，也不再往上加规则。

## 二、未拆：边缘清理与修补类

| 项 | 上游位置 | 为什么暂不拆 |
|---|---|---|
| 页眉页脚剔除策略 | `upstream/converter/convert.py`（页眉/页码识别相关分支） | 属"读起来干净"而非"读得对"；不同出版社页眉形态差异大，拆出来也是半成品 |
| 表格带外复核队列的模型侧判定 | `upstream/converter/` review queue 相关 | 需 BYO 模型，无确定性代码可作契约 |
| 插图 QC 几何匹配 | `upstream/figures/CALIBRATION.md` + 相关脚本 | 依赖标定参数与具体书版式，通用性差 |
| EPUB 分支 | `upstream/converter/` EPUB 路径 | 本页路线以 PDF 为主，EPUB 支线未验证 |

## 三、未拆：重环境依赖类

| 项 | 上游位置 | 为什么暂不拆 |
|---|---|---|
| OCR 阶梯（Surya → PaddleOCR-VL → 本地视觉 → 前沿视觉） | `upstream/converter/surya_adapter.py`、`upstream/docs/ocr-ladder.md` | 每一级都要独立 venv、GPU 显存分级或外部权重；拆出来也无法在裸环境实跑，违背后续的"示例实跑"门槛 |
| 表格结构抽取（pdfplumber / 线框检测） | `upstream/converter/` 表格环节 | 依赖 pdfplumber + numpy，且表格通用性极差，属典型"按书调参" |

## 四、未拆：不是代码的流程资产

| 项 | 上游位置 | 为什么暂不拆 |
|---|---|---|
| 交互式笔记写作工作流 | `upstream/workflows/note-writing.md`、`upstream/skills/` | 靠提示词与 agent 行为约束，不是可执行代码，应按 `prompts/` 形态另立零件 |
| 章节切分规则与 split config | `upstream/converter/`、`upstream/examples/sample/_split_config.json` | 与具体书的目录结构强绑定，属"每家一本配置"的编排层，不是通用组件 |
| `openspec/` 变更档案、`docs/` 配图 | `upstream/openspec/`、`upstream/docs/` | 提案与文档资产，无运行行为 |

## 五、明确不做

| 项 | 原因 |
|---|---|
| 语义检索 / 索引器 | 上游明确"不带索引器也不调用索引器"，实现位于姊妹仓 `ask-your-library`，不在本仓范围 |
| 在线托管服务 | 本产品定位是本地优先、转换阶段零 token |

## 取用规则

1. 本表任何一项要动手拆，先在此处标注 `拆解中 → 已拆`，并写明日期
2. 只有当它满足"不做就不成立"时，才升级为核心组件、写进 `components/README.md` 主表
3. 边缘项即使拆了，也留在本表，不进主表
