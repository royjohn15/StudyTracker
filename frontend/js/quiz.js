// Quiz Tracker page logic

let accuracyChart = null;

async function handleQuizSubmit(e) {
    e.preventDefault();

    const total = parseInt(document.getElementById("quiz-total").value);
    const correct = parseInt(document.getElementById("quiz-correct").value);

    if (correct > total) {
        showToast("Correct answers cannot exceed total questions", "error");
        return;
    }

    const data = {
        date: document.getElementById("quiz-date").value,
        subject: document.getElementById("quiz-subject").value || null,
        total_questions: total,
        correct_answers: correct,
    };

    try {
        await apiPost("/quizzes/", data);
        showToast("Quiz score logged!");
        e.target.reset();
        document.getElementById("quiz-date").value = todayStr();
        loadQuizzes();
    } catch (err) {
        showToast(err.message, "error");
    }
}

async function loadQuizzes() {
    try {
        const quizzes = await apiGet("/quizzes/");
        renderQuizTable(quizzes);
        renderAccuracyChart(quizzes.slice().reverse()); // oldest first for chart
    } catch (err) {
        console.error("Load quizzes error:", err);
    }
}

function renderQuizTable(quizzes) {
    const tbody = document.getElementById("quiz-table");
    if (quizzes.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state">No quizzes logged yet</td></tr>';
        return;
    }

    tbody.innerHTML = quizzes
        .map(
            (q) => `
        <tr>
            <td>${formatDate(q.date)}</td>
            <td>${q.subject || "Mixed"}</td>
            <td>${q.total_questions}</td>
            <td>${q.correct_answers}</td>
            <td><strong style="color:${q.accuracy >= 70 ? "#27AE60" : q.accuracy >= 50 ? "#F39C12" : "#E74C3C"}">${q.accuracy}%</strong></td>
            <td><button class="btn-icon" onclick="deleteQuiz(${q.id})">🗑️</button></td>
        </tr>
    `
        )
        .join("");
}

function renderAccuracyChart(quizzes) {
    const ctx = document.getElementById("accuracy-chart").getContext("2d");
    if (accuracyChart) accuracyChart.destroy();

    // Show last 30 entries
    const recent = quizzes.slice(-30);

    accuracyChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: recent.map((q) => formatDate(q.date)),
            datasets: [
                {
                    label: "Accuracy %",
                    data: recent.map((q) => q.accuracy),
                    borderColor: "#6C5CE7",
                    backgroundColor: "rgba(108, 92, 231, 0.1)",
                    fill: true,
                    tension: 0.3,
                    pointRadius: 4,
                    pointBackgroundColor: recent.map((q) =>
                        q.accuracy >= 70 ? "#27AE60" : q.accuracy >= 50 ? "#F39C12" : "#E74C3C"
                    ),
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

async function deleteQuiz(id) {
    if (!confirm("Delete this quiz score?")) return;
    try {
        await apiDelete(`/quizzes/${id}`);
        showToast("Quiz deleted");
        loadQuizzes();
    } catch (err) {
        showToast(err.message, "error");
    }
}

// Init
document.getElementById("quiz-date").value = todayStr();
document.getElementById("quiz-form").addEventListener("submit", handleQuizSubmit);
loadQuizzes();
