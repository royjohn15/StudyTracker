// Dashboard page logic

const PLANT_EMOJIS = {
    cactus:    ["🌵", "🌵", "🌵", "🌵", "🌵"],
    sunflower: ["🌱", "🌿", "🌻", "🌻", "🌻"],
    bonsai:    ["🌱", "🪴", "🪴", "🌳", "🌳"],
    rose:      ["🌱", "🌿", "🌹", "🌹", "💐"],
    oak:       ["🌱", "🌿", "🌲", "🌲", "🌳"],
};

const MOOD_LABELS = {
    happy: "😊 Happy",
    neutral: "😐 Neutral",
    sad: "😢 Sad",
};

let weeklyChart = null;
let quizChart = null;

async function loadDashboard() {
    try {
        const data = await apiGet("/analytics/dashboard");

        // Date
        document.getElementById("current-date").textContent = formatDate(new Date());

        // Cards
        document.getElementById("today-hours").textContent = `${data.today_hours}h`;
        document.getElementById("week-hours").textContent = `${data.week_hours}h`;
        document.getElementById("month-hours").textContent = `${data.month_hours}h`;

        document.getElementById("week-progress").style.width = `${data.week_completion_pct}%`;
        document.getElementById("week-pct").textContent = `${data.week_completion_pct}% of plan`;
        document.getElementById("month-progress").style.width = `${data.month_completion_pct}%`;
        document.getElementById("month-pct").textContent = `${data.month_completion_pct}% of plan`;

        document.getElementById("quiz-accuracy").textContent =
            data.recent_quiz_accuracy !== null ? `${data.recent_quiz_accuracy}%` : "--";

        // Burnout warning
        if (data.burnout_warning) {
            document.getElementById("burnout-warning").style.display = "flex";
            document.getElementById("burnout-message").textContent = data.burnout_warning;
        }

        // Plant
        renderPlant(data.plant);

        // Quiz trend chart
        renderQuizChart(data.quiz_trend);

        // Load weekly data
        const weekly = await apiGet("/analytics/weekly");
        renderWeeklyChart(weekly.daily_breakdown);
    } catch (err) {
        console.error("Dashboard load error:", err);
    }
}

function renderPlant(plant) {
    if (!plant) return;

    const emojis = PLANT_EMOJIS[plant.plant_type] || PLANT_EMOJIS.cactus;
    const stage = Math.min(plant.growth_stage, 5) - 1;
    const visual = document.getElementById("plant-visual");
    visual.textContent = emojis[stage];
    visual.className = `plant-visual ${plant.mood}`;

    document.getElementById("plant-type").textContent =
        plant.plant_type.charAt(0).toUpperCase() + plant.plant_type.slice(1);
    document.getElementById("plant-stage").textContent = plant.growth_stage;
    document.getElementById("plant-mood").textContent = MOOD_LABELS[plant.mood] || plant.mood;
}

function renderQuizChart(trend) {
    const ctx = document.getElementById("quiz-chart").getContext("2d");
    if (quizChart) quizChart.destroy();

    quizChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: trend.map((t) => formatDate(t.date)),
            datasets: [
                {
                    label: "Accuracy %",
                    data: trend.map((t) => t.accuracy),
                    borderColor: "#6C5CE7",
                    backgroundColor: "rgba(108, 92, 231, 0.1)",
                    fill: true,
                    tension: 0.3,
                    pointRadius: 4,
                },
            ],
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: { min: 0, max: 100, ticks: { callback: (v) => v + "%" } },
            },
        },
    });
}

function renderWeeklyChart(daily) {
    const ctx = document.getElementById("weekly-chart").getContext("2d");
    if (weeklyChart) weeklyChart.destroy();

    weeklyChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: daily.map((d) => formatDate(d.date)),
            datasets: [
                {
                    label: "Hours",
                    data: daily.map((d) => d.hours),
                    backgroundColor: "#00B894",
                    borderRadius: 6,
                },
            ],
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, ticks: { callback: (v) => v + "h" } },
            },
        },
    });
}

loadDashboard();
