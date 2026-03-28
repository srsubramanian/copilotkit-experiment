"use client";

import { CopilotSidebar } from "@copilotkit/react-ui";
import { useCopilotReadable } from "@copilotkit/react-core";
import { useState } from "react";

export default function Home() {
  const [tasks, setTasks] = useState([
    { id: 1, title: "Learn CopilotKit", done: false },
    { id: 2, title: "Build an AI app", done: false },
    { id: 3, title: "Ship to production", done: false },
  ]);

  useCopilotReadable({
    description: "The current list of tasks",
    value: tasks,
  });

  const toggleTask = (id: number) => {
    setTasks((prev) =>
      prev.map((t) => (t.id === id ? { ...t, done: !t.done } : t))
    );
  };

  return (
    <CopilotSidebar
      defaultOpen={true}
      instructions="You are a helpful assistant that can see the user's task list. Help them manage their tasks and answer questions."
      labels={{
        title: "Task Assistant",
        initial: "Hi! I can see your task list. How can I help?",
      }}
    >
      <main className="flex min-h-screen flex-col items-center justify-center p-8">
        <div className="w-full max-w-md">
          <h1 className="text-3xl font-bold mb-8 text-center">
            My Tasks
          </h1>
          <ul className="space-y-3">
            {tasks.map((task) => (
              <li
                key={task.id}
                className="flex items-center gap-3 p-3 rounded-lg border border-gray-200 hover:border-gray-300 transition-colors"
              >
                <input
                  type="checkbox"
                  checked={task.done}
                  onChange={() => toggleTask(task.id)}
                  className="w-5 h-5 rounded"
                />
                <span
                  className={`flex-1 ${
                    task.done ? "line-through text-gray-400" : ""
                  }`}
                >
                  {task.title}
                </span>
              </li>
            ))}
          </ul>
        </div>
      </main>
    </CopilotSidebar>
  );
}
