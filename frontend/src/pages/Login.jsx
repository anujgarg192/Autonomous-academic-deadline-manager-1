import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { user, login, register } = useAuth();
  const navigate = useNavigate();
  const [isRegister, setRegister] = useState(false);
  const [form, setForm] = useState({ username: "", password: "", available_hours: 6 });
  const [error, setError] = useState("");

  if (user) return <Navigate to="/dashboard" replace />;

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      if (isRegister) await register(form);
      else await login(form);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.error || "Something went wrong");
    }
  };

  return (
    <div className="grid min-h-screen place-items-center p-6">
      <form onSubmit={submit} className="w-full max-w-md space-y-3 rounded-2xl border border-neutral-800 bg-neutral-900/90 p-6 shadow-[0_8px_40px_rgba(0,0,0,0.35)]">
        <h1 className="text-2xl font-bold tracking-tight">{isRegister ? "Create account" : "Welcome back"}</h1>
        <p className="text-sm text-neutral-400">Plan smarter and stay ahead of deadlines.</p>
        {error && <p className="rounded bg-rose-400/20 p-2 text-sm text-rose-200">{error}</p>}
        <input className="input" placeholder="Username" onChange={(e) => setForm((p) => ({ ...p, username: e.target.value }))} />
        <input className="input" placeholder="Password" type="password" onChange={(e) => setForm((p) => ({ ...p, password: e.target.value }))} />
        {isRegister && (
          <input className="input" placeholder="Available hours/day" type="number" min={0.5} step={0.5} onChange={(e) => setForm((p) => ({ ...p, available_hours: Number(e.target.value) }))} />
        )}
        <button className="btn-primary w-full">{isRegister ? "Register" : "Login"}</button>
        <button type="button" onClick={() => setRegister((p) => !p)} className="w-full text-sm text-neutral-300 transition hover:text-white">
          {isRegister ? "Already have an account? Login" : "New here? Register"}
        </button>
      </form>
    </div>
  );
}
