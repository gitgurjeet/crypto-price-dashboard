const DEMO_USER = "gurjeet";
const DEMO_PASSWORD = "crypto123";

const money = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2,
});

const compactMoney = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    notation: "compact",
    maximumFractionDigits: 2,
});

function enablePanelTilt() {
    document.querySelectorAll(".card, .chart-box, .workspace-card").forEach((panel) => {
        panel.addEventListener("pointermove", (event) => {
            const rect = panel.getBoundingClientRect();
            const x = ((event.clientX - rect.left) / rect.width - 0.5) * 10;
            const y = ((event.clientY - rect.top) / rect.height - 0.5) * -10;
            panel.style.setProperty("--tilt-x", `${y}deg`);
            panel.style.setProperty("--tilt-y", `${x}deg`);
            panel.style.setProperty("--spot-x", `${event.clientX - rect.left}px`);
            panel.style.setProperty("--spot-y", `${event.clientY - rect.top}px`);
        });
        panel.addEventListener("pointerleave", () => {
            panel.style.setProperty("--tilt-x", "0deg");
            panel.style.setProperty("--tilt-y", "0deg");
        });
    });
}

function initLogin() {
    const loginPanel = document.getElementById("loginPanel");
    const appShell = document.getElementById("appShell");
    const form = document.getElementById("loginForm");
    const message = document.getElementById("loginMessage");
    const logoutButton = document.getElementById("logoutButton");

    if (!loginPanel || !appShell || !form) return;

    const unlock = () => {
        loginPanel.classList.add("is-hidden");
        appShell.classList.remove("is-locked");
        localStorage.setItem("cryptoPulseLoggedIn", "yes");
    };

    if (localStorage.getItem("cryptoPulseLoggedIn") === "yes") unlock();

    form.addEventListener("submit", (event) => {
        event.preventDefault();
        const username = document.getElementById("username").value.trim();
        const password = document.getElementById("password").value.trim();
        if (username === DEMO_USER && password === DEMO_PASSWORD) {
            unlock();
            return;
        }
        message.textContent = "Wrong username or password. Try gurjeet / crypto123.";
    });

    logoutButton?.addEventListener("click", () => {
        localStorage.removeItem("cryptoPulseLoggedIn");
        loginPanel.classList.remove("is-hidden");
        appShell.classList.add("is-locked");
    });
}

function portfolioStorageKey() {
    return "cryptoPulsePortfolio";
}

function getPortfolio() {
    try {
        return JSON.parse(localStorage.getItem(portfolioStorageKey())) || [];
    } catch {
        return [];
    }
}

function savePortfolio(items) {
    localStorage.setItem(portfolioStorageKey(), JSON.stringify(items));
}

function initPortfolio() {
    const form = document.getElementById("portfolioForm");
    const list = document.getElementById("portfolioList");
    const valueNode = document.getElementById("portfolioValue");
    const coins = window.dashboardCoins || [];

    if (!form || !list || !valueNode || coins.length === 0) return;

    const render = () => {
        const holdings = getPortfolio();
        let total = 0;
        list.innerHTML = "";

        holdings.forEach((holding, index) => {
            const coin = coins.find((item) => item.id === holding.id);
            if (!coin) return;
            const value = holding.amount * coin.price;
            total += value;
            const row = document.createElement("div");
            row.className = "portfolio-row";
            row.innerHTML = `
                <div>
                    <strong>${coin.symbol}</strong>
                    <span>${holding.amount} coins</span>
                </div>
                <div>
                    <strong>${money.format(value)}</strong>
                    <button type="button" data-remove="${index}">Remove</button>
                </div>
            `;
            list.appendChild(row);
        });

        if (holdings.length === 0) {
            list.innerHTML = '<p class="empty-state">Add holdings to build your own portfolio watchlist.</p>';
        }

        valueNode.textContent = money.format(total);
    };

    form.addEventListener("submit", (event) => {
        event.preventDefault();
        const id = document.getElementById("portfolioCoin").value;
        const amount = Number(document.getElementById("portfolioAmount").value);
        if (!id || !amount || amount <= 0) return;

        const holdings = getPortfolio();
        const existing = holdings.find((item) => item.id === id);
        if (existing) {
            existing.amount = Number((existing.amount + amount).toFixed(8));
        } else {
            holdings.push({ id, amount });
        }
        savePortfolio(holdings);
        form.reset();
        render();
    });

    list.addEventListener("click", (event) => {
        const button = event.target.closest("[data-remove]");
        if (!button) return;
        const holdings = getPortfolio();
        holdings.splice(Number(button.dataset.remove), 1);
        savePortfolio(holdings);
        render();
    });

    render();
}

