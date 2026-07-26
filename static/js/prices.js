// ============================================================
// AgroGenie AI - Live Mandi Prices Dashboard
// Handles: DataTable (server-side), Chart.js charts, auto-refresh, unit toggle
// ============================================================

const AUTO_REFRESH_MS = 5 * 60 * 1000; // refresh charts/table every 5 minutes

let trendChart, comparisonChart;
let selectedCommodity = null;

function currentUnit() {
  return document.getElementById('unitToggle').value; // 'quintal' or 'kg'
}

function unitLabel() {
  return currentUnit() === 'kg' ? 'kg' : 'quintal';
}

// ---------------- DataTable setup (server-side processing) ----------------
const table = $('#pricesTable').DataTable({
  serverSide: true,
  processing: true,
  ajax: {
    url: '/api/prices',
    type: 'GET',
  },
  columns: [
    { data: 'commodity' },
    {
      data: null,
      render: (row) => `<strong>${row.market}</strong><br><span style="color:#777">${row.district}, ${row.state}</span>`
    },
    {
      data: null,
      render: (row) => {
        const val = currentUnit() === 'kg' ? row.modal_price_per_kg : row.modal_price;
        return `<span class="price-cell">₹${val.toLocaleString('en-IN')}/${unitLabel()}</span>`;
      }
    },
    {
      data: null,
      render: (row) => {
        const min = currentUnit() === 'kg' ? row.min_price_per_kg : row.min_price;
        const max = currentUnit() === 'kg' ? row.max_price_per_kg : row.max_price;
        return `₹${min.toLocaleString('en-IN')} - ₹${max.toLocaleString('en-IN')}`;
      }
    },
    { data: 'grade' },
    { data: 'date' },
  ],
  order: [[5, 'desc']],
  pageLength: 25,
});

// ---------------- Populate commodity dropdown ----------------
function loadCommodities() {
  fetch('/api/commodities')
    .then(res => res.json())
    .then(list => {
      const select = document.getElementById('commodityFilter');
      select.innerHTML = list.map(c => `<option value="${c}">${c}</option>`).join('');
      if (list.length) {
        selectedCommodity = list[0];
        select.value = selectedCommodity;
        loadCharts(selectedCommodity);
      }
    });
}

// ---------------- Charts ----------------
function loadCharts(commodity) {
  loadTrendChart(commodity);
  loadComparisonChart(commodity);
}

function loadTrendChart(commodity) {
  fetch(`/api/price-trend?commodity=${encodeURIComponent(commodity)}`)
    .then(res => res.json())
    .then(data => {
      const kg = currentUnit() === 'kg';
      const modal = kg ? data.modal_prices_per_kg : data.modal_prices;
      const max = kg ? data.max_prices_per_kg : data.max_prices;
      const min = kg ? data.min_prices_per_kg : data.min_prices;

      const ctx = document.getElementById('trendChart');
      if (trendChart) trendChart.destroy();
      trendChart = new Chart(ctx, {
        type: 'line',
        data: {
          labels: data.dates,
          datasets: [
            {
              label: `Modal Price (₹/${unitLabel()})`,
              data: modal,
              borderColor: '#8BC34A',
              backgroundColor: 'rgba(139,195,74,0.15)',
              fill: true,
              tension: 0.3,
            },
            {
              label: `Max Price (₹/${unitLabel()})`,
              data: max,
              borderColor: '#FDD835',
              borderDash: [5, 5],
              fill: false,
            },
            {
              label: `Min Price (₹/${unitLabel()})`,
              data: min,
              borderColor: '#558B2F',
              borderDash: [5, 5],
              fill: false,
            },
          ],
        },
        options: {
          responsive: true,
          plugins: { legend: { position: 'bottom' } },
        },
      });
    });
}

function loadComparisonChart(commodity) {
  fetch(`/api/mandi-comparison?commodity=${encodeURIComponent(commodity)}`)
    .then(res => res.json())
    .then(data => {
      const kg = currentUnit() === 'kg';
      const prices = kg ? data.modal_prices_per_kg : data.modal_prices;

      const ctx = document.getElementById('comparisonChart');
      if (comparisonChart) comparisonChart.destroy();
      comparisonChart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: data.mandis,
          datasets: [{
            label: `Modal Price (₹/${unitLabel()})`,
            data: prices,
            backgroundColor: '#8BC34A',
            borderRadius: 8,
          }],
        },
        options: {
          responsive: true,
          plugins: { legend: { display: false } },
          scales: { y: { beginAtZero: true } },
        },
      });
    });
}

// ---------------- Event listeners ----------------
document.getElementById('commodityFilter').addEventListener('change', (e) => {
  selectedCommodity = e.target.value;
  loadCharts(selectedCommodity);
});

document.getElementById('unitToggle').addEventListener('change', () => {
  table.columns.adjust().draw(false); // re-render table cells with new unit
  if (selectedCommodity) loadCharts(selectedCommodity);
});

document.getElementById('refreshBtn').addEventListener('click', () => {
  table.ajax.reload(null, false);
  if (selectedCommodity) loadCharts(selectedCommodity);
  updateLastUpdated();
});

function updateLastUpdated() {
  const now = new Date();
  document.getElementById('lastUpdated').textContent =
    `Last updated: ${now.toLocaleTimeString()}`;
}

// ---------------- Init ----------------
loadCommodities();
updateLastUpdated();

// Auto-refresh table + charts periodically (frontend polling)
setInterval(() => {
  table.ajax.reload(null, false);
  if (selectedCommodity) loadCharts(selectedCommodity);
  updateLastUpdated();
}, AUTO_REFRESH_MS);
