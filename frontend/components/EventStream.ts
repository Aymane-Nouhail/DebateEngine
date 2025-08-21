export type StreamEvt = { node: string; event: string; payload?: any };

export function connectSSE(sessionId: string, onMessage: (evt: StreamEvt) => void) {
  const base = (process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000/api').replace(/\/$/, '');
  const url = `${base}/stream/${sessionId}`;
  const es = new EventSource(url);
  es.onmessage = (e) => {
    try { onMessage(JSON.parse(e.data)); } catch {}
  };
  return () => es.close();
}
