import React, { useEffect, useState } from 'react'
import { api } from '../services/api'; import { Badge, tone, Empty } from '../components/ui'
const F = [['indication', 'Clinical indication', 2], ['technique', 'Imaging technique', 2], ['findings', 'Findings', 6], ['impression', 'Impression', 3], ['comparison', 'Comparison with previous studies', 2], ['reviewer_notes', 'Reviewer notes', 2]]
export default function Reports({ toast }) {
  const [list, setList] = useState([]), [studies, setStudies] = useState([]), [sid, setSid] = useState(''), [cur, setCur] = useState(null), [rev, setRev] = useState('Dr. Reviewer A (demo)')
  const load = () => { api('/reports').then(setList); api('/studies').then(x => { setStudies(x); if (!sid && x[0]) setSid(String(x[0].id)) }) }; useEffect(load, [])
  const gen = async () => { try { const r = await api('/reports', { method: 'POST', body: { study_id: +sid } }); setCur(r); load(); toast('Draft report generated') } catch (e) { toast(e.message, true) } }
  const save = async (extra = {}) => { try { const { id, study_id, created_at, updated_at, source, reviewer, ...body } = cur; setCur(await api('/reports/' + id, { method: 'PUT', body: { ...body, ...extra } })); load(); toast(extra.status ? 'Report ' + extra.status : 'Report saved') } catch (e) { toast(e.message, true) } }
  const print = async () => { const t = await (await fetch(`/api/reports/${cur.id}/text`)).text(); const w = window.open('', '_blank'); w.document.write('<pre style="font-family:monospace;white-space:pre-wrap">' + t.replace(/</g, '&lt;') + '</pre>'); w.print() }
  return <div className="space-y-3"><h1 className="text-xl font-semibold">Structured Radiology Reports</h1>
    <div className="card flex flex-wrap gap-2 items-center"><select className="inp !w-80" value={sid} onChange={e => setSid(e.target.value)}>{studies.map(s => <option key={s.id} value={s.id}>{s.study_uid} · {s.pid} · {s.modality} · {s.case_title || 'manual'}</option>)}</select><button className="btn" onClick={gen}>Generate draft report</button>
      <span className="text-xs text-mut">Drafts use documented educational case findings or your manual annotations only. No diagnosis is inferred from the image.</span></div>
    <div className="grid lg:grid-cols-3 gap-3"><div className="card max-h-[560px] overflow-auto"><div className="text-sm mb-2">Reports ({list.length})</div>{!list.length && <Empty text="No reports yet" />}
      {list.map(r => <div key={r.id} onClick={() => api('/reports/' + r.id).then(setCur)} className={`cursor-pointer border-t border-line py-2 text-sm ${cur?.id === r.id ? 'text-cyan2' : ''}`}>{r.study_uid} · {r.pid} <Badge c={tone(r.status)}>{r.status}</Badge><div className="text-xs text-mut">{r.updated_at}</div></div>)}</div>
      <div className="card lg:col-span-2">{!cur ? <Empty text="Select or generate a report" /> : <div className="space-y-2">
        <div className="flex items-center gap-2 text-sm"><Badge c={tone(cur.status)}>{cur.status}</Badge><span className="text-xs text-mut flex-1">Findings source: {cur.source}</span></div>
        {F.map(([k, l, n]) => <label key={k} className="block text-xs text-mut">{l}<textarea rows={n} className="inp mt-1" value={cur[k] || ''} onChange={e => setCur({ ...cur, [k]: e.target.value })} /></label>)}
        <div className="flex flex-wrap gap-2 items-center"><input className="inp !w-56" value={rev} onChange={e => setRev(e.target.value)} placeholder="Reviewer (demo)" />
          <button className="btn" onClick={() => save()}>Save</button><button className="btn2" onClick={() => save({ status: 'submitted' })}>Submit for review</button><button className="btn2" onClick={() => save({ status: 'approved', reviewer: rev })}>Approve</button><button className="btn2" onClick={() => save({ status: 'rejected', reviewer: rev })}>Reject</button>
          <a className="btn2" href={`/api/reports/${cur.id}/pdf`}>Download PDF</a><a className="btn2" href={`/api/reports/${cur.id}/text`}>Download text</a><button className="btn2" onClick={print}>Print</button></div>
        <p className="text-xs text-mut">Educational/research document. Not a clinical report.</p></div>}</div></div></div>
}
