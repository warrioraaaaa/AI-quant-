/* ========================================
   Finance Portfolio - Interactive Scripts
   ======================================== */

// ========== 行情滚动条数据 ==========
const tickerData = [
    { name: '上证指数', code: '000001.SH', price: '3,267.45', change: '+1.23%', up: true },
    { name: '深证成指', code: '399001.SZ', price: '10,892.30', change: '+0.87%', up: true },
    { name: '创业板指', code: '399006.SZ', price: '2,156.78', change: '-0.34%', up: false },
    { name: '沪深300', code: '000300.SH', price: '3,845.60', change: '+0.56%', up: true },
    { name: '科创50', code: '000688.SH', price: '987.32', change: '+1.45%', up: true },
    { name: '贵州茅台', code: '600519.SH', price: '1,680.00', change: '+1.48%', up: true },
    { name: '宁德时代', code: '300750.SZ', price: '215.60', change: '-0.72%', up: false },
    { name: '比亚迪', code: '002594.SZ', price: '268.50', change: '+2.15%', up: true },
    { name: '中国平安', code: '601318.SH', price: '52.80', change: '+0.38%', up: true },
    { name: '招商银行', code: '600036.SH', price: '38.45', change: '-0.26%', up: false },
    { name: '隆基绿能', code: '601012.SH', price: '25.30', change: '+3.42%', up: true },
    { name: '中芯国际', code: '688981.SH', price: '95.20', change: '+1.86%', up: true },
    { name: '恒生指数', code: 'HSI', price: '18,234.50', change: '+0.92%', up: true },
    { name: '纳斯达克', code: 'IXIC', price: '18,567.20', change: '+0.45%', up: true },
    { name: '标普500', code: 'SPX', price: '5,890.15', change: '-0.12%', up: false },
];

function initTicker() {
    const track = document.getElementById('tickerTrack');
    const items = [...tickerData, ...tickerData]; // 复制一份实现无缝循环
    track.innerHTML = items.map(item => `
        <span class="ticker-item">
            <span class="tk-name">${item.name}</span>
            <span>${item.price}</span>
            <span class="${item.up ? 'tk-up' : 'tk-down'}">${item.change}</span>
        </span>
    `).join('');
}

// ========== 导航栏滚动效果 ==========
function initNavbar() {
    const navbar = document.getElementById('navbar');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.style.background = 'rgba(10, 14, 26, 0.95)';
            navbar.style.boxShadow = '0 1px 20px rgba(0,0,0,0.3)';
        } else {
            navbar.style.background = 'rgba(10, 14, 26, 0.85)';
            navbar.style.boxShadow = 'none';
        }
    });
}

// ========== 移动端菜单 ==========
function initMobileMenu() {
    const toggle = document.getElementById('navToggle');
    const links = document.querySelector('.nav-links');
    toggle.addEventListener('click', () => {
        links.classList.toggle('mobile-open');
        const spans = toggle.querySelectorAll('span');
        spans[0].style.transform = links.classList.contains('mobile-open') ? 'rotate(45deg) translate(5px,5px)' : '';
        spans[1].style.opacity = links.classList.contains('mobile-open') ? '0' : '1';
        spans[2].style.transform = links.classList.contains('mobile-open') ? 'rotate(-45deg) translate(5px,-5px)' : '';
    });
}

// ========== 数字滚动动画 ==========
function animateNumbers() {
    const numbers = document.querySelectorAll('.stat-value');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const el = entry.target;
                const target = parseInt(el.dataset.target);
                let current = 0;
                const step = target / 60;
                const timer = setInterval(() => {
                    current += step;
                    if (current >= target) {
                        current = target;
                        clearInterval(timer);
                    }
                    el.textContent = Math.floor(current).toLocaleString();
                }, 20);
                observer.unobserve(el);
            }
        });
    }, { threshold: 0.5 });
    numbers.forEach(n => observer.observe(n));
}

// ========== 技能条动画 ==========
function animateSkills() {
    const skills = document.querySelectorAll('.skill-fill');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.width = entry.target.dataset.width;
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.3 });
    skills.forEach(s => observer.observe(s));
}

