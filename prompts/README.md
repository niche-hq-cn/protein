# Prompts

提示词件与模板（表达层）。收：可替换、可关闭、输入输出的边界写清楚。不收：塞进业务逻辑的大段咒语。

与 `components/` 的分界：纯文本表达层，不含可执行实现。

每条零件一个子目录，结构照 `_template/` 复制；`meta.yaml` 必须填 `domain`；登记到 `INDEX.md` 并同步覆盖矩阵与 `WISHLIST.md`。
