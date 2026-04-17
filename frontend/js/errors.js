// Error Journal page logic

async function handleErrorSubmit(e) {
    e.preventDefault();

    const data = {
        date: document.getElementById("error-date").value,
        subject: document.getElementById("error-subject").value,
        topic: document.getElementById("error-topic").value,
        note: document.getElementById("error-note").value || null,
    };

    try {
        await apiPost("/errors/", data);
        showToast("Error entry added! Revision schedule created.");
        e.target.reset();
        document.getElementById("error-date").value = todayStr();
        loadErrors();
    } catch (err) {
        showToast(err.message, "error");
    }
}

async function loadErrors() {
    const subject = document.getElementById("filter-subject").value;
    const revised = document.getElementById("filter-revised").value;

    let url = "/errors/?";
    if (subject) url += `subject=${encodeURIComponent(subject)}&`;
    if (revised !== "") url += `revised=${revised}&`;

    try {
        const errors = await apiGet(url);
        renderErrors(errors);
    } catch (err) {
        console.error("Load errors:", err);
    }
}

function renderErrors(errors) {
    const container = document.getElementById("error-list");

    if (errors.length === 0) {
        container.innerHTML = '<div class="empty-state">No error entries found</div>';
        return;
    }

    container.innerHTML = errors
        .map(
            (e) => `
        <div class="error-entry ${e.revised ? "revised" : ""}">
            <div class="error-entry-body">
                <div class="meta">
                    <span class="subject-tag">${e.subject}</span>
                    ${formatDate(e.date)}
                    ${e.revised ? " ✅ Revised" : ""}
                </div>
                <div class="topic">${e.topic}</div>
                ${e.note ? `<div class="note">${escapeHtml(e.note)}</div>` : ""}
            </div>
            <div class="error-entry-actions">
                ${
                    !e.revised
                        ? `<button class="btn btn-sm" onclick="markRevised(${e.id})">✅ Mark Revised</button>`
                        : ""
                }
                <button class="btn-icon" onclick="deleteError(${e.id})">🗑️</button>
            </div>
        </div>
    `
        )
        .join("");
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

async function markRevised(id) {
    try {
        await apiPut(`/errors/${id}`, { revised: true });
        showToast("Marked as revised");
        loadErrors();
    } catch (err) {
        showToast(err.message, "error");
    }
}

async function deleteError(id) {
    if (!confirm("Delete this error entry and its revision schedule?")) return;
    try {
        await apiDelete(`/errors/${id}`);
        showToast("Entry deleted");
        loadErrors();
    } catch (err) {
        showToast(err.message, "error");
    }
}

// Init
document.getElementById("error-date").value = todayStr();
document.getElementById("error-form").addEventListener("submit", handleErrorSubmit);
document.getElementById("filter-subject").addEventListener("change", loadErrors);
document.getElementById("filter-revised").addEventListener("change", loadErrors);
loadErrors();
