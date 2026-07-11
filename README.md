# AI-quant 新易盛量化分析看板

基于 Tushare 数据的 A 股量化分析项目，包含两个交互式看板。

## 看板导航

| 看板 | 说明 | 访问路径 |
|---|---|---|
| **K 线行情看板** | 242 天 K 线 + 成交量 + 技术指标 | `/`（根目录） |
| **双均线策略回测看板** | 492 天双均线策略回测 + 参数对比 | `/backtest-board/` |

## 数据来源

- **股票**: 新易盛（300502.SZ）
- **行业**: 通信设备-光模块
- **接口**: Tushare Pro `daily` + `daily_basic`

### K 线行情看板
- **区间**: 2025-07-04 ~ 2026-07-03（242 个交易日）
- **近一年涨幅**: +309.82%

### 双均线策略回测看板
- **区间**: 2024-07-01 ~ 2026-07-10（492 个交易日）
- **策略**: SMA 双均线交叉（金叉买入/死叉卖出）
- **默认参数**: MA(6, 28)
- **预设参数**: MA(5,15) / MA(6,28) / MA(10,30) / MA(20,60)

## 文件结构

```
├── index.html              # K 线行情看板（数据内嵌）
├── data.json               # K 线看板数据（242 天）
├── process_data.py         # K 线数据处理脚本
├── portfolio.html          # 金融主题作品集
├── style.css               # 作品集样式
├── script.js               # 作品集脚本
├── charts/                 # 技术指标图表
├── xinyisheng_technical_analysis.ipynb  # 技术指标分析 Notebook
├── xinyisheng_with_indicators.csv       # 含指标数据
├── 新易盛技术指标分析报告.docx            # Word 报告
└── backtest-board/         # 双均线策略回测看板
    ├── index.html           # 回测看板主页面
    ├── data.json            # 492 天回测数据
    └── process_data.py      # 回测数据生成脚本
```

## 双均线策略回测看板功能

- **参数面板**: 自定义短期/长期均线天数，实时回测
- **4 组预设参数**: 一键切换 MA(5,15) / MA(6,28) / MA(10,30) / MA(20,60)
- **核心指标卡**: 累计收益、年化收益、夏普比率、最大回撤、胜率、交易次数
- **交互图表**: 股价+均线+买卖信号、资金曲线 vs 买入持有、回撤分析
- **交易明细表**: 每笔买卖记录（日期/价格/数量/盈亏）
- **参数对比表**: 4 种预设参数的指标横向对比，最优值高亮
- **纯 JS 回测引擎**: 前端实时计算，无需后端

## 技术栈

- ECharts 5.5（图表可视化）
- 纯 HTML/CSS/JS（无构建工具）
- Tushare Pro API（数据源）
- GitHub Pages（部署）

## 使用方式

### 在线访问
部署到 GitHub Pages 后：
- K 线看板: `https://warrioraaaaa.github.io/AI-quant-/`
- 回测看板: `https://warrioraaaaa.github.io/AI-quant-/backtest-board/`

### 本地运行
```bash
cd AI-quant-
python -m http.server 8092
# K 线看板: http://localhost:8092/
# 回测看板: http://localhost:8092/backtest-board/
```