// ========== Hero K 线图装饰 ==========
function drawHeroChart() {
    const container = document.getElementById('heroChart');
    if (!container) return;
    const svg = `
        <svg viewBox="0 0 600 400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;">
            ${generateCandles(30, 600, 400)}
        </svg>
    `;
    container.innerHTML = svg;
}

function generateCandles(count, w, h) {
    let html = '';
    const candleW = w / count * 0.6;
    const gap = w / count;
    let price = h / 2;
    for (let i = 0; i < count; i++) {
        const open = price;
        const volatility = 30;
        const change = (Math.random() - 0.45) * volatility;
        const close = open + change;
        const high = Math.max(open, close) + Math.random() * 15;
        const low = Math.min(open, close) - Math.random() * 15;
        const x = i * gap + gap * 0.2;
        const isUp = close >= open;
        const color = isUp ? '#ef4444' : '#22c55e';
        html += `<line x1="${x + candleW/2}" y1="${h - high}" x2="${x + candleW/2}" y2="${h - low}" stroke="${color}" stroke-width="1"/>`;
        html += `<rect x="${x}" y="${h - Math.max(open, close)}" width="${candleW}" height="${Math.abs(close - open) || 1}" fill="${color}"/>`;
        price = close;
        if (price < 50) price = 50;
        if (price > h - 50) price = h - 50;
    }
    return html;
}

// ========== 交互式行情展示 ==========
const stocks = [
    {
        name: '贵州茅台', code: '600519.SH', price: 1680.00, change: 24.50, pct: 1.48,
        open: 1658.00, high: 1695.00, low: 1652.00, close: 1680.00, vol: '2.35万手', amount: '39.48亿', pe: 28.5, pb: 9.8,
    },
    {
        name: '宁德时代', code: '300750.SZ', price: 215.60, change: -1.56, pct: -0.72,
        open: 217.50, high: 219.80, low: 214.00, close: 215.60, vol: '15.6万手', amount: '33.68亿', pe: 35.2, pb: 4.5,
    },
    {
        name: '比亚迪', code: '002594.SZ', price: 268.50, change: 5.65, pct: 2.15,
        open: 263.20, high: 270.80, low: 262.50, close: 268.50, vol: '8.9万手', amount: '23.89亿', pe: 22.8, pb: 3.2,
    },
    {
        name: '中国平安', code: '601318.SH', price: 52.80, change: 0.20, pct: 0.38,
        open: 52.60, high: 53.15, low: 52.30, close: 52.80, vol: '32.1万手', amount: '16.95亿', pe: 8.5, pb: 0.95,
    },
    {
        name: '招商银行', code: '600036.SH', price: 38.45, change: -0.10, pct: -0.26,
        open: 38.55, high: 38.70, low: 38.20, close: 38.45, vol: '28.5万手', amount: '10.96亿', pe: 6.2, pb: 0.88,
    },
    {
        name: '隆基绿能', code: '601012.SH', price: 25.30, change: 0.84, pct: 3.42,
        open: 24.50, high: 25.68, low: 24.35, close: 25.30, vol: '55.2万手', amount: '13.97亿', pe: 18.5, pb: 2.1,
    },
];

let currentStockIndex = 0;

function initMarketDemo() {
    const watchlist = document.getElementById('watchlist');
    watchlist.innerHTML = stocks.map((s, i) => `
        <li class="watchlist-item ${i === 0 ? 'active' : ''}" data-index="${i}">
            <span class="wl-name">${s.name}</span>
            <span class="wl-price ${s.change >= 0 ? 'wl-up' : 'wl-down'}">
                ${s.price.toFixed(2)}
            </span>
        </li>
    `).join('');

    watchlist.querySelectorAll('.watchlist-item').forEach(item => {
        item.addEventListener('click', () => {
            const idx = parseInt(item.dataset.index);
            switchStock(idx);
        });
    });

    updateStockDisplay(0);
    drawKlineChart(0);
}

