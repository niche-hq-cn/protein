# 零件索引

> AI 读这一张表就知道「手上有什么可用」，以及**手上没有什么**。
> 新增或推翻零件，必须同步改这里；收录成功后还要把覆盖矩阵对应格子从 `0` 改成 `1`。
> `status`：`verified` 可直接用 / `draft` 待验证 / `deprecated` 被推翻但保留。
> `domain` 取值见 `README.md` 第二维表格；`category` 即一级目录名。

| id | category | domain | 一句话 | 什么时候用 | 什么时候别用 | status | verified_at |
|---|---|---|---|---|---|---|---|
| _（暂无，等第一条零件）_ | | | | | | | |

## 整品页（完整产品 + 拆解组件）

> 整品页 = 完整工具原样（`upstream/`）+ 按功能拆出的组件（`components/`）+ 产品构想拆解（`PRODUCT-IDEA.md`）。
> 组件默认只在本产品页内被调用，**不单独计入下方覆盖矩阵**；升格为独立零件后才计入。
> `decomp`：`draft` 部分拆出 / `partial` 主链路已拆出 / `complete` 全链路可装配。

| tool-id | category | domain | 上游 | 组件数 | decomp | 状态 |
|---|---|---|---|---|---|---|
| [textbook-to-note](pipelines/textbook-to-note/README.md) | pipelines | docs | [drpwchen/textbook-to-note](https://github.com/drpwchen/textbook-to-note) MIT | 1 | draft | draft |

## 覆盖矩阵：形态 × 能力域

> 格子里的数字 = 该形态、该能力域下已 `verified` 的零件数。
> **整行空白**：这一类活 AI 还得现写现调。**整列空白**：这一类交付形态被荒废了。

| category \ domain | text | vision | docs | audio | video | web | storage | ai | devtools | security | i18n | general |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| skills | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| mcp | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompts | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| components | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| adapters | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ui | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| snippets | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| data | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scaffolds | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pipelines | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| evals | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| recipes | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **合计** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

**已覆盖格子：0 / 144。**

## 按形态统计

| category | verified | draft | deprecated |
|---|---|---|---|
| skills | 0 | 0 | 0 |
| mcp | 0 | 0 | 0 |
| prompts | 0 | 0 | 0 |
| components | 0 | 0 | 0 |
| adapters | 0 | 0 | 0 |
| ui | 0 | 0 | 0 |
| snippets | 0 | 0 | 0 |
| data | 0 | 0 | 0 |
| scaffolds | 0 | 0 | 0 |
| pipelines | 0 | 0 | 0 |
| evals | 0 | 0 | 0 |
| recipes | 0 | 0 | 0 |
| **合计** | 0 | 0 | 0 |

> 种类本身就是能力：空格子不是失败，是下一次该补哪一类结构域的清单。
> 一个蛋白能干什么，取决于它有哪些结构域；AI 能组合出什么，取决于这张表上有什么。
> 具体缺哪些能力，看 `WISHLIST.md`（**那里一条都还没收录**）。
