"""
合并 5 只股票数据到 data.json（多标的版本）
每只股票包含: meta / ohlc / signals(MA5/MA15) / trades / metrics / primary / presets
"""
import json
import csv
import os
from pathlib import Path

BASE = Path('D:/work Buddy/作业/task3')
DASH = Path('D:/dashboard/backtest-board')

# 5 只股票定义
STOCKS = [
    # (子目录名, ts_code, name, exchange, industry)
    ('新易盛(原版)', '300502.SZ', '新易盛', 'SZ', '通信设备-光模块'),
    ('中芯国际_688981', '688981.SH', '中芯国际', 'SH', '半导体-晶圆代工'),
    ('德科立_688205', '688205.SH', '德科立', 'SH', '通信设备-光模块'),
    ('腾景科技_688195', '688195.SH', '腾景科技', 'SH', '通信设备-光器件'),
    ('德明利_001309', '001309.SZ', '德明利', 'SZ', '半导体-存储'),
]

def load_csv(path):
    """读取 tushare 格式的 csv (BOM 可能存在)"""
    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    return rows

def to_ohlc(rows):
    """提取 OHLC 字段"""
    return {
        'dates':   [r['trade_date'] for r in rows],
        'open':    [float(r['open'])  for r in rows],
        'high':    [float(r['high'])  for r in rows],
        'low':     [float(r['low'])   for r in rows],
        'close':   [float(r['close']) for r in rows],
        'volume':  [float(r['vol'])   for r in rows],
        'amount':  [float(r['amount']) for r in rows],
    }

