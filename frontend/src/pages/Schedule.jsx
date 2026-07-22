import { useEffect, useMemo, useState } from "react";
import api from "../api/axios";
import ScheduleBlock from "../components/ScheduleBlock";
import SimulationBanner from "../components/SimulationBanner";

export default function Schedule() {
  const [schedule, setSchedule] = useState([]);
  const [simulation, setSimulation] = useState(null);
  const [availableHours, setAvailableHours] = useState(6);
  const [showSimulationPanel, setShowSimulationPanel] = useState(false);

  const load = async () => {
    const [scheduleRes, meRes] = await Promise.all([api.get("/api/schedule/week"), api.get("/api/auth/me")]);
    setSchedule(scheduleRes.data.schedule || []);
    setAvailableHours(meRes.data.available_hours || 6);
  };

  useEffect(() => {
    load();
  }, []);

  const grouped = useMemo(() => {
    const src = simulation || schedule;
    return src.reduce((acc, block) => {
      if (!acc[block.scheduled_date]) acc[block.scheduled_date] = [];
      acc[block.scheduled_date].push(block);
      return acc;
    }, {});
  }, [schedule, simulation]);

  const runSimulation = async (mode) => {
    let payload = { mode };
    if (mode === "reduce_hours") payload.available_hours = 4;
    if (mode === "add_task") {
      payload = {
        mode,
        title: "Networks quiz",
        deadline: new Date(Date.now() + 2 * 24 * 3600 * 1000).toISOString().slice(0, 16),
        estimated_hours: 2.5,
        priority_type: "assignment",
        difficulty: "hard",
      };
    }
    const res = await api.post("/api/schedule/simulate", payload);
    setSimulation(res.data.schedule || []);
  };

  const weekDays = useMemo(() => {
    const start = new Date();
    start.setHours(0, 0, 0, 0);
    return Array.from({ length: 7 }).map((_, i) => {
      const d = new Date(start);
      d.setDate(start.getDate() + i);
      return d;
    });
  }, []);

  const hoursForDay = (dateKey) =>
    (grouped[dateKey] || []).reduce((sum, b) => {
      const [sh, sm] = b.start_time.split(":").map(Number);
      const [eh, em] = b.end_time.split(":").map(Number);
      return sum + (eh * 60 + em - (sh * 60 + sm)) / 60;
    }, 0);

  return (
    <div className="mx-auto max-w-7xl p-6">
      <SimulationBanner active={Boolean(simulation)} onExit={() => setSimulation(null)} />
      <div className="mb-4 flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Weekly schedule</h1>
        <button className="btn-muted" onClick={() => setShowSimulationPanel((v) => !v)}>
          {showSimulationPanel ? "Hide simulation" : "What-if simulation"}
        </button>
      </div>
      <div className="grid gap-4 lg:grid-cols-[1fr_320px]">
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {weekDays.map((dateObj, i) => {
            const dateKey = dateObj.toISOString().slice(0, 10);
            const blocks = grouped[dateKey] || [];
            const hours = hoursForDay(dateKey);
            const usedPercent = Math.min((hours / Math.max(availableHours, 0.5)) * 100, 100);
            const dayLabel = dateObj.toLocaleDateString(undefined, { weekday: "short" });
            const dateLabel = dateObj.toLocaleDateString(undefined, { day: "numeric", month: "short" });
            return (
              <div key={dateKey} className="card p-3">
                <div className="mb-2 flex items-center justify-between">
                  <p className="font-semibold">{dayLabel}</p>
                  <span className="text-sm text-neutral-400">{dateLabel}</span>
                </div>
                <p className="text-xs text-neutral-400">
                  {i === 0 ? "Today" : dayLabel} · {hours.toFixed(1)}h scheduled / {availableHours}h available
                </p>
                <div className="mt-2 h-2 overflow-hidden rounded-full bg-neutral-800">
                  <div className="h-full rounded-full bg-blue-500" style={{ width: `${usedPercent}%` }} />
                </div>
                <div className="mt-3">
                  {blocks.length ? (
                    blocks.map((block, idx) => <ScheduleBlock key={`${dateKey}-${idx}`} block={block} />)
                  ) : (
                    <div className="rounded-lg border border-neutral-800 bg-neutral-900/70 px-3 py-4 text-sm text-neutral-400">
                      No tasks
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
        {showSimulationPanel && (
          <div className="card h-fit p-4">
            <p className="mb-3 text-lg font-semibold">What-if simulation</p>
            <p className="mb-4 text-sm text-neutral-400">Preview impact without saving to your real schedule.</p>
            <div className="grid gap-2">
              <button onClick={() => runSimulation("add_task")} className="btn-muted text-left">Add a task</button>
              <button onClick={() => runSimulation("skip_day")} className="btn-muted text-left">Skip a day</button>
              <button onClick={() => runSimulation("reduce_hours")} className="btn-muted text-left">Reduce hours</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
