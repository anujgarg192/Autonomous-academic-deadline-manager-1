export default function OverloadBanner({ overload }) {
  if (!overload?.overloaded) return null;
  return (
    <div className="mb-4 rounded-xl border border-rose-300/60 bg-rose-200/10 p-4 text-rose-100 shadow-[0_6px_20px_rgba(190,24,93,0.15)]">
      <p className="font-semibold">Overload detected - {overload.hours_over} hrs over capacity</p>
      <p className="mt-1 text-sm text-rose-100/90">
        Consider postponing: {overload.postpone_suggestions?.join(", ") || "No suggestions"}
      </p>
    </div>
  );
}
