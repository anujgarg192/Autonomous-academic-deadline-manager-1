import { useEffect, useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import api from "../api/axios";

export default function Analytics() {
  const [rows, setRows] = useState([]);

  useEffect(() => {
    api.get("/api/analytics").then((res) => setRows(res.data || []));
  }, []);

  const stats = useMemo(() => {
    const completed = rows.reduce((s, r) => s + r.tasks_completed, 0);
    const missed = rows.reduce((s, r) => s + r.tasks_missed, 0);
    const total = completed + missed || 1;
    return {
      completed,
      missed,
      productivity: Math.round((completed / total) * 100),
    };
  }, [rows]);

  return (
    <div className="mx-auto max-w-7xl space-y-4 p-6">
      <h1 className="text-3xl font-semibold">Productivity analytics - last 7 days</h1>
      <div className="grid gap-4 md:grid-cols-4">
        <div className="card p-4"><p className="text-sm text-neutral-400">Overall productivity</p><p className="text-4xl font-bold text-green-400">{stats.productivity}%</p></div>
        <div className="card p-4"><p className="text-sm text-neutral-400">Tasks completed</p><p className="text-4xl font-bold">{stats.completed}</p></div>
        <div className="card p-4"><p className="text-sm text-neutral-400">Tasks missed</p><p className="text-4xl font-bold text-rose-300">{stats.missed}</p></div>
        <div className="card p-4"><p className="text-sm text-neutral-400">Best day</p><p className="text-4xl font-bold">-</p></div>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <div className="card h-80 p-3">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rows}>
              <CartesianGrid strokeDasharray="3 3" stroke="#444" />
              <XAxis dataKey="date" stroke="#aaa" />
              <YAxis stroke="#aaa" />
              <Tooltip contentStyle={{ background: "#111827", border: "1px solid #374151", borderRadius: "8px" }} />
              <Legend />
              <Bar dataKey="tasks_completed" fill="#2563eb" name="Completed" />
              <Bar dataKey="tasks_missed" fill="#fb7185" name="Missed" />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="card h-80 p-3">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={rows}>
              <CartesianGrid strokeDasharray="3 3" stroke="#444" />
              <XAxis dataKey="date" stroke="#aaa" />
              <YAxis stroke="#aaa" />
              <Tooltip contentStyle={{ background: "#111827", border: "1px solid #374151", borderRadius: "8px" }} />
              <Legend />
              <Line type="monotone" dataKey="hours_scheduled" stroke="#2563eb" name="Scheduled" />
              <Line type="monotone" dataKey="hours_completed" stroke="#a3bffa" name="Completed" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
