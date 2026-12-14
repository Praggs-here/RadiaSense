import React, { useEffect, useState } from 'react'
export const Kpi = ({ label, value, sub }) => <div className="card"><div className="text-xs text-mut">{label}</div><div className="text-2xl font-semibold">{value ?? 'n/a'}</div>{sub && <div className="text-xs text-mut">{sub}</div>}</div>
export const Badge = ({ c = 'slate', children }) => { const m = { green: 'bg-emerald-500/15 text-emerald-300', amber: 'bg-amber-500/15 text-amber-300', red: 'bg-red-500/15 text-red-300', slate: 'bg-slate-500/20 text-slate-300', cyan: 'bg-cyan-500/15 text-cyan-300' }; return <span className={`px-2 py-0.5 rounded-full text-xs ${m[c]}`}>{children}</span> }
export const tone = s => ({ completed: 'green', approved: 'green', pending: 'amber', draft: 'slate', under_review: 'cyan', submitted: 'cyan', info_requested: 'amber', rejected: 'red', critical: 'red', urgent: 'amber', routine: 'slate' }[s] || 'slate')
export const Spinner = () => <div className="p-10 text-center text-mut animate-pulse">Loading…</div>
export const Empty = ({ text }) => <div className="p-8 text-center text-mut border border-dashed border-line rounded-xl">{text}</div>
export function useToast() {
  const [t, setT] = useState(null)
  useEffect(() => { if (t) { const x = setTimeout(() => setT(null), 3500); return () => clearTimeout(x) } }, [t])
  return [t ? <div className={`fixed bottom-5 right-5 z-50 px-4 py-2 rounded-lg shadow-lg text-sm ${t.err ? 'bg-red-600' : 'bg-emerald-600'}`}>{t.msg}</div> : null, (msg, err = false) => setT({ msg, err })]
}
