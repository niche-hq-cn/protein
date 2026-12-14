# Mcp

MCP server / 连接器配置。收：可直接启动、工具清单明确的服务。不收：需要私有凭证且无占位说明的配置。

与 `adapters/` 的分界：能独立启动、有工具清单的是服务；只是一层接口翻译归 `adapters/`。

每条零件一个子目录，结构照 `_template/` 复制；`meta.yaml` 必须填 `domain`；登记到 `INDEX.md` 并同步覆盖矩阵与 `WISHLIST.md`。
