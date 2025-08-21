'use client';
import { useCallback, useEffect, useState } from 'react';
import { DebatePanel } from '../components/DebatePanel';
import { SummaryCard } from '../components/SummaryCard';
import { connectSSE, StreamEvt } from '../components/EventStream';

export default function Page() {
  const [topic, setTopic] = useState('Should governments ban autonomous lethal drones?');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);

  const [pro, setPro] = useState<any[]>([]);
  const [con, setCon] = useState<any[]>([]);
  const [proStream, setProStream] = useState<string>("");
  const [conStream, setConStream] = useState<string>("");
  const [notes, setNotes] = useState<string[]>([]);
  const [notesStream, setNotesStream] = useState<string>("");
  const [summary, setSummary] = useState<string | undefined>(undefined);
  const [summaryStream, setSummaryStream] = useState<string>("");
  const [events, setEvents] = useState<StreamEvt[]>([]);

  const handleStart = useCallback(async () => {
    setLoading(true);
  setPro([]); setCon([]); setNotes([]); setSummary(undefined); setEvents([]);
  setProStream(""); setConStream(""); setNotesStream(""); setSummaryStream("");
  const base = (process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000/api').replace(/\/$/, '');
  const res = await fetch(`${base}/debate`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic, rounds: 2, temperature: 0.7, fact_check_top_k: 3 })
    });
    const data = await res.json();
    setSessionId(data.session_id);
    setLoading(false);
  }, [topic]);

  useEffect(() => {
    if (!sessionId) return;
    const disconnect = connectSSE(sessionId, (evt) => {
      setEvents(prev => [...prev, evt]);
      if (evt.node === 'ProAgent') {
        if (evt.event === 'token') setProStream(p => p + (evt.payload?.delta || ''));
        if (evt.event === 'end') { setPro(evt.payload.claims || []); setProStream(''); }
      }
      if (evt.node === 'ConAgent') {
        if (evt.event === 'token') setConStream(p => p + (evt.payload?.delta || ''));
        if (evt.event === 'end') { setCon(evt.payload.claims || []); setConStream(''); }
      }
      if (evt.node === 'Mediator') {
        if (evt.event === 'token') setNotesStream(p => p + (evt.payload?.delta || ''));
        if (evt.event === 'end') { setNotes(evt.payload.notes || []); setNotesStream(''); }
      }
      if (evt.node === 'Final') {
        if (evt.event === 'token') setSummaryStream(p => p + (evt.payload?.delta || ''));
        if (evt.event === 'end') { setSummary(evt.payload.summary || ''); setSummaryStream(''); }
      }
    });
    return () => disconnect();
  }, [sessionId]);

  return (
    <main className="min-h-screen p-6 sm:p-10 space-y-6 max-w-6xl mx-auto">
      <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight">LangGraph Debate Engine</h1>
      <div className="card">
        <label className="text-sm font-medium">Topic</label>
        <input value={topic} onChange={e=>setTopic(e.target.value)} className="mt-2 w-full rounded-xl border p-3 bg-white/70 dark:bg-neutral-900/70" placeholder="Enter a nuanced topic…" />
        <button onClick={handleStart} disabled={loading} className="mt-3 px-4 py-2 rounded-xl bg-black text-white disabled:opacity-50">{loading ? 'Starting…' : 'Start Debate'}</button>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <DebatePanel title="Pro Side" items={pro} side="pro" streamingRaw={proStream} loading={loading} />
        <DebatePanel title="Con Side" items={con} side="con" streamingRaw={conStream} loading={loading} />
      </div>

      <div className="card w-full">
        <div className="badge mb-3 border-amber-500 text-amber-600 dark:text-amber-300">Mediator Notes</div>
        {notes.length ? (
          <ul className="list-disc ml-4 space-y-1 text-sm">
            {notes.map((n, i) => <li key={i}>{n}</li>)}
          </ul>
        ) : notesStream ? (
          <pre className="text-xs font-mono whitespace-pre-wrap opacity-70 animate-pulse">{notesStream}</pre>
        ) : <div className="opacity-60 text-sm">Awaiting notes…</div>}
      </div>

      {summary ? (
        <SummaryCard markdown={summary} />
      ) : summaryStream ? (
        <div className="card w-full">
          <div className="badge mb-3 border-blue-500 text-blue-600 dark:text-blue-300">Mediator Synthesis</div>
          <pre className="text-xs font-mono whitespace-pre-wrap opacity-70 animate-pulse">{summaryStream}</pre>
        </div>
      ) : (
        <SummaryCard markdown={undefined} />
      )}

      <div className="card">
        <div className="badge mb-3 border-neutral-300 text-neutral-600">Event Stream (debug)</div>
        <pre className="text-xs whitespace-pre-wrap opacity-80 max-h-80 overflow-auto">{JSON.stringify(events, null, 2)}</pre>
      </div>
    </main>
  );
}
