const firebaseConfig = {
  apiKey: "AIzaSyCmDLaUjVhy9raURNeuRN_BP0MniVHszZc",
  authDomain: "lottomatch-pro.firebaseapp.com",
  projectId: "lottomatch-pro",
  storageBucket: "lottomatch-pro.firebasestorage.app",
  messagingSenderId: "317082533058",
  appId: "1:317082533058:web:4a341c7f27d68c6f380f5b",
  measurementId: "G-K2HKSL3VM7"
};

const app = firebase.initializeApp(firebaseConfig);
const analytics = firebase.analytics ? firebase.analytics() : null;

async function apiRequest(path, options = {}) {
  const backendUrl = 'https://lotto-match-pro-api.onrender.com';
  const response = await fetch(`${backendUrl}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  return response.json();
}

function renderNumbers(numbers) {
  return (numbers || []).map((n) => `<span class="number-badge">${n}</span>`).join('');
}

async function setNumbers() {
  const raw = document.getElementById('numbers-input').value;
  const values = raw.split(',').map(v => Number(v.trim())).filter(v => !Number.isNaN(v));
  const result = await apiRequest('/api/set_numbers', {
    method: 'POST',
    body: JSON.stringify({ numbers: values })
  });

  const output = document.getElementById('current-numbers');
  output.innerHTML = result.success ? renderNumbers(result.numbers) : '<span class="muted">Invalid numbers</span>';
}

async function runMatch() {
  const result = await apiRequest('/api/match');
  const matches = result.matches || [];
  document.getElementById('results').innerHTML = matches.length
    ? matches.slice(0, 8).map(item => `
        <div class="result-item">
          <strong>${item.date}</strong><br>
          Matches: ${item.match_count}<br>
          Matched: ${item.matched_numbers.join(', ')}<br>
          Draw: ${item.draw_numbers.join(', ')}
        </div>
      `).join('')
    : '<div class="result-item">No matches yet.</div>';
}

async function showAnalysis() {
  const result = await apiRequest('/api/analysis');
  document.getElementById('results').innerHTML = `
    <div class="result-item">
      <strong>Analysis</strong><br>
      Average matches: ${result.average_match_count ?? 0}<br>
      Total draws: ${result.total_draws_analyzed ?? 0}<br>
      Hot numbers: ${(result.hot_numbers || []).join(', ') || 'N/A'}
    </div>
  `;
}

async function getPredictions() {
  const result = await apiRequest('/api/predict');
  document.getElementById('results').innerHTML = `
    <div class="result-item">
      <strong>Predictions</strong><br>
      ${renderNumbers(result.predictions || [])}
    </div>
  `;
}

async function fetchLiveResults() {
  const result = await apiRequest('/api/live_results', {
    method: 'POST',
    body: JSON.stringify({ country: 'us', days_back: 30 })
  });
  const items = result.results || [];
  document.getElementById('results').innerHTML = items.length
    ? items.map(item => `<div class="result-item"><strong>${item.date}</strong><br>${renderNumbers(item.numbers)}</div>`).join('')
    : '<div class="result-item">No live results at the moment.</div>';
}

async function addHistoricalResult() {
  const date = document.getElementById('draw-date').value || new Date().toISOString().split('T')[0];
  const numbers = document.getElementById('draw-numbers').value.split(',').map(n => Number(n.trim())).filter(n => !Number.isNaN(n));
  const bonus = document.getElementById('bonus-number').value;

  const result = await apiRequest('/api/add_result', {
    method: 'POST',
    body: JSON.stringify({ date, numbers, bonus: bonus ? Number(bonus) : null })
  });

  document.getElementById('results').innerHTML = result.success
    ? `<div class="result-item">Result saved for ${date}</div>`
    : `<div class="result-item">Failed to save result.</div>`;
}
