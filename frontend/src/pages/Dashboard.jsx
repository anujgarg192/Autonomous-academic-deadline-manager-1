import { useEffect, useState } from "react";
import api from "../api/axios";
import DailyBriefing from "../components/DailyBriefing";
import OverloadBanner from "../components/OverloadBanner";
import TaskCard from "../components/TaskCard";

export default function Dashboard() {
  const [data, setData] = useState({ tasks: [], today_schedule: [] });
  const [briefing, setBriefing] = useState("Loading briefing...");

  const load = async () => {
    const scheduleRes = await api.get("/api/schedule/today");
    setData(scheduleRes.data);
    const briefingRes = await api.get("/api/llm/briefing");
    setBriefing(briefingRes.data.briefing);
  };

  useEffect(() => {
    load();
  }, []);

  const completeTask = async (taskId) => {
    await api.patch(`/api/tasks/${taskId}/complete`);
    await load();
  };

  return (
    <div className="mx-auto max-w-7xl space-y-5 p-6">
      <OverloadBanner overload={data} />
      <DailyBriefing text={briefing} />
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="card p-5"><p className="text-sm text-neutral-400">Tasks today</p><p className="text-4xl font-bold">{data.today_schedule?.length || 0}</p></div>
        <div className="card p-5"><p className="text-sm text-neutral-400">Total pending</p><p className="text-4xl font-bold">{data.tasks?.filter((t) => t.status === "pending").length || 0}</p></div>
        <div className="card p-5">
          <p className="text-sm text-neutral-400">Hours today</p>
          <p className="text-4xl font-bold">
            {(data.today_schedule || []).reduce((sum, b) => {
              const [sh, sm] = b.start_time.split(":").map(Number);
              const [eh, em] = b.end_time.split(":").map(Number);
              return sum + (eh * 60 + em - (sh * 60 + sm)) / 60;
            }, 0)}
          </p>
        </div>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <div className="space-y-3">
          <h2 className="text-xl font-semibold">Pending tasks</h2>
          {(data.tasks || []).map((task) => (
            <TaskCard key={task.id} task={task} onComplete={completeTask} />
          ))}
        </div>
        <div className="space-y-3">
          <h2 className="text-xl font-semibold">Today's schedule</h2>
          {(data.today_schedule || []).length ? (
            (data.today_schedule || []).map((block, idx) => (
              <div key={`${block.task_id}-${idx}`} className="card p-4">
                <p className="text-sm text-neutral-400">{block.start_time} - {block.end_time}</p>
                <p className="text-lg font-semibold">{block.task_title}</p>
              </div>
            ))
          ) : (
            <div className="card p-5 text-neutral-400">No schedule blocks for today.</div>
          )}
        </div>
      </div>
    </div>
  );
}
