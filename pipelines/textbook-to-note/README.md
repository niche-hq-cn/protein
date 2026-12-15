# textbook-to-note（textbook-to-note）

把自己手里的教材 PDF 变成可 grep、带引用、插图在原位的本地 Markdown 语料，转换阶段不烧 token。

| 项 | 值 |
|---|---|
| id | `textbook-to-note` |
| 类型 / 形态 | 整品页 / `pipelines` |
| 能力域 | `docs` |
| 状态 | `draft`（已拆出 1 个组件，主链路未拆） |
| 上游 | [drpwchen/textbook-to-note](https://github.com/drpwchen/textbook-to-note) · MIT · v1.0.1 |

## 这是什么

教材类 PDF 的转换做得"看起来成功"很容易：出一份 Markdown，读得懂，交付。难的是它可能已经悄悄错了 —— 页眉被当成表格、双栏书的阅读序反了、图位和真图对不上、某几页因为字体子集化变成空白。这类错误在读 20 页时发现不了，在复习第 300 页时才发现。

这个产品把重心放在"当场发现错误"上：确定性转换 + 同级校验 + 引用必须落地。它的取舍是宁可中断，也不产出看不出问题的残稿。

完整工具原样保存在 [`upstream/`](upstream/)，一行未改；本页下面只登记拆出来的组件。

## 目录

```
textbook-to-note/
├── README.md                 # 本页
├── meta.yaml                 # 机器可读元信息
├── SOURCE.md                 # 上游来源、许可证、改动与差异声明
├── PRODUCT-IDEA.md           # 产品构想拆解（为什么这样切组件）
├── upstream/                 # 完整上游工具，原样不改（185 文件 / 4.71 MB）
└── components/               # 拆解产物
    ├── README.md             # 组件表、装配顺序、未拆出清单
    └── fake-table-demote/    # 已拆：伪表判定与降级
        ├── component.md      # 调用契约
        ├── example.md        # 一条命令跑通
        ├── meta.yaml
        ├── example_input.md
        └── src/fake_table_demote.py
```

## 完整工具（upstream/）

| 项 | 值 |
|---|---|
| 上游 | `drpwchen/textbook-to-note` v1.0.1 @ `7a06429a309faf75e49a0de72ed3bc926001754e` |
| 许可证 | MIT © 2026 Po-Wei Chen（可再分发；PyMuPDF 为 AGPL-3.0，闭源或托管场景需自行评估） |
| 完整性 | 185 个文件 / 4.71 MB，未修改、未删除 |
| 怎么跑 | 见 [`upstream/README.md`](upstream/README.md)：Python 3.10+，`pip install -e .`，入口 `t2n-convert` / `t2n-post-convert` / `t2n-split-validate` |

来源与差异声明见 [`SOURCE.md`](SOURCE.md)。

## 组件索引

| 组件 | 职责 | 输入 → 输出 | 上游对应 | 依赖 | 状态 |
|---|---|---|---|---|---|
| [`fake-table-demote`](components/fake-table-demote/component.md) | 判定竖线表格块是不是真表格；把单列 / 空单元格为主 / 断词碎片三类伪表降级成纯文本行 | `markdown string` → `(new_text, counts)` | `upstream/converter/strip_fake_tables.py#classify` | 无（纯标准库） | 已实跑 2026-12-15 |

装配顺序与未拆出清单见 [`components/README.md`](components/README.md)。

## 产品构想

为什么这样切、每一环删掉会缺什么、在哪些分岔口上做了什么取向 —— 见 [`PRODUCT-IDEA.md`](PRODUCT-IDEA.md)。

一句话版：转换（0 token）→ 校验（失败即中断）→ 清理（伪表降级）→ 引用（cite or it didn't happen），插图靠确定性 QC gate 而不是模型感觉。

## 怎么用

**只想清理一份 markdown 语料的伪表**（今天就能用）：

```bash
cd components/fake-table-demote
python src/fake_table_demote.py --stats < example_input.md
```

**想用完整工具把 PDF 转成语料**：

```bash
cd upstream
pip install -e .
t2n-convert --book 《病理学》      # 详见 upstream/README.md 与 upstream/docs/setup-details.md
```

## 边界

- `upstream/` 是别人的代码，本仓不改它；要改行为请另开组件，并在 `component.md` 的"与上游差异"里写清
- 组件只承诺 `component.md` 里写明的输入输出；上游那些"顺带做的事"不继承
- 上游不含索引器，语义检索属 `ask-your-library`，不在本产品范围
- 本整品页只拆了 1 个组件，`decomposition.status = draft`；未拆部分已如实登记在 `components/README.md`

## 验证记录

| 日期 | 做了什么 | 结果 |
|---|---|---|
| 2026-12-15 | 上游完整性扫描：183 个文本文件查本机路径 / 账号 / token / 内网地址 / 邮箱 | 0 命中，`upstream/` 无需清洗 |
| 2026-12-15 | `fake-table-demote` 实跑 `example.md` | 通过：`single-column=1 mostly-empty=1 word-split=1 kept=2`，两个真表原样保留 |
| 2026-12-15 | 首段落盘提交 `add: textbook-to-note (product, pipelines/docs)` | 188 文件 / 35085 行，已推送 |
