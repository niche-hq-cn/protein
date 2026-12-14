# Ui

前端组件与样式件。收：无业务耦合、自带最小示例的组件 / CSS。不收：整站主题、高饱和色块、遮字的装饰。

与 `components/` 的分界：`ui/` 给人看形状和样式，`components/` 给程序调能力。同一个 markdown 功能，页面外壳归这里，解析内核归 `components/`。

每条零件一个子目录，结构照 `_template/` 复制；`meta.yaml` 必须填 `domain`；登记到 `INDEX.md` 并同步覆盖矩阵与 `WISHLIST.md`。
