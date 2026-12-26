import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { addTask, completeTask, loadTasks, removeTask, saveTasks } from "../src/store.js";

test("addTask appends a new task with incrementing id", () => {
  const first = addTask([], "Write tests");
  const second = addTask(first, "Ship release");
  assert.equal(second.length, 2);
  assert.deepEqual(second[0], { id: 1, title: "Write tests", done: false });
  assert.deepEqual(second[1], { id: 2, title: "Ship release", done: false });
});

test("addTask rejects empty titles", () => {
  assert.throws(() => addTask([], "   "), /cannot be empty/);
});

test("completeTask marks an existing task done", () => {
  const tasks = addTask([], "Review PR");
  const updated = completeTask(tasks, 1);
  assert.equal(updated[0].done, true);
  assert.throws(() => completeTask(tasks, 99), /not found/);
});

test("removeTask deletes an existing task", () => {
  const tasks = addTask(addTask([], "One"), "Two");
  const updated = removeTask(tasks, 1);
  assert.equal(updated.length, 1);
  assert.equal(updated[0].id, 2);
  assert.throws(() => removeTask(tasks, 99), /not found/);
});

test("saveTasks and loadTasks round-trip JSON", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "tiny-todo-"));
  const file = path.join(dir, "tasks.json");
  try {
    const tasks = addTask([], "Persisted task");
    saveTasks(file, tasks);
    assert.deepEqual(loadTasks(file), tasks);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
