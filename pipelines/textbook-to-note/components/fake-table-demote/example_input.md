# 示例输入：四种形态各一个，其中三个应被降级、两个必须保留

## 1. 单列伪表（页眉被线框检测成表）—— 应降级

| THE DRUGS vviiii |

## 2. 空单元格为主（图表坐标轴标签）—— 应降级

|  |  |  | Toe region |
|  |  |  |  |
|  |  |  | Damage region |

## 3. 断词碎片（标签被切成几段）—— 应降级

|  |  |  | Hyster | esis area |
| Unloa | ding pat | h |  |  |

## 4. 真实表格 —— 必须保留

| Fiber type | Conduction velocity (m/s) | Diameter (um) |
|---|---|---|
| Aalpha | 80-120 | 12-20 |
| Adelta | 12-30 | 2-5 |
| C | 0.5-2 | 0.4-1.2 |

## 5. 被编号过的单列清单表 —— 必须保留（编号否决）

| Table 52.1 Essential amino acids |
|---|
| Histidine |
| Isoleucine |
