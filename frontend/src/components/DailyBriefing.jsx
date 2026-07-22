export default function DailyBriefing({ text }) {
  return (
    <div className="card p-6">
      <div className="mb-3 flex items-center gap-2">
        <p className="text-lg font-semibold">Today's briefing</p>
        <span className="pill bg-blue-400/15 text-blue-300">AI generated</span>
      </div>
      <p className="text-lg leading-relaxed">{text}</p>
    </div>
  );
}
