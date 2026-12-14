# Pipelines

构建、部署、数据处理的可执行流程。收：一条命令能跑完、失败有明确报错。不收：只能在作者本机跑的脚本。

与 `components/` 的分界：编排多步的是流程；单步能力库归 `components/`。

每条零件一个子目录，结构照 `_template/` 复制；`meta.yaml` 必须填 `domain`；登记到 `INDEX.md` 并同步覆盖矩阵与 `WISHLIST.md`。
