import { useState } from "react";

const initial = {
  title: "",
  deadline: "",
  estimated_hours: 2,
  priority_type: "general",
  difficulty: "medium",
};

export default function TaskModal({ onClose, onSave, onParse }) {
  const [isAiMode, setAiMode] = useState(false);
  const [nlInput, setNlInput] = useState("");
  const [form, setForm] = useState(initial);
  const [error, setError] = useState("");

  const updateField = (key, value) => setForm((prev) => ({ ...prev, [key]: value }));

  const toLocalInputValue = (date) => {
    const d = new Date(date);
    d.setSeconds(0, 0);
    const tzOffset = d.getTimezoneOffset() * 60000;
    return new Date(d.getTime() - tzOffset).toISOString().slice(0, 16);
  };

  const setDeadlinePreset = (preset) => {
    const now = new Date();
    let target = new Date(now);

    if (preset === "today_end") {
      target.setHours(23, 59, 0, 0);
    } else if (preset === "tomorrow_6pm") {
      target.setDate(target.getDate() + 1);
      target.setHours(18, 0, 0, 0);
    } else if (preset === "plus_2h") {
      target = new Date(now.getTime() + 2 * 60 * 60 * 1000);
    }

    updateField("deadline", toLocalInputValue(target));
  };

  const saveManualTask = async () => {
    setError("");
    if (!form.title.trim()) return setError("Task title is required.");
    if (!form.deadline) return setError("Please choose a deadline date and time.");
    if (Number(form.estimated_hours) < 0.5) return setError("Estimated hours must be at least 0.5.");

    // Ensure backend gets complete ISO-like datetime with seconds.
    const payload = {
      ...form,
      title: form.title.trim(),
      estimated_hours: Number(form.estimated_hours),
      deadline: form.deadline.length === 16 ? `${form.deadline}:00` : form.deadline,
    };
    await onSave(payload);
  };

  return (
    <div className="fixed inset-0 z-30 grid place-items-center bg-black/60 p-4">
      <div className="w-full max-w-xl rounded-xl border border-neutral-700 bg-neutral-900 p-5">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-xl font-semibold">Add task</h3>
          <button onClick={onClose} className="btn-muted !px-2 !py-1">X</button>
        </div>
        <div className="mb-4 flex gap-2">
          <button onClick={() => setAiMode(false)} className={`rounded-lg px-3 py-2 ${!isAiMode ? "bg-neutral-700" : "bg-neutral-800"}`}>Manual</button>
          <button onClick={() => setAiMode(true)} className={`rounded-lg px-3 py-2 ${isAiMode ? "bg-neutral-700" : "bg-neutral-800"}`}>AI input</button>
        </div>
        {error && <p className="mb-3 rounded-lg bg-rose-400/20 px-3 py-2 text-sm text-rose-200">{error}</p>}
        {isAiMode && (
          <div className="mb-4">
            <textarea
              value={nlInput}
              onChange={(e) => setNlInput(e.target.value)}
              className="input"
              rows={3}
              placeholder="Finish OS exam prep by tonight 11pm, 5 hours, hard, exam"
            />
            <button
              onClick={async () => setForm(await onParse(nlInput))}
              className="mt-2 rounded-lg bg-yellow-600 px-3 py-2 text-sm font-medium hover:bg-yellow-500"
            >
              Parse
            </button>
          </div>
        )}
        <div className="grid gap-3">
          <label className="text-sm text-neutral-300">
            Task title
            <input
              value={form.title}
              onChange={(e) => updateField("title", e.target.value)}
              placeholder="e.g. DAA Assignment"
              className="input mt-1"
            />
          </label>

          <label className="text-sm text-neutral-300">
            Deadline
            <input
              value={form.deadline}
              onChange={(e) => updateField("deadline", e.target.value)}
              type="datetime-local"
              className="input mt-1"
            />
            <div className="mt-2 flex flex-wrap gap-2">
              <button type="button" onClick={() => setDeadlinePreset("today_end")} className="btn-muted !px-2.5 !py-1.5">
                Today 11:59 PM
              </button>
              <button type="button" onClick={() => setDeadlinePreset("tomorrow_6pm")} className="btn-muted !px-2.5 !py-1.5">
                Tomorrow 6:00 PM
              </button>
              <button type="button" onClick={() => setDeadlinePreset("plus_2h")} className="btn-muted !px-2.5 !py-1.5">
                +2 hours
              </button>
            </div>
            <span className="mt-1 block text-xs text-neutral-500">Pick exact due date and time.</span>
          </label>

          <label className="text-sm text-neutral-300">
            Estimated study hours
            <input
              value={form.estimated_hours}
              onChange={(e) => updateField("estimated_hours", Number(e.target.value))}
              type="number"
              min={0.5}
              step={0.5}
              className="input mt-1"
            />
            <span className="mt-1 block text-xs text-neutral-500">Minimum is 0.5 hours.</span>
          </label>

          <label className="text-sm text-neutral-300">
            Task type
            <select value={form.priority_type} onChange={(e) => updateField("priority_type", e.target.value)} className="input mt-1">
            <option value="exam">exam</option>
            <option value="assignment">assignment</option>
            <option value="general">general</option>
          </select>
          </label>

          <label className="text-sm text-neutral-300">
            Difficulty
            <select value={form.difficulty} onChange={(e) => updateField("difficulty", e.target.value)} className="input mt-1">
            <option value="easy">easy</option>
            <option value="medium">medium</option>
            <option value="hard">hard</option>
          </select>
          </label>

          <button onClick={saveManualTask} className="btn-primary">Save task</button>
        </div>
      </div>
    </div>
  );
}
