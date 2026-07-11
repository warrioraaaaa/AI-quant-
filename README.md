# AI-quant 新易盛量化分析看板

基于 Tushare 数据的 A 股量化分析项目，包含三个交互式看板。

## 看板导航

| 看板 | 说明 | 访问路径 |
|---|---|---|
| **K 线行情看板** | 242 天 K 线 + 成交量 + 技术指标 | `/`（根目录） |
| **双均线策略回测看板** | 492 天双均线策略回测 + 参数对比 | `/backtest-board/` |
| **海龟法则回测看板** | 5 只股票海龟交易法则策略回测 + 敏感性分析 | `/turtle-board/` |

## 数据来源

- **接口**: Tushare Pro `daily` + `daily_basic`
- **股票**: 新易盛（300502.SZ）、中芯国际（688981.SH）、德科立（688205.SH）、腾景科技（688195.SH）、德明利（001309.SZ）

### K 线行情看板
- **区间**: 2025-07-04 ~ 2026-07-03（242 个交易日）
- **近一年涨幅**: +309.82%

### 双均线策略回测看板
- **区间**: 2024-07-01 ~ 2026-07-10（492 个交易日）
- **策略**: SMA 双均线交叉（金叉买入/死叉卖出）
- **默认参数**: MA(6, 28)
- **预设参数**: MA(5,15) / MA(6,28) / MA(10,30) / MA(20,60)

### 海龟法则回测看板
- **区间**: 2024-07-01 ~ 2026-07-10（486~492 个交易日）
- **策略**: 海龟交易法则（唐奇安通道突破 + ATR 止损 + 1% 风险头寸管理）
- **默认参数**: 入场N=20 / 退出M=10 / ATR=20 / 止损2×ATR
- **预设方案**: 默认 / 激进(N=10,M=5) / 保守(N=55,M=20)
- **可调参数**: 入场通道周期、退出通道周期、ATR周期、加仓步长、单笔仓位、止损系数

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
├── backtest-board/         # 双均线策略回测看板
│   ├── index.html           # 回测看板主页面
│   ├── data.json            # 492 天回测数据
│   └── process_data.py      # 回测数据生成脚本
└── turtle-board/           # 海龟法则回测看板
    ├── index.html           # 海龟看板主页面
    ├── turtle-data.json     # 5 只股票数据（K线+交易+指标+敏感度）
    └── build_data.py        # 数据生成脚本
```

## 海龟法则回测看板功能

- **5 只股票切换**: 新易盛、中芯国际、德科立、腾景科技、德明利
- **参数面板**: 入场/退出通道周期、ATR周期、加仓步长、单笔仓位、止损系数，实时回测
- **3 组预设方案**: 一键切换默认/激进/保守
- **6 个核心指标卡**: 年化收益、夏普比率、最大回撤、胜率、交易笔数、止损次数
- **交互图表**:
  - 净值曲线（策略 vs 满仓买入持有 vs 等仓位买入持有）
  - 价格通道 + 买卖点（唐奇安通道 N日高 / M日低）
  - ATR 指标（平均真实波幅）
  - 回撤曲线
  - 参数敏感性热力图（入场周期 × 退出周期 → 累计收益）
- **交易明细表**: 每笔买卖记录（日期/价格/数量/盈亏/入场价/止损价/ATR）
- **5 只股票横向对比表**: 年化/累计/夏普/回撤/胜率/交易笔数/BH收益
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
- 双均线看板: `https://warrioraaaaa.github.io/AI-quant-/backtest-board/`
- 海龟看板: `https://warrioraaaaa.github.io/AI-quant-/turtle-board/`

### 本地运行
```bash
cd AI-quant-
python -m http.server 8092
# K 线看板: http://localhost:8092/
# 双均线看板: http://localhost:8092/backtest-board/
# 海龟看板: http://localhost:8092/turtle-board/
```
