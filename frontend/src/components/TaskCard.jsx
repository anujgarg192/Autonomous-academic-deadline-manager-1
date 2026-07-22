export default function TaskCard({ task, onComplete }) {
  const typeColor =
    task.priority_type === "exam"
      ? "bg-rose-300/20 text-rose-200"
      : task.priority_type === "assignment"
        ? "bg-amber-300/20 text-amber-200"
        : "bg-green-300/20 text-green-200";

  return (
    <div className="card p-4">
      <div className="flex items-start justify-between">
        <div>
          <div className="mb-1 flex items-center gap-2">
            <h3 className="text-lg font-semibold">{task.title}</h3>
            <span className={`pill ${typeColor}`}>{task.priority_type}</span>
          </div>
          <p className="text-sm text-neutral-400">
            Due {new Date(task.deadline).toLocaleString()} · {task.estimated_hours} hrs
          </p>
        </div>
        {task.status === "pending" && (
          <button
            onClick={() => onComplete(task.id)}
            className="btn-primary !px-3 !py-1.5"
          >
            Done
          </button>
        )}
      </div>
    </div>
  );
}
