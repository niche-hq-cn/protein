# Skills

Agent Skill：带 SKILL.md 的能力包，AI 可直接加载调用。收：一个明确能力、无隐藏依赖。不收：需要人工改一堆配置才能跑的半成品。

与 `components/` 的分界：带 `SKILL.md`、给 Agent 加载的才在这里；纯功能库归 `components/`。

每条零件一个子目录，结构照 `_template/` 复制；`meta.yaml` 必须填 `domain`；登记到 `INDEX.md` 并同步覆盖矩阵与 `WISHLIST.md`。
