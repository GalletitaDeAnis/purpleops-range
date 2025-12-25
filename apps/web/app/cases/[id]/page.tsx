"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { apiGet, apiUpload } from "../../../lib/api";
import { Card } from "../../../components/Card";
import { Badge } from "../../../components/Badge";

type Case = { id: number; name: string; description: string; created_at: string };
type Event = { id: number; timestamp: string; host: string; user: string; source: string; event_type: string; details: any };
type Finding = { id: number; rule_id: string; title: string; severity: string; confidence: number; rationale: string; matched_event_ids: number[]; created_at: string };

export default function CasePage({ params }: { params: { id: string } }) {
  const caseId = Number(params.id);
  const [caze, setCaze] = useState<Case | null>(null);
  const [events, setEvents] = useState<Event[]>([]);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [err, setErr] = useState<string | null>(null);

  async function refresh() {
    setErr(null);
    const [c, e, f] = await Promise.all([
      apiGet<Case>(`/cases/${caseId}`),
      apiGet<Event[]>(`/cases/${caseId}/events?limit=1000`),
      apiGet<Finding[]>(`/cases/${caseId}/findings`),
    ]);
    setCaze(c);
    setEvents(e);
    setFindings(f);
  }

  useEffect(() => {
    refresh().catch((e) => setErr(String(e)));
    const t = setInterval(() => refresh().catch(() => {}), 2500);
    return () => clearInterval(t);
  }, []);

  async function onUpload(file: File) {
    setErr(null);
    try {
      await apiUpload(`/cases/${caseId}/evidence`, file);
      // worker will process async; refresh loop will pick it up
    } catch (e: any) {
      setErr(String(e));
    }
  }

  return (
    <div className="grid gap-6">
      <div className="flex items-center justify-between">
        <Link className="text-sm" href="/">← Back</Link>
        <div className="text-sm text-slate-400">Auto-refreshing</div>
      </div>

      <Card>
        <div className="flex items-start justify-between gap-3">
          <div>
            <div className="text-xl font-semibold">{caze?.name ?? "Loading..."}</div>
            <div className="text-sm text-slate-400">{caze?.description}</div>
          </div>
          <Badge>Case #{caseId}</Badge>
        </div>

        <div className="mt-4">
          <label className="text-sm text-slate-300">Upload evidence zip</label>
          <input
            className="mt-2 block w-full cursor-pointer rounded-xl border border-slate-800 bg-slate-950 px-3 py-2 text-sm"
            type="file"
            accept=".zip"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) onUpload(f);
            }}
          />
          <div className="mt-2 text-xs text-slate-500">
            Tip: run <code className="text-slate-200">make demo</code> and upload something from <code className="text-slate-200">datasets/</code>.
          </div>
        </div>

        {err && <div className="mt-3 text-sm text-red-300">{err}</div>}
      </Card>

      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <div className="mb-2 flex items-center gap-2">
            <div className="text-lg font-semibold">Findings</div>
            <Badge>{findings.length}</Badge>
          </div>
          <div className="grid gap-3">
            {findings.map((f) => (
              <div key={f.id} className="rounded-xl border border-slate-800 bg-slate-950/40 p-3">
                <div className="flex items-center justify-between">
                  <div className="font-medium">{f.title}</div>
                  <Badge>{f.severity}</Badge>
                </div>
                <div className="mt-1 text-xs text-slate-500">Rule: {f.rule_id} · Confidence: {(f.confidence * 100).toFixed(0)}%</div>
                <div className="mt-2 text-sm text-slate-200 whitespace-pre-wrap">{f.rationale}</div>
                <div className="mt-2 text-xs text-slate-500">
                  Matched events: {f.matched_event_ids.slice(0, 12).join(", ")}{f.matched_event_ids.length > 12 ? "…" : ""}
                </div>
              </div>
            ))}
            {findings.length === 0 && <div className="text-sm text-slate-400">No findings yet (or still processing).</div>}
          </div>
        </Card>

        <Card>
          <div className="mb-2 flex items-center gap-2">
            <div className="text-lg font-semibold">Timeline</div>
            <Badge>{events.length}</Badge>
          </div>
          <div className="max-h-[520px] overflow-auto rounded-xl border border-slate-800">
            <table className="w-full text-left text-xs">
              <thead className="sticky top-0 bg-slate-950">
                <tr className="text-slate-400">
                  <th className="p-2">Time</th>
                  <th className="p-2">Host</th>
                  <th className="p-2">User</th>
                  <th className="p-2">Type</th>
                </tr>
              </thead>
              <tbody>
                {events.map((e) => (
                  <tr key={e.id} className="border-t border-slate-800 hover:bg-slate-900/40">
                    <td className="p-2 whitespace-nowrap">{new Date(e.timestamp).toLocaleString()}</td>
                    <td className="p-2">{e.host}</td>
                    <td className="p-2">{e.user}</td>
                    <td className="p-2">
                      <span className="text-slate-200">{e.event_type}</span>
                      <div className="text-[11px] text-slate-500 truncate max-w-[320px]">{JSON.stringify(e.details)}</div>
                    </td>
                  </tr>
                ))}
                {events.length === 0 && (
                  <tr>
                    <td className="p-3 text-sm text-slate-400" colSpan={4}>
                      No events yet. Upload evidence to populate timeline.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </Card>
      </div>
    </div>
  );
}
