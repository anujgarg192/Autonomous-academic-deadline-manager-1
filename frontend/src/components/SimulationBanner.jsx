export default function SimulationBanner({ active, onExit }) {
  if (!active) return null;
  return (
    <div className="mb-4 flex items-center justify-between rounded-xl border border-yellow-400/50 bg-yellow-100/10 p-4 text-yellow-100">
      <p>
        <span className="font-semibold">Simulation mode active.</span> Changes are not saved.
      </p>
      <button onClick={onExit} className="rounded-lg bg-yellow-700 px-3 py-1.5 text-sm font-medium transition hover:bg-yellow-600">
        Exit simulation
      </button>
    </div>
  );
}