function switchStock(index) {
    currentStockIndex = index;
    document.querySelectorAll('.watchlist-item').forEach((el, i) => {
        el.classList.toggle('active', i === index);
    });
    updateStockDisplay(index);
    drawKlineChart(index);
}

function updateStockDisplay(index) {
    const s = stocks[index];
    const isUp = s.change >= 0;
    document.getElementById('stockName').textContent = s.name;
    document.getElementById('stockCode').textContent = s.code;
    const priceEl = document.getElementById('stockPrice');
    priceEl.textContent = s.price.toFixed(2);
    priceEl.style.color = isUp ? 'var(--accent-red)' : 'var(--accent-green)';

    const changeEl = document.getElementById('stockChange');
    changeEl.textContent = `${isUp ? '+' : ''}${s.change.toFixed(2)} (${isUp ? '+' : ''}${s.pct.toFixed(2)}%)`;
    changeEl.style.color = isUp ? 'var(--accent-red)' : 'var(--accent-green)';

    const statsHtml = `
        <div class="ms-item"><span class="ms-label">今开</span><span class="ms-value">${s.open.toFixed(2)}</span></div>
        <div class="ms-item"><span class="ms-label">最高</span><span class="ms-value" style="color:var(--accent-red)">${s.high.toFixed(2)}</span></div>
        <div class="ms-item"><span class="ms-label">最低</span><span class="ms-value" style="color:var(--accent-green)">${s.low.toFixed(2)}</span></div>
        <div class="ms-item"><span class="ms-label">成交量</span><span class="ms-value">${s.vol}</span></div>
        <div class="ms-item"><span class="ms-label">成交额</span><span class="ms-value">${s.amount}</span></div>
        <div class="ms-item"><span class="ms-label">PE</span><span class="ms-value">${s.pe.toFixed(1)}</span></div>
        <div class="ms-item"><span class="ms-label">PB</span><span class="ms-value">${s.pb.toFixed(2)}</span></div>
        <div class="ms-item"><span class="ms-label">昨收</span><span class="ms-value">${(s.price - s.change).toFixed(2)}</span></div>
        <div class="ms-item"><span class="ms-label">涨跌</span><span class="ms-value" style="color:${isUp ? 'var(--accent-red)' : 'var(--accent-green)'}">${isUp ? '+' : ''}${s.change.toFixed(2)}</span></div>
    `;
    document.getElementById('marketStats').innerHTML = statsHtml;
}

