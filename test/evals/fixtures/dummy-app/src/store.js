import fs from "node:fs";

export function loadTasks(filePath) {
  if (!fs.existsSync(filePath)) {
    return [];
  }
  const raw = fs.readFileSync(filePath, "utf8").trim();
  return raw ? JSON.parse(raw) : [];
}

export function saveTasks(filePath, tasks) {
  fs.writeFileSync(filePath, `${JSON.stringify(tasks, null, 2)}\n`, "utf8");
}

export function addTask(tasks, title) {
  const clean = String(title ?? "").trim();
  if (!clean) {
    throw new Error("Task title cannot be empty");
  }
  const nextId = tasks.reduce((max, t) => Math.max(max, t.id), 0) + 1;
  const task = { id: nextId, title: clean, done: false };
  return [...tasks, task];
}

export function completeTask(tasks, id) {
  const targetId = Number(id);
  const found = tasks.some((t) => t.id === targetId);
  if (!found) {
    throw new Error(`Task #${targetId} not found`);
  }
  return tasks.map((t) => (t.id === targetId ? { ...t, done: true } : t));
}

export function removeTask(tasks, id) {
  const targetId = Number(id);
  const next = tasks.filter((t) => t.id !== targetId);
  if (next.length === tasks.length) {
    throw new Error(`Task #${targetId} not found`);
  }
  return next;
}
