#!/usr/bin/env node
import path from "node:path";
import { addTask, completeTask, loadTasks, removeTask, saveTasks } from "./store.js";

const dataFile = path.resolve(process.env.TODO_FILE || "tasks.json");
const [command, ...rest] = process.argv.slice(2);

function main() {
  const tasks = loadTasks(dataFile);

  if (command === "add") {
    const updated = addTask(tasks, rest.join(" "));
    saveTasks(dataFile, updated);
    const created = updated[updated.length - 1];
    console.log(`Added #${created.id}: ${created.title}`);
    return;
  }

  if (command === "list") {
    if (tasks.length === 0) {
      console.log("No tasks.");
      return;
    }
    for (const t of tasks) {
      console.log(`[${t.done ? "x" : " "}] #${t.id} ${t.title}`);
    }
    return;
  }

  if (command === "done") {
    const updated = completeTask(tasks, rest[0]);
    saveTasks(dataFile, updated);
    console.log(`Completed #${Number(rest[0])}`);
    return;
  }

  if (command === "rm") {
    const updated = removeTask(tasks, rest[0]);
    saveTasks(dataFile, updated);
    console.log(`Removed #${Number(rest[0])}`);
    return;
  }

  console.error("Usage: node src/cli.js <add <title> | list | done <id> | rm <id>>");
  process.exitCode = 1;
}

try {
  main();
} catch (err) {
  console.error(err.message);
  process.exitCode = 1;
}
