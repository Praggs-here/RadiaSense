import React, { useEffect, useState } from 'react'
import { api } from '../services/api'; import { Badge, tone } from '../components/ui'
const REV = ['Dr. Reviewer A (demo)', 'Dr. Reviewer B (demo)', 'Dr. Reviewer C (demo)']
export default function Review({ toast, openStudy }) {
  const [rows, setRows] = useState([]), [fm, setFm] = useState(''), [fp, setFp] = useState(''), [fs, setFs] = useState(''), [notes, setNotes] = useState({})
  const load = () => api('/reviews').then(setRows); useEffect(() => { load() }, [])
  const act = async (id, body) => { try { await api('/reviews/' + id, { method: 'PATCH', body }); toast('Updated'); load() } catch (e) { toast(e.message, true) } }
  const v = rows.filter(r => (!fm || r.modality === fm) && (!fp || r.priority === fp) && (!fs || r.review_status === fs))
  return <div className="space-y-3"><div className="flex gap-2 items-center"><h1 className="text-xl font-semibold flex-1">Radiologist Review Queue <span className="text-xs text-mut">(demonstration reviewers)</span></h1>
    <select className="inp !w-32" value={fm} onChange={e => setFm(e.target.value)}><option value="">Modality</option><option>XR</option><option>MRI</option></select><select className="inp !w-32" value={fp} onChange={e => setFp(e.target.value)}><option value="">Priority</option><option>routine</option><option>urgent</option><option>critical</option></select>
    <select className="inp !w-40" value={fs} onChange={e => setFs(e.target.value)}><option value="">Status</option>{['pending', 'under_review', 'info_requested', 'completed', 'rejected'].map(s => <option key={s}>{s}</option>)}</select></div>
    <div className="card p-0 overflow-x-auto"><table className="w-full text-sm"><thead><tr>{['Study', 'Patient', 'Mod.', 'Date', 'Reviewer', 'Priority', 'Review', 'Report', 'Notes', 'Actions'].map(h => <th key={h}>{h}</th>)}</tr></thead>
      <tbody>{v.map(r => <tr key={r.id} className="border-t border-line"><td>{r.study_uid}</td><td>{r.pid}</td><td>{r.modality}</td><td>{r.study_date}</td>
        <td><select className="inp" value={r.reviewer || ''} onChange={e => act(r.id, { reviewer: e.target.value, action: 'assign' })}><option value="">Unassigned</option>{REV.map(x => <option key={x}>{x}</option>)}</select></td>
        <td><Badge c={tone(r.priority)}>{r.priority}</Badge></td><td><Badge c={tone(r.review_status)}>{r.review_status}</Badge></td><td><Badge c={tone(r.report_status)}>{r.report_status}</Badge></td>
        <td><input className="inp" placeholder="Reviewer notes" defaultValue={r.review_notes} onChange={e => setNotes({ ...notes, [r.id]: e.target.value })} onBlur={() => notes[r.id] !== undefined && act(r.id, { review_notes: notes[r.id] })} /></td>
        <td className="space-x-1 whitespace-nowrap"><button className="btn2" onClick={() => openStudy(r)}>Open</button><button className="btn2" onClick={() => act(r.id, { action: 'under_review' })}>Under review</button><button className="btn2" onClick={() => act(r.id, { action: 'request_info' })}>Request info</button>
          <button className="btn2" onClick={() => act(r.id, { action: 'approve' })}>Approve</button><button className="btn2" onClick={() => act(r.id, { action: 'reject' })}>Reject</button><button className="btn2" onClick={() => act(r.id, { action: 'complete' })}>Complete</button></td></tr>)}</tbody></table></div></div>
}
