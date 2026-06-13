let svirChart = null;

document.addEventListener('DOMContentLoaded', () => {
    initChart();

    document.getElementById('simulationForm').addEventListener('submit', (e) => {
        e.preventDefault();
        runSimulation();
    });

    document.getElementById('resetBtn').addEventListener('click', () => {
        document.getElementById('simulationForm').reset();
        runSimulation();
    });

    // Run first simulation on load
    runSimulation();
});

function initChart() {
    const ctx = document.getElementById('svirCanvas').getContext('2d');

    // Chart.js is imported. We leave standard default interactions intact.
    svirChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                { label: 'Susceptible (S)', data: [], borderColor: '#0056b3', backgroundColor: 'transparent', borderWidth: 2, pointRadius: 0 },
                { label: 'Infected (I)', data: [], borderColor: '#dc3545', backgroundColor: 'transparent', borderWidth: 2, pointRadius: 0 },
                { label: 'Verified (V)', data: [], borderColor: '#28a745', backgroundColor: 'transparent', borderWidth: 2, pointRadius: 0 },
                { label: 'Recovered (R)', data: [], borderColor: '#ffc107', backgroundColor: 'transparent', borderWidth: 2, pointRadius: 0 }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                // Default Chart.js hover interactions
                mode: 'index',
                intersect: false,
            },
            plugins: {
                tooltip: {
                    // Letting Chart.js use its default unstyled tooltips mapping
                }
            },
            scales: {
                x: { title: { display: true, text: 'Time (Days)' } },
                y: { title: { display: true, text: 'Population' }, beginAtZero: true }
            }
        }
    });
}

async function runSimulation() {
    const payload = {
        total_users: parseFloat(document.getElementById('totalUsers').value),
        initial_infected: parseFloat(document.getElementById('initialInfected').value),
        spread_prob: parseFloat(document.getElementById('spreadProb').value),
        verify_rate: parseFloat(document.getElementById('verifyRate').value),
        recovery_rate: parseFloat(document.getElementById('recoveryRate').value),
        days: parseInt(document.getElementById('simDays').value)
    };

    try {
        const response = await fetch('http://127.0.0.1:5000/simulate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            console.error("Server error", response.status);
            return;
        }

        const data = await response.json();

        // Feed data to Chart.js
        svirChart.data.labels = data.days;
        svirChart.data.datasets[0].data = data.S;
        svirChart.data.datasets[1].data = data.I;
        svirChart.data.datasets[2].data = data.V;
        svirChart.data.datasets[3].data = data.R;
        svirChart.update();

        // Feed data to Matplotlib
        document.getElementById('matplotImg').src = 'data:image/png;base64,' + data.plot_b64;

        // Immediately update final numbers
        const lastIdx = data.S.length - 1;
        document.getElementById('statS').textContent = Math.round(data.S[lastIdx]).toLocaleString();
        document.getElementById('statI').textContent = Math.round(data.I[lastIdx]).toLocaleString();
        document.getElementById('statV').textContent = Math.round(data.V[lastIdx]).toLocaleString();
        document.getElementById('statR').textContent = Math.round(data.R[lastIdx]).toLocaleString();

        // Update R0 evaluation
        document.getElementById('r0Number').textContent = data.R0;
        
        const msgBox = document.getElementById('r0Message');
        if (data.R0 > 1) {
            msgBox.textContent = 'Fake news spreads (R₀ > 1)';
            msgBox.style.color = '#dc3545';
        } else {
            msgBox.textContent = 'Fake news dies out (R₀ < 1)';
            msgBox.style.color = '#28a745';
        }

    } catch (error) {
        console.error('Simulation error:', error);
    }
}