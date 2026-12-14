# 收录标准与推翻流程

## 一、一条零件的最低要求

六条全过才算收录，缺一条就停在 `draft`：

| # | 要求 | 检查方式 |
|---|---|---|
| 1 | 自包含 | 把该目录单独拷出去，仍能跑通；不引用其他零件的实现 |
| 2 | 可直接用 | 不改代码就能跑通 `example.md` |
| 3 | 边界清楚 | README 写明「什么时候用 / 什么时候别用 / 输入 / 输出」 |
| 4 | 依赖写死 | 版本、运行环境、外部凭证占位全部列明 |
| 5 | 可复现 | 实跑命令与结果写进 README 的验证记录 |
| 6 | 可推翻 | `meta.yaml` 齐全（含 `category` 与 `domain`），状态与推翻记录不静默覆盖 |

**硬约束**：零件只做它被声明的事。不注入没被要求的行为、不改全局状态、不替使用者生成结构。

### 选对形态（拿不准时按这张表走）

先问「**它是怎么被拿起来的**」，再问「**它能干哪一类活**」（后者填 `domain`）。

| 它长这样 | 放这里 | 别放成 |
|---|---|---|
| 带 `SKILL.md`、给 Agent 加载的能力包 | `skills/` | `prompts/` |
| 一个能启动、有工具清单的服务 | `mcp/` | `adapters/` |
| 纯文本的提示词 / 变量模板 | `prompts/` | `snippets/` |
| 有明确输入输出、无界面、可嵌进任何项目的库 / 引擎 | `components/` | `ui/`、`adapters/`、`pipelines/` |
| 把外部服务 / 模型 / 协议包成统一、可换掉的接口 | `adapters/` | `components/` |
| 给人看的组件、样式、交互 | `ui/` | `components/` |
| 单文件、几行、粘过去就跑的函数 | `snippets/` | `components/` |
| 不含控制流的 schema / 词典 / 规则集 / 配置 / 夹具 | `data/` | `scaffolds/`、`snippets/` |
| 一整套目录骨架，clone 就能起项目 | `scaffolds/` | `data/` |
| 编排了好几步、一条命令跑完 | `pipelines/` | `components/` |
| 只回答「到底行不行」的测试 / 基准 / 检查 | `evals/` | `pipelines/` |
| 引用其他零件 ID 串出一次具体做法 | `recipes/` | 复制一份实现的第二副本 |

**最容易搞混的两组**：`components/` vs `ui/`（看不见的能力 / 看得见的形状）；`components/` vs `adapters/`（自己就是能力 / 只是把别人的能力翻译一遍）。
跨多文件、带模型或二进制、需要安装初始化的，一律不算 `snippets/`。

## 二、收录流程

1. 复制 `_template/` 到 `<category>/<id>/`（id 用小写连字符）
2. 填 `README.md`、`meta.yaml`、`example.md`
3. 实跑一次示例，把命令与环境写进验证记录
4. `status` 只能从 `draft` → `verified`，且必须有人实跑过；`verified_at` 填真实日期
5. 在 `INDEX.md` 加一行（含 `domain`）、把覆盖矩阵对应格子 `0 → 1`、更新按形态统计
6. 从 `WISHLIST.md` 删掉被填上的那一行，并在提交信息里说明填了哪个空格子
7. 提交信息写 `add: <id> (<category>/<domain>)`

## 三、推翻流程（对应「可拆，而非融合」）

不删除、不静默覆盖。

1. 把 `meta.yaml` 的 `status` 改成 `deprecated`
2. 在 `overturn_log` 追加一条：日期 + 为什么不再可用（是跑不通了、有更好的、还是前提变了）
3. 有替代品就填 `replaced_by`
4. `INDEX.md` 保留该行，只改 status 列
5. 提交信息写 `overturn: <id> — <一句话理由>`

> 结构必须能被看见、替换、推翻 —— 推翻它的那一刻，才是建构开始之时。

## 四、增删分类与能力域

两维都不是定死的，但改就要改全套，不许只改一处：

**加一类形态**，同时做六件事：建目录 → 放该目录 `README.md`（写清收什么 / 不收什么 / 与相邻类分界）→ 根 `README.md` 目录表加行 → `INDEX.md` 矩阵加行、按形态统计加行 → `CONTRIBUTING.md` 判定表加行 → `_template/meta.yaml` 的 `category` 取值注释更新。

**加一个 `domain`**，同时做五件事：`README.md` 能力域表 → `INDEX.md` 矩阵加列、合计加列 → `WISHLIST.md` 加一节 → `CONTRIBUTING.md` 说明 → `_template/meta.yaml` 取值注释。

砍形态或砍 domain 都不删历史：把它标进推翻记录写清理由，已收录零件的 `meta.yaml` 保留原值，只在 `INDEX.md` 里标 `deprecated`。

## 五、什么不该进来

- 教程、笔记、理念文档、链接清单
- 只能在作者本机跑的脚本
- 从大项目里抠出来、缺上下文的碎片
- 替使用者生成结构的封装
- 未验证却标 `verified` 的任何东西
