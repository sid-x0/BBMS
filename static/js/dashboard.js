/**
 * Dashboard Chart.js graphs - fetches data from /api/chart-data
 */

document.addEventListener('DOMContentLoaded', function () {
    fetch('/api/chart-data')
        .then(function (res) { return res.json(); })
        .then(function (data) {
            // Chart 1: Blood stock distribution (pie)
            const stockLabels = data.stock_dist.map(function (r) { return r.blood_group; });
            const stockValues = data.stock_dist.map(function (r) { return r.units; });

            new Chart(document.getElementById('stockChart'), {
                type: 'pie',
                data: {
                    labels: stockLabels,
                    datasets: [{
                        data: stockValues,
                        backgroundColor: ['#dc3545', '#fd7e14', '#ffc107', '#198754', '#0d6efd', '#6f42c1', '#20c997', '#6c757d']
                    }]
                },
                options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
            });

            // Chart 2: Donations by blood group (bar)
            const donLabels = data.donations_by_group.map(function (r) { return r.blood_group; });
            const donCounts = data.donations_by_group.map(function (r) { return r.count; });

            new Chart(document.getElementById('donationChart'), {
                type: 'bar',
                data: {
                    labels: donLabels,
                    datasets: [{
                        label: 'Donations',
                        data: donCounts,
                        backgroundColor: '#dc3545'
                    }]
                },
                options: {
                    responsive: true,
                    scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
                }
            });

            // Chart 3: Monthly requests (line)
            const reqLabels = data.monthly_requests.map(function (r) { return r.month; });
            const reqCounts = data.monthly_requests.map(function (r) { return r.count; });

            new Chart(document.getElementById('requestChart'), {
                type: 'line',
                data: {
                    labels: reqLabels,
                    datasets: [{
                        label: 'Requests',
                        data: reqCounts,
                        borderColor: '#0d6efd',
                        backgroundColor: 'rgba(13,110,253,0.1)',
                        fill: true,
                        tension: 0.3
                    }]
                },
                options: { responsive: true, scales: { y: { beginAtZero: true } } }
            });
        })
        .catch(function (err) {
            console.error('Failed to load chart data:', err);
        });
});
