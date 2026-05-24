/**
 * Dashboard charts — dark theme (DevMatrix-style)
 */

var chartColors = ['#8b5cf6', '#06b6d4', '#f43f5e', '#f59e0b', '#22c55e', '#ec4899', '#6366f1', '#14b8a6'];
var chartDefaults = {
    plugins: {
        legend: {
            labels: { color: '#a1a1aa', font: { family: 'Inter' } }
        }
    },
    scales: {
        x: {
            ticks: { color: '#71717a' },
            grid: { color: 'rgba(255,255,255,0.06)' }
        },
        y: {
            ticks: { color: '#71717a' },
            grid: { color: 'rgba(255,255,255,0.06)' }
        }
    }
};

document.addEventListener('DOMContentLoaded', function () {
    fetch('/api/chart-data')
        .then(function (res) { return res.json(); })
        .then(function (data) {
            var stockLabels = data.stock_dist.map(function (r) { return r.blood_group; });
            var stockValues = data.stock_dist.map(function (r) { return r.units; });

            new Chart(document.getElementById('stockChart'), {
                type: 'doughnut',
                data: {
                    labels: stockLabels,
                    datasets: [{
                        data: stockValues,
                        backgroundColor: chartColors,
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { position: 'bottom', labels: { color: '#a1a1aa', padding: 12 } }
                    }
                }
            });

            var donLabels = data.donations_by_group.map(function (r) { return r.blood_group; });
            var donCounts = data.donations_by_group.map(function (r) { return r.count; });

            new Chart(document.getElementById('donationChart'), {
                type: 'bar',
                data: {
                    labels: donLabels,
                    datasets: [{
                        label: 'Donations',
                        data: donCounts,
                        backgroundColor: 'rgba(139, 92, 246, 0.7)',
                        borderRadius: 6
                    }]
                },
                options: Object.assign({}, chartDefaults, {
                    plugins: { legend: { display: false } },
                    scales: {
                        x: chartDefaults.scales.x,
                        y: Object.assign({}, chartDefaults.scales.y, {
                            beginAtZero: true,
                            ticks: { stepSize: 1, color: '#71717a' }
                        })
                    }
                })
            });

            var reqLabels = data.monthly_requests.map(function (r) { return r.month; });
            var reqCounts = data.monthly_requests.map(function (r) { return r.count; });

            new Chart(document.getElementById('requestChart'), {
                type: 'line',
                data: {
                    labels: reqLabels,
                    datasets: [{
                        label: 'Requests',
                        data: reqCounts,
                        borderColor: '#06b6d4',
                        backgroundColor: 'rgba(6, 182, 212, 0.12)',
                        fill: true,
                        tension: 0.35,
                        pointBackgroundColor: '#06b6d4'
                    }]
                },
                options: Object.assign({}, chartDefaults, {
                    plugins: { legend: { display: false } }
                })
            });
        })
        .catch(function (err) {
            console.error('Failed to load chart data:', err);
        });
});
