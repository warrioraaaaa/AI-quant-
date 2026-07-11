"""
海龟策略看板数据准备脚本
读取 task4 中 5 只股票的 CSV + trades + metrics，生成 JSON 供前端使用
- 含 K 线/通道/ATR/净值/交易信号/敏感度
"""
import json
import os
import csv
import sys

TASK4 = r"D:\work Buddy\作业\task4"
OUT = r"D:\dashboard\turtle-board\turtle-data.json"

STOCKS = [
    {"ts_code": "300502.SZ", "name": "新易盛", "dir": "新易盛_300502", "csv": r"D:\work Buddy\作业\task3\stock_data.csv", "industry": "通信设备"},
    {"ts_code": "688981.SH", "name": "中芯国际", "dir": "中芯国际_688981", "csv": r"D:\work Buddy\作业\task3\中芯国际_688981\stock_data.csv", "industry": "半导体"},
    {"ts_code": "688205.SH", "name": "德科立", "dir": "德科立_688205", "csv": r"D:\work Buddy\作业\task3\德科立_688205\stock_data.csv", "industry": "光通信"},
    {"ts_code": "688195.SH", "name": "腾景科技", "dir": "腾景科技_688195", "csv": r"D:\work Buddy\作业\task3\腾景科技_688195\stock_data.csv", "industry": "光通信"},
    {"ts_code": "001309.SZ", "name": "德明利", "dir": "德明利_001309", "csv": r"D:\work Buddy\作业\task3\德明利_001309\stock_data.csv", "industry": "半导体存储"},
]

DEFAULT_PARAMS = {"entry": 20, "exit": 10, "atr": 20, "stop_mult": 2.0, "risk_pct": 0.01, "fee": 0.0015, "init_capital": 100000.0}


def read_csv(path):
    """读取 Tushare 格式 OHLCV CSV"""
    rows = []
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({
                "date": r["trade_date"],
                "open": float(r["open"]),
                "high": float(r["high"]),
                "low": float(r["low"]),
                "close": float(r["close"]),
                "vol": float(r.get("vol", 0) or 0),
            })
    rows.sort(key=lambda x: x["date"])  # 升序
    return rows


def read_trades(path):
    """读取海龟交易记录"""
    out = []
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for r in reader:
            pnl = r.get("盈亏", "")
            pnl_pct = r.get("盈亏%", "")
            entry = r.get("入场价", "")
            stop = r.get("止损价", "")
            atr = r.get("ATR", "")
            out.append({
                "date": r["日期"],
                "action": r["操作"],
                "price": float(r["价格"]),
                "qty": int(r["数量"]),
                "amount": float(r["金额"]),
                "pnl": float(pnl) if pnl not in ("", None) else None,
                "pnl_pct": float(pnl_pct) if pnl_pct not in ("", None) else None,
                "entry_price": float(entry) if entry not in ("", None) else None,
                "stop_price": float(stop) if stop not in ("", None) else None,
                "atr": float(atr) if atr not in ("", None) else None,
            })
    return out


def read_metrics(path):
    """读取指标 JSON"""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_signals(ohlc, trades, params):
    """在 K 线上标注交易信号点位"""
    trade_map = {}  # date -> list of (action, price)
    for t in trades:
        if t["date"] not in trade_map:
            trade_map[t["date"]] = []
        trade_map[t["date"]].append({"action": t["action"], "price": t["price"]})

    buy_signals = []
    sell_signals = []
    stop_signals = []
    for date, items in trade_map.items():
        for it in items:
            if it["action"] == "buy":
                buy_signals.append({"date": date, "price": it["price"]})
            elif it["action"] == "sell":
                sell_signals.append({"date": date, "price": it["price"]})
            elif it["action"] == "stop_loss":
                stop_signals.append({"date": date, "price": it["price"]})
    return {"buy": buy_signals, "sell": sell_signals, "stop": stop_signals}


