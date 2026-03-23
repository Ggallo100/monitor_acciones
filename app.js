let currentChart = null;
let currentChartSymbol = null;
let currentChartPeriod = '1d';

document.addEventListener('DOMContentLoaded', () => {
    loadPortfolio();
    
    // Configurar Modales
    const addModal = document.getElementById('add-modal');
    document.getElementById('add-stock-btn').addEventListener('click', () => {
        addModal.classList.remove('hidden');
    });
    
    document.getElementById('close-modal-btn').addEventListener('click', () => {
        addModal.classList.add('hidden');
        document.getElementById('add-form').reset();
    });

    // Enviar formulario
    document.getElementById('add-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const symbol = document.getElementById('symbol-input').value.trim().toUpperCase();
        const price = parseFloat(document.getElementById('price-input').value);
        const qty = parseFloat(document.getElementById('qty-input').value);
        
        const btn = e.target.querySelector('button[type="submit"]');
        btn.textContent = "Guardando...";
        btn.disabled = true;

        await fetch('/api/portfolio/', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({symbol, purchase_price: price, quantity: qty})
        });
        
        btn.textContent = "Guardar";
        btn.disabled = false;

        addModal.classList.add('hidden');
        document.getElementById('add-form').reset();
        loadPortfolio();
    });

    // Botón refrescar análisis
    document.getElementById('refresh-analysis-btn').addEventListener('click', async () => {
        const btn = document.getElementById('refresh-analysis-btn');
        btn.textContent = "Procesando...";
        btn.disabled = true;
        await loadAnalysis();
        btn.textContent = "Ejecutar Estrategia";
        btn.disabled = false;
    });

    // Gráficos Modales
    document.getElementById('close-chart-btn').addEventListener('click', () => {
        document.getElementById('chart-modal').classList.add('hidden');
        if (currentChart) {
            currentChart.destroy();
            currentChart = null;
        }
    });

    const periodBtns = document.querySelectorAll('.period-btn');
    periodBtns.forEach(btn => {
        btn.addEventListener('click', async (e) => {
            periodBtns.forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            currentChartPeriod = e.target.dataset.period;
            await loadChart(currentChartSymbol, currentChartPeriod);
        });
    });

    // Escáner Predictivo
    document.getElementById('run-scanner-btn').addEventListener('click', async () => {
        const btn = document.getElementById('run-scanner-btn');
        btn.textContent = "Escaneando Wall Street...";
        btn.disabled = true;
        
        const grid = document.getElementById('scanner-grid');
        grid.classList.remove('hidden');
        grid.innerHTML = '<p style="color:var(--text-secondary); width: 100%;">Analizando volatilidad ATR y momentum de mega caps tecnológicas. Esto tomará varios segundos...</p>';
        
        try {
            const res = await fetch('/api/market/scan');
            const results = await res.json();
            
            grid.innerHTML = '';
            if(results.length === 0) {
                grid.innerHTML = '<p style="color:var(--text-secondary); width: 100%;">No se han detectado oportunidades de +3.3% con volatilidad justificada en este momento.</p>';
            } else {
                results.forEach(res => {
                    const card = document.createElement('div');
                    card.className = `card signal-BUY`;
                    card.innerHTML = `
                        <div class="symbol">
                            <span>${res.symbol}</span>
                            <span class="price" style="font-size:1.1rem; color:var(--buy-color);">Target $${res.target_price}</span>
                        </div>
                        <div class="signal-text BUY">SUGERENCIA DE COMPRA (+3.3%)</div>
                        <div class="reason">${res.reason}</div>
                        <div class="metric">
                            <span>Precio Actual</span>
                            <span class="val">$${res.current_price.toFixed(2)}</span>
                        </div>
                        <div class="metric">
                            <span>Volatilidad ATR</span>
                            <span class="val">${res.atr_volatility}%</span>
                        </div>
                    `;
                    grid.appendChild(card);
                });
            }
        } catch(e) {
            grid.innerHTML = '<p style="color:var(--sell-color); width: 100%;">Error conectando al motor de I.A.</p>';
        }
        
        btn.textContent = "Buscar 5 Oportunidades (+3.3% en 48h)";
        btn.disabled = false;
    });
});

async function loadPortfolio() {
    const res = await fetch('/api/portfolio/');
    const items = await res.json();
    const tbody = document.getElementById('portfolio-body');
    tbody.innerHTML = '';
    
    items.forEach(item => {
        const tr = document.createElement('tr');
        const investedAmount = item.purchase_price * item.quantity;
        tr.innerHTML = `
            <td><strong>${item.symbol}</strong></td>
            <td>$${item.purchase_price.toFixed(2)}</td>
            <td>${item.quantity}</td>
            <td>$${investedAmount.toFixed(2)}</td>
            <td style="display: flex; gap: 8px;">
                <button class="btn secondary" onclick="openChart('${item.symbol}')" style="padding: 0.4rem 0.8rem;">Gráfico</button>
                <button class="btn danger" onclick="deleteStock(${item.id})">Eliminar</button>
            </td>
        `;
        tbody.appendChild(tr);
    });

    if (items.length > 0) {
        loadAnalysis(); 
        loadNews(items.map(i => i.symbol));
    } else {
        document.getElementById('analysis-grid').innerHTML = '<p style="color:var(--text-secondary); width: 100%;">Añade acciones a tu portafolio para recibir análisis.</p>';
        loadNews([]); // Cargar mercado general
    }
}

async function deleteStock(id) {
    await fetch(`/api/portfolio/${id}`, { method: 'DELETE' });
    loadPortfolio();
}

