const API_BASE = "/api";

const state = {
  tasks: [],
  filter: "all", // all | active | completed
};

function fmtDate(dateStr) {
  if (!dateStr) return "";
  const d = new Date(dateStr);
  return d.toLocaleDateString();
}

function filteredTasks() {
  if (state.filter === "completed") return state.tasks.filter(t => t.completed);
  if (state.filter === "active") return state.tasks.filter(t => !t.completed);
  return state.tasks;
}

function updateCounter() {
  const left = state.tasks.filter(t => !t.completed).length;
  const total = state.tasks.length;
  document.getElementById("counter").textContent = `${left} of ${total} tasks remaining`;
}

function taskItemTemplate(task) {
  return `
    <li class="py-3 flex items-start gap-3" data-id="${task.id}">
      <input type="checkbox" class="toggle mt-1 h-4 w-4" ${task.completed ? "checked" : ""} />
      <div class="flex-1">
        <div class="flex items-center gap-2">
          <span class="font-medium ${task.completed ? 'line-through text-gray-400' : ''}">${task.title}</span>
          <span class="text-xs rounded px-2 py-0.5 ${task.priority === 'high' ? 'bg-red-100 text-red-700' : task.priority === 'medium' ? 'bg-yellow-100 text-yellow-700' : 'bg-green-100 text-green-700'}">${task.priority}</span>
          ${task.due_date ? `<span class="text-xs text-gray-500">Due ${fmtDate(task.due_date)}</span>` : ''}
        </div>
        ${task.description ? `<div class="text-sm text-gray-600 ${task.completed ? 'line-through' : ''}">${task.description}</div>` : ''}
        <div class="mt-2 flex gap-2">
          <button class="edit text-indigo-600 hover:underline text-sm">Edit</button>
          <button class="delete text-rose-600 hover:underline text-sm">Delete</button>
        </div>
      </div>
    </li>
  `;
}

function render() {
  const list = document.getElementById("task-list");
  list.innerHTML = filteredTasks().map(taskItemTemplate).join("");
  updateCounter();
}

async function fetchTasks() {
  const res = await fetch(`${API_BASE}/tasks`);
  state.tasks = await res.json();
  render();
}

async function addTask(formData) {
  const payload = {
    title: formData.get("title"),
    description: formData.get("description") || null,
    priority: formData.get("priority"),
    due_date: formData.get("due_date") || null,
  };
  const res = await fetch(`${API_BASE}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    alert("Failed to add task");
    return;
  }
  const task = await res.json();
  state.tasks.unshift(task);
  render();
}

async function toggleTask(id) {
  const res = await fetch(`${API_BASE}/tasks/${id}/toggle`, { method: "POST" });
  if (!res.ok) return;
  const updated = await res.json();
  const idx = state.tasks.findIndex(t => t.id === id);
  if (idx !== -1) state.tasks[idx] = updated;
  render();
}

async function deleteTask(id) {
  const res = await fetch(`${API_BASE}/tasks/${id}`, { method: "DELETE" });
  if (!res.ok && res.status !== 204) return;
  state.tasks = state.tasks.filter(t => t.id !== id);
  render();
}

function promptEdit(task) {
  const title = prompt("Edit title", task.title);
  if (title === null) return null;
  const description = prompt("Edit description", task.description || "") ?? task.description;
  const priority = prompt("Priority (low, medium, high)", task.priority) || task.priority;
  const due_date = prompt("Due date (YYYY-MM-DD)", task.due_date || "") || null;
  return { title, description, priority, due_date };
}

async function editTask(id) {
  const task = state.tasks.find(t => t.id === id);
  if (!task) return;
  const updates = promptEdit(task);
  if (!updates) return;
  const res = await fetch(`${API_BASE}/tasks/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(updates),
  });
  if (!res.ok) return;
  const updated = await res.json();
  const idx = state.tasks.findIndex(t => t.id === id);
  if (idx !== -1) state.tasks[idx] = updated;
  render();
}

function setupEvents() {
  document.getElementById("task-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    const data = new FormData(form);
    await addTask(data);
    form.reset();
  });

  document.getElementById("task-list").addEventListener("click", async (e) => {
    const li = e.target.closest("li[data-id]");
    if (!li) return;
    const id = Number(li.getAttribute("data-id"));

    if (e.target.classList.contains("toggle")) {
      await toggleTask(id);
    } else if (e.target.classList.contains("delete")) {
      if (confirm("Delete this task?")) await deleteTask(id);
    } else if (e.target.classList.contains("edit")) {
      await editTask(id);
    }
  });

  Array.from(document.getElementsByClassName("filter-btn")).forEach(btn => {
    btn.addEventListener("click", () => {
      state.filter = btn.getAttribute("data-filter");
      render();
    });
  });
}

setupEvents();
fetchTasks();