function initNotifier() {
    const form = document.getElementById("notifyForm");
    const message = document.getElementById("notifyMessage");
    const coins = window.dashboardCoins || [];
    if (!form || !message) return;

    form.addEventListener("submit", (event) => {
        event.preventDefault();
        const email = document.getElementById("notifyEmail").value.trim();
        const coinId = document.getElementById("notifyCoin").value;
        const coin = coins.find((item) => item.id === coinId);
        if (!email || !coin) return;

        const subject = encodeURIComponent(`CryptoPulse forecast alert for ${coin.name}`);
        const body = encodeURIComponent(
            `Hi,\n\nPlease notify me about the 7-day forecast for ${coin.name} (${coin.symbol}).\nCurrent price: ${money.format(coin.price)}\n24h change: ${coin.change.toFixed(2)}%\n\nThis alert was created from my CryptoPulse portfolio workspace.`
        );
        localStorage.setItem("cryptoPulseAlertEmail", email);
        message.textContent = `Alert draft ready for ${email}. Your mail app will open now.`;
        window.location.href = `mailto:${email}?subject=${subject}&body=${body}`;
    });
}

function chartDefaults() {
    if (!window.Chart) return;
    Chart.defaults.color = "#aeb7c8";
    Chart.defaults.borderColor = "rgba(255,255,255,0.08)";
    Chart.defaults.font.family = "'Segoe UI', Arial, sans-serif";
}

function makeGradient(ctx, area, top, bottom) {
    const gradient = ctx.createLinearGradient(0, area.top, 0, area.bottom);
    gradient.addColorStop(0, top);
    gradient.addColorStop(1, bottom);
    return gradient;
}