async function loadAnalysis() {
    const grid = document.getElementById('analysis-grid');
    grid.innerHTML = '<p style="color:var(--text-secondary); width: 100%;">Obteniendo datos cortos en tiempo real de Yahoo Finance y aplicando algoritmos (RSI, MACD, EMA)...</p>';
    
    try {
        const res = await fetch('/api/portfolio/analyze');
        const results = await res.json();
        
        grid.innerHTML = '';
        if(results.length === 0) {
            grid.innerHTML = '<p style="color:var(--text-secondary); width: 100%;">No se encontró información o faltan datos.</p>';
            return;
        }

        results.forEach(res => {
            const card = document.createElement('div');
            card.className = `card signal-${res.signal}`;
            
            card.innerHTML = `
                <div class="symbol">
                    <span>${res.symbol}</span>
                    <span class="price">$${res.current_price.toFixed(2)}</span>
                </div>
                <div class="signal-text ${res.signal}">${res.signal}</div>
                <div class="reason">${res.reason}</div>
                <div class="metric">
                    <span>RSI (14)</span>
                    <span class="val">${res.rsi !== null ? res.rsi : 'N/A'}</span>
                </div>
                <small style="color: var(--text-secondary); display: block; text-align: right; margin-top: 10px; font-size: 0.75rem;">Últ. dato: ${res.timestamp}</small>
            `;
            grid.appendChild(card);
        });
    } catch(err) {
        grid.innerHTML = '<p style="color:var(--sell-color); width: 100%;">Error al conectar con el servidor.</p>';
    }
}

async function openChart(symbol) {
    currentChartSymbol = symbol;
    currentChartPeriod = '1d';
    
    // Reset buttons
    document.querySelectorAll('.period-btn').forEach(b => b.classList.remove('active'));
    document.querySelector('.period-btn[data-period="1d"]').classList.add('active');

    document.getElementById('chart-title').textContent = `Gráfico Histórico: ${symbol}`;
    document.getElementById('chart-modal').classList.remove('hidden');
    
    await loadChart(symbol, '1d');
}

async function loadChart(symbol, period) {
    if (currentChart) {
        currentChart.destroy();
    }
    
    const ctx = document.getElementById('stockChart').getContext('2d');
    
    try {
        const res = await fetch(`/api/market/history/${symbol}?period=${period}`);
        const data = await res.json();
        
        if (data.error) {
            alert(data.error);
            return;
        }

        currentChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.dates,
                datasets: [{
                    label: `Precio de Cierre (${symbol}) - USD`,
                    data: data.prices,
                    borderColor: '#58a6ff',
                    backgroundColor: 'rgba(88, 166, 255, 0.1)',
                    borderWidth: 2,
                    pointRadius: period === '1d' ? 0 : 2, // hide points on intraday to make it cleaner
                    fill: true,
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false,
                },
                plugins: {
                    legend: { labels: { color: '#f0f6fc' } },
                    tooltip: { backgroundColor: 'rgba(22, 27, 34, 0.9)', titleColor: '#fff', bodyColor: '#fff' }
                },
                scales: {
                    x: { ticks: { color: '#8b949e', maxTicksLimit: 10 }, grid: { color: '#30363d' } },
                    y: { ticks: { color: '#8b949e' }, grid: { color: '#30363d' } }
                }
            }
        });
    } catch(err) {
        console.error(err);
        alert("Error cargando el gráfico");
    }
}

async function loadNews(symbols) {
    const container = document.getElementById('news-container');
    container.innerHTML = '<p style="color:var(--text-secondary);">Recopilando principales noticias financieras...</p>';
    
    try {
        let allNews = [];
        if(symbols.length === 0){
            const res = await fetch('/api/market/news');
            const data = await res.json();
            allNews = allNews.concat(data);
        } else {
            for(const sym of symbols) {
                const res = await fetch(`/api/market/news?symbol=${sym}`);
                const data = await res.json();
                if(data && !data.error) allNews = allNews.concat(data);
            }
        }
        
        // Remove duplicates mapped by title
        const uniqueNews = [];
        const seen = new Set();
        allNews.forEach(n => {
            if(!seen.has(n.title)) {
                seen.add(n.title);
                uniqueNews.push(n);
            }
        });
        
        container.innerHTML = '';
        if(uniqueNews.length === 0) {
            container.innerHTML = '<p style="color:var(--text-secondary);">No hay noticias relevantes recientes.</p>';
            return;
        }

        uniqueNews.sort((a,b) => new Date(b.providerPublishTime) - new Date(a.providerPublishTime)).slice(0, 10).forEach(n => {
            const date = new Date(n.providerPublishTime).toLocaleString();
            container.innerHTML += `
                <div class="news-card" style="background:var(--surface-color); padding: 1.5rem; border-radius:8px; border:1px solid var(--border-color); box-shadow: 0 4px 6px rgba(0,0,0,0.1); transition: transform 0.2s;">
                    <a href="${n.link}" target="_blank" style="color:var(--primary-color); text-decoration:none; font-weight:bold; font-size:1.15rem; display:block; margin-bottom: 0.5rem;" onmouseover="this.style.textDecoration='underline'" onmouseout="this.style.textDecoration='none'">${n.title}</a>
                    <p style="color:var(--text-secondary); font-size:0.9rem; margin-top:0.5rem;"><strong>${n.publisher}</strong> • ${date}</p>
                </div>
            `;
        });
        
    } catch(e) {
        container.innerHTML = '<p style="color:var(--sell-color);">Error cargando módulo de noticias.</p>';
    }
}

window.deleteStock = deleteStock;
window.openChart = openChart;

// Registrar Service Worker para PWA
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/static/sw.js').then(registration => {
      console.log('SW registered: ', registration.scope);
    }).catch(registrationError => {
      console.log('SW registration failed: ', registrationError);
    });
  });
}
