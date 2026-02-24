document.addEventListener("DOMContentLoaded", async () => {
    const chartCanvas = document.getElementById("analyticsChart");
    if (!chartCanvas) return;

    try {
        const res = await fetch("/api/weekly-stats");
        const data = await res.json();

        console.log("Analytics:", data);

        // ✅ QUICK STATS
        document.getElementById("qs_total_restaurants").innerText =
            data.total_restaurants || 0;

        document.getElementById("qs_total_reviews").innerText =
            data.total_reviews || 0;

        document.getElementById("qs_active_users").innerText =
            data.active_users || 0;

        document.getElementById("qs_avg_rating").innerText =
            data.avg_rating || 0;

        // ✅ WEEKLY CHART
        new Chart(chartCanvas, {
            type: "bar",
            data: {
                labels: data.labels,
                datasets: [{
                    label: "Reviews per Day",
                    data: data.values,
                    backgroundColor: "#2563eb",
                    borderRadius: 6,
                    barThickness: 40
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { precision: 0 }
                    }
                }
            }
        });

    } catch (err) {
        console.error("Analytics error:", err);
    }
});