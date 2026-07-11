"""
新易盛(300502.SZ)双均线策略回测引擎
- 读取 raw_data.json
- 输出 dashboard_data.json（看板所需的所有数据）
- 多种均线参数组合预计算
"""
import json
import os
from datetime import datetime

WORKDIR = r"D:\dashboard"

def load_data():
    with open(os.path.join(WORKDIR, "raw_data.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
    # 按日期升序
    data.sort(key=lambda x: x["trade_date"])
    return data

def to_float(x):
    try:
        return float(x) if x is not None else 0.0
    except (ValueError, TypeError):
        return 0.0

def calc_indicators(closes, short, long, dates):
    """计算 SMA、长短均线、信号、回测"""
    n = len(closes)
    sma_short = [None] * n
    sma_long = [None] * n
    signal = [0] * n

    # SMA
    for i in range(n):
        if i >= short - 1:
            sma_short[i] = sum(closes[i - short + 1:i + 1]) / short
        if i >= long - 1:
            sma_long[i] = sum(closes[i - long + 1:i + 1]) / long

    # 信号：金叉(短上穿长) = +1, 死叉(短下穿长) = -1
    for i in range(1, n):
        if sma_short[i] is None or sma_long[i] is None or sma_short[i-1] is None or sma_long[i-1] is None:
            continue
        prev_diff = sma_short[i-1] - sma_long[i-1]
        curr_diff = sma_short[i] - sma_long[i]
        if prev_diff <= 0 and curr_diff > 0:
            signal[i] = 1   # 金叉：买入
        elif prev_diff >= 0 and curr_diff < 0:
            signal[i] = -1  # 死叉：卖出

    return sma_short, sma_long, signal

def backtest(dates, closes, signal, init_cash=100000.0, commission=0.0003, slippage=0.001):
    """模拟回测：满仓买入持有，信号反转时换仓（保留 1 份底仓避免空仓展示）"""
    n = len(closes)
    cash = init_cash
    shares = 0
    in_position = False
    entry_price = 0.0
    entry_date = None

    equity = [init_cash] * n
    positions = [0] * n       # 0/1 持仓状态
    trades = []              # 交易记录
    peak = init_cash
    max_dd = 0.0
    max_dd_start = dates[0]
    max_dd_end = dates[0]

    for i in range(n):
        price = closes[i]
        sig = signal[i]

        # 处理信号
        if sig == 1 and not in_position and i > 0:
            # 金叉买入：满仓（扣除手续费+滑点）
            buy_price = price * (1 + slippage)
            cost_ratio = 1 + commission
            shares = int(cash / (buy_price * cost_ratio) // 100 * 100)  # A 股 100 股一手
            if shares >= 100:
                spend = shares * buy_price * cost_ratio
                cash -= spend
                in_position = True
                entry_price = buy_price
                entry_date = dates[i]
                trades.append({
                    "date": dates[i],
                    "action": "buy",
                    "price": round(buy_price, 2),
                    "shares": shares,
                    "amount": round(spend, 2)
                })
        elif sig == -1 and in_position:
            # 死叉卖出
            sell_price = price * (1 - slippage)
            proceeds = shares * sell_price * (1 - commission)
            pnl = proceeds - shares * entry_price * (1 + commission)
            cash += proceeds
            trades.append({
                "date": dates[i],
                "action": "sell",
                "price": round(sell_price, 2),
                "shares": shares,
                "amount": round(proceeds, 2),
                "pnl": round(pnl, 2),
                "pnl_pct": round(pnl / (shares * entry_price) * 100, 2)
            })
            shares = 0
            in_position = False
            entry_price = 0.0

        # 计算当日权益
        if in_position:
            equity[i] = cash + shares * price
            positions[i] = 1
        else:
            equity[i] = cash
            positions[i] = 0

        # 最大回撤
        if equity[i] >= peak:
            peak = equity[i]
            max_dd_start = dates[i]
        dd = (equity[i] - peak) / peak * 100
        if dd < max_dd:
            max_dd = dd
            max_dd_end = dates[i]

    # 最后一笔持仓的浮盈
    last_in_pos = in_position
    if in_position:
        last_price = closes[-1]
        pnl = shares * (last_price - entry_price) * (1 - commission)
        trades.append({
            "date": dates[-1],
            "action": "holding",
            "price": round(last_price, 2),
            "shares": shares,
            "entry_price": round(entry_price, 2),
            "unrealized_pnl": round(pnl, 2),
            "unrealized_pnl_pct": round(pnl / (shares * entry_price) * 100, 2)
        })

    # 买入持有基准
    bh_shares = int(init_cash / (closes[0] * (1 + slippage)) // 100 * 100)
    bh_equity = [bh_shares * c * (1 - commission) + (init_cash - bh_shares * closes[0] * (1 + commission + slippage)) for c in closes]
    bh_return = (bh_equity[-1] / bh_equity[0] - 1) * 100

    # 策略指标
    strat_return = (equity[-1] / init_cash - 1) * 100
    days = (datetime.strptime(dates[-1], "%Y%m%d") - datetime.strptime(dates[0], "%Y%m%d")).days
    years = max(days / 365.25, 0.01)
    ann_return = ((equity[-1] / init_cash) ** (1 / years) - 1) * 100

    # 日收益率
    daily_ret = [0.0] * n
    for i in range(1, n):
        daily_ret[i] = (equity[i] / equity[i-1] - 1) if equity[i-1] > 0 else 0

    avg_ret = sum(daily_ret) / n
    std_ret = (sum((r - avg_ret) ** 2 for r in daily_ret) / n) ** 0.5
    sharpe = (avg_ret / std_ret * (252 ** 0.5)) if std_ret > 0 else 0

    # 胜率
    closed_trades = [t for t in trades if t.get("action") == "sell"]
    wins = [t for t in closed_trades if t.get("pnl", 0) > 0]
    win_rate = len(wins) / len(closed_trades) * 100 if closed_trades else 0
    avg_pnl_pct = sum(t.get("pnl_pct", 0) for t in closed_trades) / len(closed_trades) if closed_trades else 0

    return {
        "equity": [round(e, 2) for e in equity],
        "bh_equity": [round(e, 2) for e in bh_equity],
        "positions": positions,
        "trades": trades,
        "max_dd": round(max_dd, 2),
        "max_dd_start": max_dd_start,
        "max_dd_end": max_dd_end,
        "strat_return": round(strat_return, 2),
        "bh_return": round(bh_return, 2),
        "ann_return": round(ann_return, 2),
        "sharpe": round(sharpe, 3),
        "win_rate": round(win_rate, 2),
        "trade_count": len(closed_trades),
        "avg_pnl_pct": round(avg_pnl_pct, 2),
        "last_in_pos": last_in_pos,
        "daily_ret": [round(r * 100, 3) for r in daily_ret]
    }

def main():
    raw = load_data()
    print(f"Loaded {len(raw)} records")
    print(f"Date range: {raw[0]['trade_date']} ~ {raw[-1]['trade_date']}")

    dates = [r["trade_date"] for r in raw]
    closes = [to_float(r["close"]) for r in raw]
    opens = [to_float(r["open"]) for r in raw]
    highs = [to_float(r["high"]) for r in raw]
    lows = [to_float(r["low"]) for r in raw]
    vols = [to_float(r["vol"]) for r in raw]
    amounts = [to_float(r["amount"]) for r in raw]

    # 主推荐参数：6/28（与截图一致）
    primary_short, primary_long = 6, 28
    sma_s, sma_l, signal = calc_indicators(closes, primary_short, primary_long, dates)
    result = backtest(dates, closes, signal)

    # 预计算多种参数组合
    preset_results = {}
    for s, l in [(5, 15), (6, 28), (10, 30), (20, 60)]:
        ss, sl, sig = calc_indicators(closes, s, l, dates)
        preset_results[f"{s},{l}"] = backtest(dates, closes, sig)

    # 输出 dashboard_data.json
    output = {
        "meta": {
            "ts_code": "300502.SZ",
            "name": "新易盛",
            "industry": "通信设备-光模块",
            "exchange": "SZ",
            "date_range": [dates[0], dates[-1]],
            "trading_days": len(dates),
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "primary_params": {"short": primary_short, "long": primary_long}
        },
        "ohlc": {
            "dates": dates,
            "open": [round(x, 2) for x in opens],
            "high": [round(x, 2) for x in highs],
            "low": [round(x, 2) for x in lows],
            "close": [round(x, 2) for x in closes],
            "volume": [round(x, 2) for x in vols],
            "amount": [round(x, 2) for x in amounts]
        },
        "indicators": {
            "sma_short": [round(x, 2) if x is not None else None for x in sma_s],
            "sma_long": [round(x, 2) if x is not None else None for x in sma_l],
            "signal": signal
        },
        "primary": {
            "params": {"short": primary_short, "long": primary_long},
            "result": result
        },
        "presets": preset_results
    }

    with open(os.path.join(WORKDIR, "dashboard_data.json"), "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, separators=(",", ":"))

    # 摘要
    p = result
    def _d(s): return datetime.strptime(s, "%Y%m%d").strftime("%Y-%m-%d")
    print(f"\n=== 主参数 SMA({primary_short},{primary_long}) ===")
    print(f"  累计收益率: {p['strat_return']:.2f}%   基准: {p['bh_return']:.2f}%")
    print(f"  年化收益率: {p['ann_return']:.2f}%")
    print(f"  夏普比率:   {p['sharpe']}")
    dd_range = f"{_d(min(p['max_dd_start'], p['max_dd_end']))} ~ {_d(max(p['max_dd_start'], p['max_dd_end']))}"
    print(f"  最大回撤:   {p['max_dd']:.2f}%  ({dd_range})")
    print(f"  胜率:       {p['win_rate']:.1f}%   交易 {p['trade_count']} 笔")
    print(f"  平均收益:   {p['avg_pnl_pct']:.2f}%")
    print(f"  当前持仓:   {'是' if p['last_in_pos'] else '否'}")

    print(f"\n=== 不同参数对比 ===")
    for k, v in preset_results.items():
        print(f"  SMA({k}): 累计={v['strat_return']:+.2f}%  年化={v['ann_return']:+.2f}%  夏普={v['sharpe']:.2f}  回撤={v['max_dd']:+.2f}%  胜率={v['win_rate']:.0f}%")

    out_size = os.path.getsize(os.path.join(WORKDIR, "dashboard_data.json")) / 1024
    print(f"\n输出: dashboard_data.json ({out_size:.1f} KB)")

if __name__ == "__main__":
    main()
