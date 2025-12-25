"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { apiGet, apiPost } from "../lib/api";
import { Card } from "../components/Card";
import { Badge } from "../components/Badge";

type Case = { id: number; name: string; description: string; created_at: string };

export default function HomePage() {
  const [cases, setCases] = useState<Case[]>([]);
  const [name, setName] = useState("Demo Case");
  const [description, setDescription] = useState("Purple team demo case");
  const [err, setErr] = useState<string | null>(null);

  async function refresh() {
    setErr(null);
    const data = await apiGet<Case[]>("/cases");
    setCases(data);
  }

  useEffect(() => {
    refresh().catch((e) => setErr(String(e)));
  }, []);

  async function createCase() {
    setErr(null);
    try {
      const c = await apiPost<Case>("/cases", { name, description });
      setCases((prev) => [c, ...prev]);
    } catch (e: any) {
      setErr(String(e));
    }
  }

  return (
    <div className="grid gap-6">
      <Card>
        <div className="mb-2 flex items-center gap-2">
          <div className="text-lg font-semibold">Cases</div>
          <Badge>{cases.length} total</Badge>
        </div>

        <div className="grid gap-2 md:grid-cols-3">
          <input
            className="rounded-xl border border-slate-800 bg-slate-950 px-3 py-2 text-sm"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Case name"
          />
          <input
            className="rounded-xl border border-slate-800 bg-slate-950 px-3 py-2 text-sm"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Description"
          />
          <button
            className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm hover:bg-slate-800"
            onClick={createCase}
          >
            Create case
          </button>
        </div>

        {err && <div className="mt-3 text-sm text-red-300">{err}</div>}
      </Card>

      <div className="grid gap-3">
        {cases.map((c) => (
          <Link key={c.id} href={`/cases/${c.id}`}>
            <Card>
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">{c.name}</div>
                  <div className="text-sm text-slate-400">{c.description}</div>
                </div>
                <Badge>Open</Badge>
              </div>
            </Card>
          </Link>
        ))}
        {cases.length === 0 && (
          <div className="text-sm text-slate-400">
            No cases yet. Create one, then upload a demo evidence zip from <code className="text-slate-200">datasets/</code>.
          </div>
        )}
      </div>
    </div>
  );
}
