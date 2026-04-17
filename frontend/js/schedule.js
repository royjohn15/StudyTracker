// Schedule Planner page logic

let currentWeekStart = getWeekStart(new Date());

function getWeekStart(d) {
    const date = new Date(d);
    const day = date.getDay();
    const diff = day === 0 ? 6 : day - 1; // Monday = start
    date.setDate(date.getDate() - diff);
    return date;
}

function dateToStr(d) {
    return d.toISOString().split("T")[0];
}

function addDays(d, n) {
    const result = new Date(d);
    result.setDate(result.getDate() + n);
    return result;
}

async function handlePlanSubmit(e) {
    e.preventDefault();

    const data = {
        date: document.getElementById("plan-date").value,
        subject: document.getElementById("plan-subject").value,
        topic: document.getElementById("plan-topic").value,
        planned_hours: parseFloat(document.getElementById("plan-hours").value),
    };

    try {
        await apiPost("/plans/", data);
        showToast("Plan added!");
        e.target.reset();
        document.getElementById("plan-date").value = todayStr();
        loadSchedule();
    } catch (err) {
        showToast(err.message, "error");
    }
}

async function loadSchedule() {
    const weekEnd = addDays(currentWeekStart, 6);
    const startStr = dateToStr(currentWeekStart);
    const endStr = dateToStr(weekEnd);

    document.getElementById("week-label").textContent =
        `${formatDate(currentWeekStart)} – ${formatDate(weekEnd)}`;

    try {
        const [plans, sessions] = await Promise.all([
            apiGet(`/plans/?start_date=${startStr}&end_date=${endStr}`),
            apiGet(`/sessions/?start_date=${startStr}&end_date=${endStr}`),
        ]);

        renderScheduleGrid(plans);
        renderComparison(plans, sessions);
    } catch (err) {
        console.error("Load schedule error:", err);
    }
}

function renderScheduleGrid(plans) {
    const grid = document.getElementById("schedule-grid");
    const today = todayStr();
    const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

    let html = "";
    for (let i = 0; i < 7; i++) {
        const d = addDays(currentWeekStart, i);
        const dStr = dateToStr(d);
        const isToday = dStr === today;
        const dayPlans = plans.filter((p) => p.date === dStr);

        html += `<div class="schedule-day">
            <div class="day-header ${isToday ? "today" : ""}">
                ${days[i]}<br>${d.getDate()}
            </div>`;

        if (dayPlans.length === 0) {
            html += '<div class="empty-state" style="font-size:11px;">No plans</div>';
        } else {
            dayPlans.forEach((p) => {
                html += `<div class="schedule-item">
                    <div>
                        <strong>${p.subject}</strong><br>
                        <small>${p.topic} (${p.planned_hours}h)</small>
                    </div>
                    <span class="delete-plan" onclick="deletePlan(${p.id})">✕</span>
                </div>`;
            });
        }
        html += "</div>";
    }
    grid.innerHTML = html;
}

function renderComparison(plans, sessions) {
    // Group by subject
    const subjects = new Set();
    plans.forEach((p) => subjects.add(p.subject));
    sessions.forEach((s) => subjects.add(s.subject));

    const container = document.getElementById("comparison-cards");

    if (subjects.size === 0) {
        container.innerHTML = '<div class="empty-state">No plans or sessions this week</div>';
        return;
    }

    let html = "";
    subjects.forEach((subj) => {
        const planned = plans
            .filter((p) => p.subject === subj)
            .reduce((s, p) => s + p.planned_hours, 0);
        const actual = sessions
            .filter((s) => s.subject === subj)
            .reduce((s, sess) => s + sess.duration, 0);

        let pct = planned > 0 ? Math.round((actual / planned) * 100) : 0;
        let statusClass = pct >= 70 ? "status-good" : pct >= 40 ? "status-ok" : "status-bad";

        html += `<div class="comp-card">
            <div class="label">${subj}</div>
            <div class="values">
                <span class="planned">${planned}h</span>
                <span>/</span>
                <span class="actual">${actual.toFixed(1)}h</span>
            </div>
            <span class="status ${statusClass}">${pct}% done</span>
        </div>`;
    });

    container.innerHTML = html;
}

async function deletePlan(id) {
    if (!confirm("Delete this plan?")) return;
    try {
        await apiDelete(`/plans/${id}`);
        showToast("Plan deleted");
        loadSchedule();
    } catch (err) {
        showToast(err.message, "error");
    }
}

// Navigation
document.getElementById("prev-week").addEventListener("click", () => {
    currentWeekStart = addDays(currentWeekStart, -7);
    loadSchedule();
});

document.getElementById("next-week").addEventListener("click", () => {
    currentWeekStart = addDays(currentWeekStart, 7);
    loadSchedule();
});

// Init
document.getElementById("plan-date").value = todayStr();
document.getElementById("plan-form").addEventListener("submit", handlePlanSubmit);
loadSchedule();
