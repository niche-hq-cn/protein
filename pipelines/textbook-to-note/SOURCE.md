# 上游来源与改动声明

> 这一页回答两个问题：**东西是从哪来的**，以及**哪些不是原样的**。

## 来源

| 项 | 值 |
|---|---|
| 产品名 | textbook-to-note |
| 上游地址 | https://github.com/drpwchen/textbook-to-note |
| 版本 / commit | `1.0.1` / `7a06429a309faf75e49a0de72ed3bc926001754e`（2026-12-09 发布） |
| 许可证 | MIT（Copyright © 2026 Po-Wei Chen / drpwchen） |
| 获取日期 | 2026-12-15 |
| 原样存放位置 | `upstream/` |
| 完整性 | 完整：`git clone --depth 1` 全量留存 185 个文件 / 4.71 MB，含 converter、figures、citations、shared、skills、workflows、docs、examples、openspec、`.claude-plugin/`、`pyproject.toml`、`requirements.txt`、`LICENSE`、`CHANGELOG.md`；未删任何文件 |

### 上游第三方素材

| 素材 | 位置 | 许可 |
|---|---|---|
| OpenStax 样章 PDF（quickstart 用） | `upstream/examples/sample/` | CC BY 4.0，署名见 `upstream/examples/sample/ATTRIBUTION.md` |
| 文档配图 | `upstream/docs/assets/` | 随项目 MIT |

## 改动声明

| 项 | 值 |
|---|---|
| 是否修改上游源码 | **否**。`upstream/` 与 commit `7a06429` 逐字节一致（clone 后仅移除 `.git/`，文件内容零改动） |
| 若修改过，改了什么 | 无 |
| 删除的文件 | 无（仅未保留 `.git/` 版本库目录） |
| 清理的隐私数据 | 无（对 183 个文本文件做了关键字与正则全量扫描：本机路径、用户名、Marvis UID、token/PAT/`access_token`/`refresh_token`/`client_secret`、Bearer 头、邮箱、手机号、内网 IP、AIGC front matter 字段，**命中 0 处**，无需清洗） |

## 许可证与再分发

- 许可证类型：**MIT**
- 原许可证文件：`upstream/LICENSE`（保留原样，未删未改）
- 是否允许再分发：**是**，保留版权声明与许可全文即可
- 依赖侧提示（上游 README 已声明，此处如实转述）：核心 PDF 读取依赖 **PyMuPDF（`fitz`）为 AGPL-3.0**，本项目源码 MIT 但该依赖不可选；若把拆解件用于闭源产品或对外托管服务，需自行评估 AGPL 义务。可选表格引擎 Docling 为 MIT 且默认不安装。
- 本仓库分发范围：`upstream/` 内为 MIT 原样代码，合规。

## 拆解与原产品的差异

> 拆解产物尚未开始，下表在每拆出一个组件后补行。当前状态：`decomposition.status = draft`，组件数 0。

| 组件 | 与上游行为一致 | 差异点 |
|---|---|---|
| _（待第一个组件拆出后填写）_ | | |

### 预期不拆出的部分（先登记，拆不动也要如实登记）

| 部分 | 为什么不拆 | 现状 |
|---|---|---|
| 交互式 AI 写作工作流（`upstream/workflows/note-writing.md` + `upstream/skills/`） | 靠提示词与 agent 行为约束，不是可执行代码，属 `prompts/` 形态另议 | 上游存在，本页只做引用与拓扑说明 |
| OCR 阶梯（Surya / PaddleOCR-VL / 本地视觉模型 / 前沿视觉） | 每级都要独立 venv、GPU 或大模型权重，属环境依赖而非零件 | 上游以适配器接口提供，本页登记为未拆 |
| 语义检索（stage 3） | 上游明确"本仓不带索引器"，实际实现位于姊妹仓 `ask-your-library` | 不在本仓范围 |
| 文档配图与 `openspec/` 变更档案 | 属文档资产，无运行行为 | 随 `upstream/` 原样保存供溯源 |

> 拆解不是复刻：**去掉耦合是目的，如实登记差异是底线**。
