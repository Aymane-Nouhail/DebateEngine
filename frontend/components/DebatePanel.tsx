'use client';
import { useMemo } from 'react';
import clsx from 'clsx';

interface DebatePanelProps {
  title: string;
  items: any[];
  side: 'pro' | 'con';
  streamingRaw?: string; // live token buffer prior to JSON parse
  loading?: boolean;
}

export function DebatePanel({ title, items, side, streamingRaw, loading }: DebatePanelProps) {
  const color = side === 'pro' ? 'emerald' : 'rose';
  const showStreamingPlaceholder = (!items || items.length === 0) && streamingRaw;
  return (
    <div className="card w-full">
      <div className={clsx('badge mb-3 border-'+color+'-500 text-'+color+'-600 dark:text-'+color+'-300')}>{title}</div>
      {showStreamingPlaceholder && (
        <div className="text-xs font-mono whitespace-pre-wrap opacity-70 mb-3 animate-pulse">
          {streamingRaw}
        </div>
      )}
      <ul className="space-y-2">
        {items?.map((it, idx) => (
          <li key={idx} className="p-3 rounded-xl border border-neutral-200/60 dark:border-neutral-800">
            <div className="text-sm font-medium">{it.claim}</div>
            <div className="mt-2 text-xs opacity-70">Confidence: {(it.confidence ?? 0.6).toFixed(2)} · Status: {it.status ?? 'unverified'}</div>
            {it.evidence && it.evidence.length > 0 && (
              <details className="mt-2 text-xs opacity-80">
                <summary>Evidence</summary>
                <ul className="list-disc ml-4 mt-1 space-y-1">
                  {it.evidence.slice(0,3).map((ev: string, i: number) => <li key={i}>{ev}</li>)}
                </ul>
              </details>
            )}
          </li>
        ))}
      </ul>
      {loading && !showStreamingPlaceholder && items.length === 0 && (
        <div className="mt-2 text-xs opacity-50">Waiting for first tokens…</div>
      )}
    </div>
  );
}