def compute_equity_curve(ohlc, trades, params):
    """根据交易记录重算净值曲线（用收盘价）"""
    init = params["init_capital"]
    fee = params["fee"]
    cash = init
    shares = 0
    pos = 0  # 0=空仓, 1=持仓
    entry_price = 0
    series = []
    trade_idx = 0
    trades_sorted = sorted(trades, key=lambda x: x["date"])

    for bar in ohlc:
        date = bar["date"]
        close = bar["close"]

        # 检查当日是否交易
        while trade_idx < len(trades_sorted) and trades_sorted[trade_idx]["date"] == date:
            t = trades_sorted[trade_idx]
            if t["action"] == "buy" and pos == 0:
                cost = t["amount"] + t["amount"] * fee
                if cost <= cash:
                    cash -= cost
                    shares = t["qty"]
                    pos = 1
                    entry_price = t["price"]
            elif t["action"] in ("sell", "stop_loss") and pos == 1:
                proceeds = t["amount"] - t["amount"] * fee
                cash += proceeds
                shares = 0
                pos = 0
            trade_idx += 1

        if pos == 1:
            equity = cash + shares * close
        else:
            equity = cash
        series.append({"date": date, "equity": round(equity, 2)})

    return series


def compute_buy_hold(ohlc, params):
    """计算买入持有基准曲线"""
    init = params["init_capital"]
    fee = params["fee"]
    if not ohlc:
        return []
    first_close = ohlc[0]["close"]
    shares = int((init * 0.999) / first_close)  # 留点手续费余量
    cost = shares * first_close * (1 + fee)
    cash = init - cost
    series = []
    for bar in ohlc:
        eq = cash + shares * bar["close"]
        series.append({"date": bar["date"], "equity": round(eq, 2)})
    return series


def downsample_ohlc(ohlc, max_points=500):
    """如果 K 线过多，做稀疏化"""
    n = len(ohlc)
    if n <= max_points:
        return ohlc
    step = max(1, n // max_points)
    out = ohlc[::step]
    if out[-1]["date"] != ohlc[-1]["date"]:
        out.append(ohlc[-1])
    return out


def main():
    out = {"stocks": {}, "params": DEFAULT_PARAMS, "version": 1}

    for s in STOCKS:
        print(f"[+] {s['name']} ({s['ts_code']})")
        try:
            ohlc = read_csv(s["csv"])
        except Exception as e:
            print(f"  ! CSV 读取失败: {e}")
            continue

        trades_path = os.path.join(TASK4, s["dir"], "turtle_trades.csv")
        metrics_path = os.path.join(TASK4, s["dir"], "turtle_metrics.json")

        if not os.path.exists(trades_path) or not os.path.exists(metrics_path):
            print(f"  ! 缺少 trades/metrics，跳过")
            continue

        trades = read_trades(trades_path)
        metrics = read_metrics(metrics_path)

        # 净值曲线
        equity = compute_equity_curve(ohlc, trades, DEFAULT_PARAMS)
        bh = compute_buy_hold(ohlc, DEFAULT_PARAMS)

        # 信号
        signals = build_signals(ohlc, trades, DEFAULT_PARAMS)

        # 稀疏化 K 线（前端 500 点以内）
        ohlc_small = downsample_ohlc(ohlc, 500)

        out["stocks"][s["ts_code"]] = {
            "name": s["name"],
            "ts_code": s["ts_code"],
            "industry": s["industry"],
            "ohlc": ohlc_small,
            "trades": trades,
            "signals": signals,
            "equity": equity,
            "buy_hold": bh,
            "metrics": metrics["metrics"],
            "sensitivity": metrics.get("sensitivity", []),
            "date_range": metrics.get("date_range", [ohlc[0]["date"], ohlc[-1]["date"]]),
            "trading_days": metrics.get("trading_days", len(ohlc)),
        }

    # 元信息
    out["stocks_meta"] = [
        {"ts_code": s["ts_code"], "name": s["name"], "industry": s["industry"]}
        for s in STOCKS if s["ts_code"] in out["stocks"]
    ]

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))

    size_kb = os.path.getsize(OUT) / 1024
    print(f"\n[OK] 写入 {OUT} ({size_kb:.1f} KB)")
    print(f"[OK] 标的数: {len(out['stocks'])}")


if __name__ == "__main__":
    main()
