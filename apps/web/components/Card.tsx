export function Card({ children }: { children: React.ReactNode }) {
  return <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-4 shadow-sm">{children}</div>;
}
