const typeColors = {
  exam: "border-red-300/70 bg-red-50/10",
  assignment: "border-amber-300/70 bg-amber-50/10",
  general: "border-green-300/70 bg-green-50/10",
};

function deadlineBadge(deadlineIso) {
  if (!deadlineIso) return null;
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  const tomorrow = today + 24 * 60 * 60 * 1000;
  const d = new Date(deadlineIso);
  const day = new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
  if (day === today) return { label: "Due today", cls: "bg-rose-400/20 text-rose-200" };
  if (day === tomorrow) return { label: "Due tomorrow", cls: "bg-amber-400/20 text-amber-200" };
  return null;
}

export default function ScheduleBlock({ block }) {
  const color = typeColors[block.priority_type] || "border-neutral-600 bg-neutral-800";
  const overdue = block.task_status === "missed" || block.deadline_missed;
  const due = deadlineBadge(block.task_deadline);
  return (
    <div className={`mb-3 rounded-xl border p-3 shadow-sm ${overdue ? "border-rose-500/80 bg-rose-500/10" : color}`}>
      <p className="text-sm text-neutral-300">
        {block.start_time} - {block.end_time}
      </p>
      <p className={`font-semibold tracking-tight ${overdue ? "line-through text-neutral-300" : ""}`}>{block.task_title}</p>
      <div className="mt-2 flex flex-wrap gap-1.5">
        <span className="pill bg-neutral-700/70 text-neutral-200">{block.priority_type}</span>
        {due && <span className={`pill ${due.cls}`}>{due.label}</span>}
        {overdue && <span className="pill bg-rose-400/20 text-rose-200">Overdue</span>}
        {block.is_simulation && <span className="pill bg-yellow-600/20 text-yellow-300">Simulated</span>}
      </div>
    </div>
  );
}
