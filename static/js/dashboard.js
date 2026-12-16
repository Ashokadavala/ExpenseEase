(function () {
    const read = (id) => JSON.parse(document.getElementById(id)?.textContent || "[]");
    const monthlyCanvas = document.getElementById("monthlyChart");
    if (monthlyCanvas) {
        new Chart(monthlyCanvas, {
            type: "line",
            data: {
                labels: read("monthly-labels"),
                datasets: [
                    { label: "Income", data: read("monthly-income"), borderColor: "#16a34a", backgroundColor: "rgba(22,163,74,.12)", fill: true },
                    { label: "Expenses", data: read("monthly-expenses"), borderColor: "#dc2626", backgroundColor: "rgba(220,38,38,.12)", fill: true }
                ]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });
    }
    const categoryCanvas = document.getElementById("categoryChart");
    if (categoryCanvas) {
        new Chart(categoryCanvas, {
            type: "doughnut",
            data: {
                labels: read("category-labels"),
                datasets: [{ data: read("category-values"), backgroundColor: ["#4f46e5","#16a34a","#f59e0b","#ef4444","#06b6d4","#8b5cf6","#64748b"] }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });
    }
})();
