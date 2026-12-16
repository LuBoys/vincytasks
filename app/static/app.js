const form = document.querySelector("#task-form");
const titleInput = document.querySelector("#task-title");
const priorityInput = document.querySelector("#task-priority");
const taskList = document.querySelector("#task-list");
const taskCount = document.querySelector("#task-count");
const emptyState = document.querySelector("#empty-state");
const message = document.querySelector("#task-message");

async function request(path, options = {}) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Une erreur s’est produite.");
  return data;
}

function showMessage(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("is-error", isError);
}

function renderTask(task) {
  const item = document.createElement("li");
  item.className = "task-item";
  const state = document.createElement("span");
  state.className = task.done ? "check checked" : "check";
  state.textContent = task.done ? "✓" : "";
  state.setAttribute("aria-hidden", "true");
  const title = document.createElement("span");
  title.className = task.done ? "task-title is-done" : "task-title";
  title.textContent = task.title;
  const priority = document.createElement("span");
  priority.className = "priority";
  priority.textContent = task.priority;
  const action = document.createElement("button");
  action.type = "button";
  action.className = "task-action";
  action.textContent = task.done ? "Terminée" : "Terminer";
  action.disabled = task.done;
  action.addEventListener("click", async () => {
    action.disabled = true;
    try {
      await request(`/tasks/${encodeURIComponent(task.id)}/done`, { method: "POST" });
      await loadTasks();
      showMessage("Tâche terminée. Bravo !");
    } catch (error) {
      action.disabled = false;
      showMessage(error.message, true);
    }
  });
  item.append(state, title, priority, action);
  return item;
}

async function loadTasks() {
  const tasks = await request("/tasks");
  taskList.replaceChildren(...tasks.map(renderTask));
  taskCount.textContent = `${tasks.length} ${tasks.length === 1 ? "tâche" : "tâches"}`;
  emptyState.hidden = tasks.length !== 0;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = titleInput.value.trim();
  if (!title) return;
  const submit = form.querySelector('button[type="submit"]');
  submit.disabled = true;
  try {
    await request("/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, priority: priorityInput.value }),
    });
    titleInput.value = "";
    await loadTasks();
    showMessage("Tâche ajoutée à ta liste.");
    titleInput.focus();
  } catch (error) {
    showMessage(error.message, true);
  } finally {
    submit.disabled = false;
  }
});

loadTasks().catch(() => {
  emptyState.hidden = true;
  showMessage("Impossible de charger les tâches pour le moment.", true);
});