// ========== K 线图绘制 ==========
function drawKlineChart(index) {
    const canvas = document.getElementById('klineChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    ctx.scale(dpr, dpr);

    const W = rect.width;
    const H = rect.height;
    const padding = { top: 20, right: 50, bottom: 30, left: 10 };
    const chartW = W - padding.left - padding.right;
    const chartH = H - padding.top - padding.bottom;

    // 生成模拟 K 线数据
    const candleCount = 40;
    const candles = [];
    let basePrice = stocks[index].price;
    let lastClose = basePrice * 0.85;
    for (let i = 0; i < candleCount; i++) {
        const open = lastClose;
        const trend = (i / candleCount) * (basePrice - basePrice * 0.85);
        const noise = (Math.random() - 0.5) * basePrice * 0.03;
        const close = basePrice * 0.85 + trend + noise;
        const high = Math.max(open, close) + Math.random() * basePrice * 0.015;
        const low = Math.min(open, close) - Math.random() * basePrice * 0.015;
        candles.push({ open, close, high, low });
        lastClose = close;
    }
    // 最后一个 candle 接近当前价格
    candles[candleCount - 1].close = basePrice;

    // 计算价格范围
    let minP = Infinity, maxP = -Infinity;
    candles.forEach(c => {
        minP = Math.min(minP, c.low);
        maxP = Math.max(maxP, c.high);
    });
    const range = maxP - minP;
    minP -= range * 0.05;
    maxP += range * 0.05;

    // 清空
    ctx.clearRect(0, 0, W, H);

    // 网格线
    ctx.strokeStyle = 'rgba(255,255,255,0.05)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
        const y = padding.top + (chartH / 4) * i;
        ctx.beginPath();
        ctx.moveTo(padding.left, y);
        ctx.lineTo(W - padding.right, y);
        ctx.stroke();

        // Y 轴标签
        const price = maxP - ((maxP - minP) / 4) * i;
        ctx.fillStyle = '#6b7280';
        ctx.font = '11px JetBrains Mono, monospace';
        ctx.textAlign = 'left';
        ctx.fillText(price.toFixed(2), W - padding.right + 6, y + 4);
    }

    // 绘制 K 线
    const candleW = chartW / candleCount * 0.65;
    const gap = chartW / candleCount;
    candles.forEach((c, i) => {
        const x = padding.left + i * gap + gap * 0.175;
        const isUp = c.close >= c.open;
        const color = isUp ? '#ef4444' : '#22c55e';

        const yOpen = padding.top + chartH * (1 - (c.open - minP) / (maxP - minP));
        const yClose = padding.top + chartH * (1 - (c.close - minP) / (maxP - minP));
        const yHigh = padding.top + chartH * (1 - (c.high - minP) / (maxP - minP));
        const yLow = padding.top + chartH * (1 - (c.low - minP) / (maxP - minP));

        // 影线
        ctx.strokeStyle = color;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(x + candleW / 2, yHigh);
        ctx.lineTo(x + candleW / 2, yLow);
        ctx.stroke();

        // 实体
        ctx.fillStyle = color;
        const bodyTop = Math.min(yOpen, yClose);
        const bodyH = Math.max(Math.abs(yClose - yOpen), 1);
        ctx.fillRect(x, bodyTop, candleW, bodyH);
    });

    // 均线 (MA5)
    ctx.strokeStyle = 'rgba(245, 158, 11, 0.6)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    for (let i = 4; i < candles.length; i++) {
        let sum = 0;
        for (let j = i - 4; j <= i; j++) sum += candles[j].close;
        const ma = sum / 5;
        const x = padding.left + i * gap + gap * 0.5;
        const y = padding.top + chartH * (1 - (ma - minP) / (maxP - minP));
        if (i === 4) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // 图例
    ctx.fillStyle = '#9ca3af';
    ctx.font = '11px JetBrains Mono, monospace';
    ctx.textAlign = 'left';
    ctx.fillText('MA5', padding.left + 4, padding.top - 6);

    // X 轴日期标签
    ctx.fillStyle = '#6b7280';
    ctx.font = '10px JetBrains Mono, monospace';
    const dates = ['6/15', '6/22', '6/29', '7/4'];
    dates.forEach((d, i) => {
        const x = padding.left + (chartW / (dates.length - 1)) * i;
        ctx.textAlign = 'center';
        ctx.fillText(d, x, H - 10);
    });
}

// ========== 时间周期切换 ==========
function initChartControls() {
    document.querySelectorAll('.chart-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.chart-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            drawKlineChart(currentStockIndex);
        });
    });
}

// ========== 滚动淡入动画 ==========
function initScrollAnimations() {
    const elements = document.querySelectorAll('.section-header, .about-grid, .skill-category, .project-card, .market-demo, .contact-wrap');
    elements.forEach(el => el.classList.add('fade-in'));

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1 });

    elements.forEach(el => observer.observe(el));
}

// ========== Toast 提示 ==========
function showToast() {
    const toast = document.getElementById('toast');
    toast.classList.add('show');
    setTimeout(() => toast.classList.remove('show'), 3000);
}

// ========== 窗口缩放重绘图表 ==========
window.addEventListener('resize', () => {
    if (currentStockIndex !== undefined) {
        drawKlineChart(currentStockIndex);
    }
});

// ========== 初始化 ==========
document.addEventListener('DOMContentLoaded', () => {
    initTicker();
    initNavbar();
    initMobileMenu();
    animateNumbers();
    animateSkills();
    drawHeroChart();
    initMarketDemo();
    initChartControls();
    initScrollAnimations();
});
