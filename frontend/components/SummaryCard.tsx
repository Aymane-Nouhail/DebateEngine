'use client';

export function SummaryCard({ markdown }: { markdown?: string }) {
  return (
    <div className="card w-full">
      <div className="badge mb-3 border-blue-500 text-blue-600 dark:text-blue-300">Mediator Synthesis</div>
      {markdown ? (
        <article className="prose dark:prose-invert max-w-none" dangerouslySetInnerHTML={{ __html: toHTML(markdown) }} />
      ) : (
        <div className="opacity-60 text-sm">Awaiting final synthesis…</div>
      )}
    </div>
  );
}

// Lightweight markdown -> HTML (for demo). Swap for a proper renderer if you prefer.
function toHTML(md: string) {
  return md
    .replace(/^# (.*$)/gim, '<h1>$1</h1>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/\*\*(.*)\*\*/gim, '<b>$1</b>')
    .replace(/\*(.*)\*/gim, '<i>$1</i>')
    .replace(/^\- (.*$)/gim, '<li>$1</li>')
    .replace(/\n/g, '<br/>' );
}
