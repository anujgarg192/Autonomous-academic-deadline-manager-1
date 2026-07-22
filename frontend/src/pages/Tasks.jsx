import { useEffect, useMemo, useState } from "react";
import api from "../api/axios";
import TaskModal from "../components/TaskModal";

export default function Tasks() {
  const [tasks, setTasks] = useState([]);
  const [showModal, setShowModal] = useState(false);

  const load = async () => {
    const res = await api.get("/api/tasks");
    setTasks(res.data);
  };

  useEffect(() => {
    load();
  }, []);

  const ranked = useMemo(
    () => [...tasks].sort((a, b) => (b.priority_score || 0) - (a.priority_score || 0)),
    [tasks]
  );

  return (
    <div className="mx-auto max-w-7xl p-6">
      <div className="mb-4 flex items-center justify-between">
        <h1 className="text-2xl font-semibold">All tasks</h1>
        <button onClick={() => setShowModal(true)} className="btn-muted">+ Add task</button>
      </div>
      <div className="overflow-x-auto rounded-2xl border border-neutral-800 bg-neutral-900/75">
        <table className="w-full min-w-[900px]">
          <thead className="bg-neutral-900/90">
            <tr className="text-left text-xs uppercase tracking-wide text-neutral-400">
              <th className="p-3">Title</th><th>Deadline</th><th>Hours</th><th>Type</th><th>Difficulty</th><th>Status</th><th>Score</th><th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {ranked.map((t, index) => (
              <tr key={t.id} className="border-t border-neutral-800 text-sm">
                <td className="p-3 font-semibold">{t.title}</td>
                <td className="text-neutral-300">{new Date(t.deadline).toLocaleString()}</td>
                <td className="font-semibold">{t.estimated_hours} hrs</td>
                <td>
                  <span className={`pill ${
                    t.priority_type === "exam"
                      ? "bg-rose-300/20 text-rose-200"
                      : t.priority_type === "assignment"
                        ? "bg-amber-300/20 text-amber-200"
                        : "bg-green-300/20 text-green-200"
                  }`}>
                    {t.priority_type}
                  </span>
                </td>
                <td className="capitalize">{t.difficulty}</td>
                <td>
                  <span className={`pill ${
                    t.status === "completed"
                      ? "bg-green-300/20 text-green-200"
                      : t.status === "missed"
                        ? "bg-rose-300/20 text-rose-200"
                        : "bg-sky-300/20 text-sky-200"
                  }`}>
                    {t.status}
                  </span>
                </td>
                <td className="text-sky-300">{t.status === "pending" ? `#${index + 1} · ${Number(t.priority_score || 0).toFixed(3)}` : "-"}</td>
                <td className="space-x-2 py-2">
                  {t.status === "pending" && (
                    <>
                      <button onClick={async () => { await api.patch(`/api/tasks/${t.id}/complete`); await load(); }} className="btn-muted !px-2.5 !py-1">Done</button>
                      <button onClick={async () => { await api.delete(`/api/tasks/${t.id}`); await load(); }} className="btn-muted !px-2.5 !py-1">Del</button>
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {showModal && (
        <TaskModal
          onClose={() => setShowModal(false)}
          onSave={async (payload) => {
            await api.post("/api/tasks", payload);
            setShowModal(false);
            await load();
          }}
          onParse={async (text) => {
            const res = await api.post("/api/tasks/parse", { text });
            return res.data;
          }}
        />
      )}
    </div>
  );
}