def load_trades(path):
    trades = []
    if not path.exists():
        return trades
    with open(path, 'r', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            t = {
                'date':    r['date'],
                'action':  r['action'],
                'price':   float(r['price']),
                'shares':  int(float(r['shares'])),
            }
            if r.get('amount'):
                t['amount'] = float(r['amount'])
            if r.get('pnl') and r['pnl'] != '':
                t['pnl'] = float(r['pnl'])
            if r.get('pnl_pct') and r['pnl_pct'] != '':
                t['pnl_pct'] = float(r['pnl_pct'])
            trades.append(t)
    return trades

def load_metrics(path):
    if not path.exists():
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def build_indicator_block(rows, short=5, long=15):
    """构造 indicators 块（含 SMA5 / SMA15 / signals / equity 字段占位）"""
    closes = [float(r['close']) for r in rows]
    n = len(closes)
    sma_short = [None]*n
    sma_long  = [None]*n
    for i in range(n):
        if i+1 >= short:
            sma_short[i] = sum(closes[i+1-short:i+1]) / short
        if i+1 >= long:
            sma_long[i]  = sum(closes[i+1-long:i+1])  / long
    # 信号
    signals = [0]*n
    for i in range(1, n):
        ps, pl = sma_short[i-1], sma_long[i-1]
        cs, cl = sma_short[i],   sma_long[i]
        if None in (ps, pl, cs, cl):
            continue
        prev = ps - pl
        curr = cs - cl
        if prev <= 0 and curr > 0:   signals[i] = 1
        elif prev >= 0 and curr < 0: signals[i] = -1
    return {
        'sma_short': sma_short,
        'sma_long':  sma_long,
        'signals':   signals,
    }

def build_one_stock(dir_name, ts_code, name, exchange, industry, csv_path, trades_path, metrics_path):
    rows = load_csv(csv_path)
    # Tushare 默认返回降序，反转成升序（与原新易盛一致）
    rows = list(reversed(rows))
    ohlc = to_ohlc(rows)
    indicators = build_indicator_block(rows, short=5, long=15)
    trades = load_trades(trades_path)
    metrics = load_metrics(metrics_path)

    # 4 组预设
    presets = {}
    for s, l, label in [(5,15,'MA(5,15)'),(6,28,'MA(6,28)'),(10,30,'MA(10,30)'),(20,60,'MA(20,60)')]:
        # 用新指标简单计算 equity 占位（前端会用 JS 重算）
        ind = build_indicator_block(rows, short=s, long=l)
        presets[label] = {
            'short': s, 'long': l,
            'trades': [],
        }

    return {
        'meta': {
            'ts_code': ts_code,
            'name': name,
            'industry': industry,
            'exchange': exchange,
            'date_range': [rows[0]['trade_date'], rows[-1]['trade_date']],
            'trading_days': len(rows),
            'primary_params': {'short': 5, 'long': 15},
        },
        'ohlc': ohlc,
        'indicators': indicators,
        'trades': trades,
        'metrics': metrics,
        'presets': presets,
    }

# 1) 加载新易盛原版 data.json（取其 ohlc/indicators/presets，但丢弃外层 meta/stocks 避免污染）
# 先从 git HEAD 恢复原版（避免被本脚本之前的运行覆盖过）
import subprocess
subprocess.run(['git', 'show', 'HEAD:backtest-board/data.json'], cwd='D:/dashboard',
               stdout=open('D:/dashboard/backtest-board/_orig_data.json', 'wb'), check=True)
with open(DASH/'_orig_data.json', 'r', encoding='utf-8') as f:
    orig_newyisheng = json.load(f)
os.remove(DASH/'_orig_data.json')

# 1.1) 把原版新易盛 ohlc/indicators 里的日期也确保升序
def ensure_ascending(arr_dict):
    if not arr_dict.get('dates'): return arr_dict
    if arr_dict['dates'][0] > arr_dict['dates'][-1]:
        n = len(arr_dict['dates'])
        for k in arr_dict:
            arr_dict[k] = list(reversed(arr_dict[k]))
    return arr_dict

orig_ohlc_asc = ensure_ascending({k: list(v) for k, v in orig_newyisheng['ohlc'].items()})
orig_ind_asc = ensure_ascending({k: list(v) for k, v in orig_newyisheng['indicators'].items()}) if orig_newyisheng.get('indicators') else {}

# 2) 构建 5 只股票
stocks_data = {
    '300502.SZ': {
        'meta': {
            'ts_code': '300502.SZ',
            'name': '新易盛',
            'industry': orig_newyisheng['meta'].get('industry', '通信设备-光模块'),
            'exchange': orig_newyisheng['meta'].get('exchange', 'SZ'),
            'date_range': [orig_ohlc_asc['dates'][0], orig_ohlc_asc['dates'][-1]],
            'trading_days': len(orig_ohlc_asc['dates']),
            'primary_params': {'short': 5, 'long': 15},
        },
        'ohlc': orig_ohlc_asc,
        'indicators': orig_ind_asc,
        'presets': orig_newyisheng.get('presets', {}),
        'trades': orig_newyisheng.get('trades', []),
    }
}

# 3) 加入 4 只新增股票
mapping = [
    ('中芯国际_688981', '688981.SH', '中芯国际', 'SH', '半导体-晶圆代工'),
    ('德科立_688205', '688205.SH', '德科立', 'SH', '通信设备-光模块'),
    ('腾景科技_688195', '688195.SH', '腾景科技', 'SH', '通信设备-光器件'),
    ('德明利_001309', '001309.SZ', '德明利', 'SZ', '半导体-存储'),
]
for dir_name, ts_code, name, exchange, industry in mapping:
    csv_path = BASE / dir_name / 'stock_data_1year.csv'
    trades_path = BASE / dir_name / 'trade_records.csv'
    metrics_path = BASE / dir_name / 'metrics.json'
    print(f'building {name} from {csv_path.name} ...')
    one = build_one_stock(dir_name, ts_code, name, exchange, industry, csv_path, trades_path, metrics_path)
    stocks_data[ts_code] = one

# 4) 写多标的 data.json
out = {
    'meta': {
        'generated_at': '2026-07-11 19:05',
        'version': 2,
        'stock_count': len(stocks_data),
        'stocks': [
            {
                'ts_code': tc,
                'name': sd.get('meta', {}).get('name', tc) if isinstance(sd.get('meta'), dict) else tc,
                'industry': (sd.get('meta') or {}).get('industry', '—') if isinstance(sd.get('meta'), dict) else '—',
                'exchange': (sd.get('meta') or {}).get('exchange', '—') if isinstance(sd.get('meta'), dict) else '—',
                'date_range': [(sd.get('ohlc') or {}).get('dates', [''])[0] or '', (sd.get('ohlc') or {}).get('dates', ['',''])[-1] or ''],
                'trading_days': len((sd.get('ohlc') or {}).get('dates', [])),
            }
            for tc, sd in stocks_data.items()
        ],
        'presets': [
            {'short': 5,  'long': 15, 'label': 'MA(5,15)'},
            {'short': 6,  'long': 28, 'label': 'MA(6,28)'},
            {'short': 10, 'long': 30, 'label': 'MA(10,30)'},
            {'short': 20, 'long': 60, 'label': 'MA(20,60)'},
        ],
    },
    'stocks': stocks_data,
}

with open(DASH/'data.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))

print('OK:', DASH/'data.json', 'size=', (DASH/'data.json').stat().st_size, 'bytes')
print('stocks:', list(stocks_data.keys()))
