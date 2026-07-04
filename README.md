# AI-quant 新易盛 K 线行情看板

基于 Tushare 数据的 A 股 K 线 + 成交量交互式看板。

## 数据来源

- **股票**: 新易盛（300502.SZ）
- **区间**: 2025-07-04 ~ 2026-07-03（242 个交易日）
- **接口**: Tushare Pro `daily` + `daily_basic`
- **近一年涨幅**: +309.82%

## 文件说明

| 文件 | 说明 |
|---|---|
| `index.html` | K 线看板主页面（数据已内嵌，双击即可打开） |
| `data.json` | 242 天日线数据（JSON 格式） |
| `process_data.py` | 数据处理脚本（含 Tushare 原始数据） |
| `portfolio.html` | 金融主题个人作品集网页 |
| `style.css` | 作品集样式 |
| `script.js` | 作品集脚本 |

## 看板功能

- **K 线蜡烛图**: A 股涨红跌绿配色，MA5/10/20/60 均线
- **成交量柱状图**: 与 K 线涨跌同步着色，缩放联动
- **交互操作**: 拖拽缩放、滚轮缩放、十字光标 tooltip
- **统计卡片**: 年度涨幅、52 周高低点、最大单日涨跌等

## 使用方式

### 方式一：直接打开
双击 `index.html` 即可在浏览器中查看（数据已内嵌）。

### 方式二：本地服务器
```bash
npx http-server -p 8092
# 浏览器访问 http://localhost:8092
```

### 部署到 GitHub Pages
1. 推送到 GitHub 仓库
2. Settings → Pages → Branch 选 `main`
3. 访问 `https://warrioraaaaa.github.io/AI-quant-/`

## 技术栈

- ECharts 5.4（K 线图表）
- 纯 HTML/CSS/JS（无构建工具）
- Tushare Pro API（数据源）
