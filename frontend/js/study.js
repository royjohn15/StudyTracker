// Study Tracker page logic

let selectedFocus = null;

function initStarRating() {
    const stars = document.querySelectorAll("#focus-rating .star");
    stars.forEach((star) => {
        star.addEventListener("click", () => {
            selectedFocus = parseInt(star.dataset.value);
            document.getElementById("session-focus").value = selectedFocus;
            stars.forEach((s) => {
                s.classList.toggle("active", parseInt(s.dataset.value) <= selectedFocus);
            });
        });
    });
}

function calcDuration(start, end) {
    const [sh, sm] = start.split(":").map(Number);
    const [eh, em] = end.split(":").map(Number);
    let mins = (eh * 60 + em) - (sh * 60 + sm);
    if (mins < 0) mins += 24 * 60; // next day
    return Math.round((mins / 60) * 100) / 100;
}

async function handleSessionSubmit(e) {
    e.preventDefault();

    const startTime = document.getElementById("session-start").value;
    const endTime = document.getElementById("session-end").value;
    const duration = calcDuration(startTime, endTime);

    if (duration <= 0) {
        showToast("End time must be after start time", "error");
        return;
    }

    const data = {
        date: document.getElementById("session-date").value,
        start_time: startTime,
        end_time: endTime,
        duration: duration,
        subject: document.getElementById("session-subject").value,
        topic: document.getElementById("session-topic").value,
        session_type: document.getElementById("session-type").value,
        focus_rating: selectedFocus || null,
    };

    try {
        await apiPost("/sessions/", data);
        showToast("Session logged!");
        e.target.reset();
        selectedFocus = null;
        document.querySelectorAll("#focus-rating .star").forEach((s) => s.classList.remove("active"));
        loadTodaySessions();
    } catch (err) {
        showToast(err.message, "error");
    }
}

async function loadTodaySessions() {
    try {
        const today = todayStr();
        const sessions = await apiGet(`/sessions/?start_date=${today}&end_date=${today}`);

        const total = sessions.reduce((sum, s) => sum + s.duration, 0);
        document.getElementById("today-total").textContent = `${total.toFixed(1)}h`;

        const tbody = document.getElementById("sessions-table");
        if (sessions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="empty-state">No sessions logged today</td></tr>';
            return;
        }

        tbody.innerHTML = sessions
            .map(
                (s) => `
            <tr>
                <td>${s.start_time} - ${s.end_time}</td>
                <td>${s.duration}h</td>
                <td>${s.subject}</td>
                <td>${s.topic}</td>
                <td><span class="badge">${s.session_type}</span></td>
                <td>${s.focus_rating ? "★".repeat(s.focus_rating) : "-"}</td>
                <td><button class="btn-icon" onclick="deleteSession(${s.id})">🗑️</button></td>
            </tr>
        `
            )
            .join("");
    } catch (err) {
        console.error("Load sessions error:", err);
    }
}

async function deleteSession(id) {
    if (!confirm("Delete this session?")) return;
    try {
        await apiDelete(`/sessions/${id}`);
        showToast("Session deleted");
        loadTodaySessions();
    } catch (err) {
        showToast(err.message, "error");
    }
}

// Init
document.getElementById("session-date").value = todayStr();
document.getElementById("session-form").addEventListener("submit", handleSessionSubmit);
initStarRating();
loadTodaySessions();