function initDashboardCharts() {
    const coins = window.dashboardCoins || [];
    if (!window.Chart || coins.length === 0) return;

    const marketCanvas = document.getElementById("marketCapChart");
    const changeCanvas = document.getElementById("changeChart");

    if (marketCanvas) {
        new Chart(marketCanvas, {
            type: "bar",
            data: {
                labels: coins.map((coin) => coin.symbol),
                datasets: [{
                    label: "Market Cap",
                    data: coins.map((coin) => coin.marketCap),
                    borderWidth: 1,
                    borderColor: "rgba(0, 242, 254, 0.85)",
                    borderRadius: 8,
                    backgroundColor(context) {
                        const { chart } = context;
                        const { ctx, chartArea } = chart;
                        if (!chartArea) return "rgba(79,172,254,0.65)";
                        return makeGradient(ctx, chartArea, "rgba(0,242,254,0.92)", "rgba(46,204,113,0.28)");
                    },
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: { duration: 1600, easing: "easeOutQuart" },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: { label: (item) => compactMoney.format(item.raw) },
                    },
                },
                scales: {
                    y: { ticks: { callback: (value) => compactMoney.format(value) } },
                },
            },
        });
    }

    if (changeCanvas) {
        new Chart(changeCanvas, {
            type: "line",
            data: {
                labels: coins.map((coin) => coin.symbol),
                datasets: [{
                    label: "24h Change %",
                    data: coins.map((coin) => coin.change),
                    tension: 0.42,
                    borderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 8,
                    borderColor: "#00f2fe",
                    pointBackgroundColor: coins.map((coin) => coin.change >= 0 ? "#2ecc71" : "#e74c3c"),
                    fill: true,
                    backgroundColor: "rgba(79,172,254,0.12)",
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: { duration: 1800, easing: "easeInOutQuart" },
                interaction: { mode: "index", intersect: false },
                plugins: { legend: { display: false } },
                scales: {
                    y: { ticks: { callback: (value) => `${value}%` } },
                },
            },
        });
    }
}

async function readJson(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error(`Missing ${path}`);
    return response.json();
}

function fallbackTrend(seedPrice) {
    const labels = ["D-6", "D-5", "D-4", "D-3", "D-2", "D-1", "Today"];
    const prices = labels.map((_, index) => seedPrice * (0.97 + index * 0.008 + Math.sin(index) * 0.006));
    return { labels, prices };
}

function fallbackForecast(seedPrice, change) {
    const labels = ["Day 1", "Day 2", "Day 3", "Day 4", "Day 5", "Day 6", "Day 7"];
    const daily = Math.max(Math.min(change / 100 / 7, 0.035), -0.035);
    const forecast = labels.map((_, index) => seedPrice * (1 + daily * (index + 1)));
    return {
        labels,
        forecast,
        lower: forecast.map((value) => value * 0.97),
        upper: forecast.map((value) => value * 1.03),
    };
}

async function initCoinCharts() {
    const coin = window.coinSnapshot;
    if (!window.Chart || !coin) return;

    const trendCanvas = document.getElementById("coinTrendChart");
    const forecastCanvas = document.getElementById("coinForecastChart");
    const basePath = "../charts";

    if (trendCanvas) {
        let trend;
        try {
            trend = await readJson(`${basePath}/trend_${coin.id}.json`);
        } catch {
            trend = fallbackTrend(coin.price);
        }
        new Chart(trendCanvas, {
            type: "line",
            data: {
                labels: trend.labels,
                datasets: [{
                    label: `${coin.symbol} historical price`,
                    data: trend.prices,
                    tension: 0.42,
                    borderColor: "#4facfe",
                    borderWidth: 3,
                    pointRadius: 0,
                    pointHoverRadius: 6,
                    fill: true,
                    backgroundColor: "rgba(79,172,254,0.15)",
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: { duration: 2200, easing: "easeInOutQuart" },
                plugins: { legend: { display: false } },
                scales: { y: { ticks: { callback: (value) => compactMoney.format(value) } } },
            },
        });
    }

    if (forecastCanvas) {
        let forecast;
        try {
            forecast = await readJson(`${basePath}/forecast_${coin.id}.json`);
        } catch {
            forecast = fallbackForecast(coin.price, coin.change);
        }
        new Chart(forecastCanvas, {
            type: "line",
            data: {
                labels: forecast.labels,
                datasets: [
                    {
                        label: "Upper range",
                        data: forecast.upper,
                        borderColor: "rgba(243,156,18,0)",
                        pointRadius: 0,
                    },
                    {
                        label: "Forecast price",
                        data: forecast.forecast,
                        tension: 0.38,
                        borderColor: "#f39c12",
                        borderDash: [8, 6],
                        borderWidth: 3,
                        pointRadius: 4,
                        pointHoverRadius: 7,
                        fill: "-1",
                        backgroundColor: "rgba(243,156,18,0.14)",
                    },
                    {
                        label: "Lower range",
                        data: forecast.lower,
                        borderColor: "rgba(243,156,18,0)",
                        pointRadius: 0,
                    },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: { duration: 2400, easing: "easeOutQuart" },
                interaction: { mode: "index", intersect: false },
                scales: { y: { ticks: { callback: (value) => compactMoney.format(value) } } },
            },
        });
    }
}

document.addEventListener("DOMContentLoaded", () => {
    enablePanelTilt();
    initLogin();
    initPortfolio();
    initNotifier();
    chartDefaults();
    initDashboardCharts();
    initCoinCharts();
    initSearchAndCurrency();
    initBuyCalculator();
    initDcaCalculator();
});



function initSearchAndCurrency() {
    const searchInput = document.getElementById("coinSearch");
    const toggleBtn = document.getElementById("currencyToggle");
    const cards = document.querySelectorAll(".card[data-name]");

    if (searchInput) {
        searchInput.addEventListener("input", () => {
            const q = searchInput.value.toLowerCase();
            cards.forEach((card) => {
                const match = card.dataset.name.includes(q) || card.dataset.symbol.includes(q);
                card.closest(".card-link").style.display = match ? "block" : "none";
            });
        });
    }

    if (toggleBtn) {
        toggleBtn.addEventListener("click", () => {
            const showingUSD = toggleBtn.dataset.currency === "usd";
            cards.forEach((card) => {
                const priceEl = card.querySelector(".price-display");
                if (showingUSD) {
                    const inr = parseFloat(card.dataset.priceInr);
                    priceEl.textContent = "₹" + inr.toLocaleString("en-IN", { maximumFractionDigits: 2 });
                } else {
                    const usd = parseFloat(card.dataset.priceUsd);
                    priceEl.textContent = "$" + usd.toLocaleString("en-US", { maximumFractionDigits: 2 });
                }
            });
            toggleBtn.dataset.currency = showingUSD ? "inr" : "usd";
            toggleBtn.textContent = showingUSD ? "Show in $ USD" : "Show in ₹ INR";
        });
    }
}




function initBuyCalculator() {
    const coin = window.coinSnapshot;
    const currencySelect = document.getElementById("calcCurrency");
    const amountInput = document.getElementById("calcAmount");
    const result = document.getElementById("calcResult");

    if (!coin || !currencySelect || !amountInput || !result) return;

    const usdToInr = 88; // approx conversion, only used if INR price isn't embedded

    function calculate() {
        const amount = parseFloat(amountInput.value);
        if (!amount || amount <= 0) {
            result.textContent = `Enter an amount to see how much ${coin.symbol} you'd get.`;
            return;
        }
        const currency = currencySelect.value;
        const priceInUsd = coin.price;
        const amountInUsd = currency === "usd" ? amount : amount / usdToInr;
        const coinsReceived = amountInUsd / priceInUsd;

        result.innerHTML = `<strong>${coinsReceived.toFixed(6)} ${coin.symbol}</strong> for ${currency === "usd" ? "$" : "₹"}${amount}`;
    }

    currencySelect.addEventListener("change", calculate);
    amountInput.addEventListener("input", calculate); 
}


function initDcaCalculator() {
    const coin = window.coinSnapshot;
    const currencySelect = document.getElementById("dcaCurrency");
    const amountInput = document.getElementById("dcaAmount");
    const investedEl = document.getElementById("dcaInvested");
    const valueEl = document.getElementById("dcaValue");
    const profitEl = document.getElementById("dcaProfit");

    if (!coin || !coin.weeklyPrices || !currencySelect || !amountInput) return;

    const usdToInr = 88;

    function calculate() {
        let amount = parseFloat(amountInput.value);
        if (!amount || amount <= 0) return;

        const currency = currencySelect.value;
        const weeklyAmountUsd = currency === "usd" ? amount : amount / usdToInr;

        const totalInvested = weeklyAmountUsd * coin.weeklyPrices.length;
        const totalCoins = coin.weeklyPrices.reduce((sum, price) => sum + weeklyAmountUsd / price, 0);
        const currentValue = totalCoins * coin.currentPrice;
        const profit = currentValue - totalInvested;
        const profitPct = totalInvested > 0 ? (profit / totalInvested) * 100 : 0;

        investedEl.textContent = money.format(totalInvested);
        valueEl.textContent = money.format(currentValue);
        profitEl.textContent = `${profit >= 0 ? "+" : "-"}${money.format(Math.abs(profit))} (${profitPct >= 0 ? "+" : ""}${profitPct.toFixed(2)}%)`;
        profitEl.className = profit >= 0 ? "up" : "down";
    }

    currencySelect.addEventListener("change", calculate);
    amountInput.addEventListener("input", calculate);
}

