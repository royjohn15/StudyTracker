// Revisions page logic

async function loadRevisions() {
    const today = todayStr();
    const nextWeek = new Date();
    nextWeek.setDate(nextWeek.getDate() + 7);
    const nextWeekStr = nextWeek.toISOString().split("T")[0];

    try {
        // Get all non-completed revisions
        const [todayRevs, upcomingRevs, overdueRevs] = await Promise.all([
            apiGet(`/errors/revisions?start_date=${today}&end_date=${today}&completed=false`),
            apiGet(`/errors/revisions?start_date=${today}&end_date=${nextWeekStr}&completed=false`),
            apiGet(`/errors/revisions?end_date=${today}&completed=false`),
        ]);

        // Also get error journal entries for context
        const errors = await apiGet("/errors/");
        const errorMap = {};
        errors.forEach((e) => { errorMap[e.id] = e; });

        renderRevisionList("today-revisions", todayRevs, errorMap, false);

        // Filter upcoming to exclude today's
        const todayIds = new Set(todayRevs.map((r) => r.id));
        const upcoming = upcomingRevs.filter((r) => !todayIds.has(r.id));
        renderRevisionList("upcoming-revisions", upcoming, errorMap, false);

        // Overdue = before today, not completed
        const yesterdayDate = new Date();
        yesterdayDate.setDate(yesterdayDate.getDate() - 1);
        const overdue = overdueRevs.filter(
            (r) => r.revision_date < today
        );
        renderRevisionList("overdue-revisions", overdue, errorMap, true);
    } catch (err) {
        console.error("Load revisions error:", err);
    }
}

function renderRevisionList(containerId, revisions, errorMap, isOverdue) {
    const container = document.getElementById(containerId);

    if (revisions.length === 0) {
        container.innerHTML = '<div class="empty-state">None</div>';
        return;
    }

    container.innerHTML = revisions
        .map((r) => {
            const error = errorMap[r.error_journal_id];
            const itemClass = r.completed ? "completed" : isOverdue ? "overdue" : "";

            return `
            <div class="revision-item ${itemClass}">
                <div class="revision-item-body">
                    <div class="day-label">${r.day_label} — ${formatDate(r.revision_date)}</div>
                    ${
                        error
                            ? `<div><strong>${error.subject}</strong>: ${error.topic}</div>
                               ${error.note ? `<small style="color:var(--text-light)">${escapeHtml(error.note)}</small>` : ""}`
                            : `<div>Error #${r.error_journal_id}</div>`
                    }
                </div>
                ${
                    !r.completed
                        ? `<button class="btn btn-secondary btn-sm" onclick="completeRevision(${r.id})">✅ Done</button>`
                        : ""
                }
            </div>
        `;
        })
        .join("");
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

async function completeRevision(id) {
    try {
        await apiPut(`/errors/revisions/${id}`);
        showToast("Revision completed!");
        loadRevisions();
    } catch (err) {
        showToast(err.message, "error");
    }
}

loadRevisions();
