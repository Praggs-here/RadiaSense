import React, { useEffect, useState } from 'react'
import { api } from '../services/api'; import { Badge, Spinner } from '../components/ui'
export default function AiStatus({ toast }) {
  const [m, setM] = useState(null), [logs, setLogs] = useState([]), [res, setRes] = useState(null)
  useEffect(() => { api('/models/status').then(setM); api('/audit-logs').then(setLogs) }, [])
  const test = async mod => { try { await api('/models/predict', { method: 'POST', body: { modality: mod } }) } catch (e) { setRes(e.message) } }
  if (!m) return <Spinner />
  return <div className="space-y-4"><h1 className="text-xl font-semibold">AI Model Integration & Audit Log</h1>
    <div className="grid lg:grid-cols-2 gap-3"><div className="card"><div className="text-sm font-medium mb-2">Planned model components</div>{m.models.map(x => <div key={x.name} className="flex justify-between text-sm border-t border-line py-1"><span>{x.name}</span><Badge c="amber">{x.status}</Badge></div>)}
      <div className="flex gap-2 mt-3"><button className="btn2" onClick={() => test('XR')}>Test prediction (X-ray)</button><button className="btn2" onClick={() => test('MRI')}>Test prediction (MRI)</button></div>{res && <p className="text-sm text-amber-300 mt-2">API response: {res}</p>}</div>
      <div className="card"><div className="text-sm font-medium mb-2">Evaluation metrics</div>{Object.entries(m.evaluation).map(([k, v]) => <div key={k} className="flex justify-between text-sm border-t border-line py-1"><span>{k}</span><span className="text-mut text-xs">Unavailable</span></div>)}<p className="text-xs text-mut mt-2">No metrics are shown because no model has been evaluated.</p></div></div>
    <div className="card"><div className="text-sm font-medium mb-1">Prediction result schema (for future integration)</div><pre className="text-xs text-mut overflow-auto">{JSON.stringify(m.result_schema, null, 2)}</pre></div>
    <div className="card max-h-80 overflow-auto"><div className="text-sm font-medium mb-1">Audit log (no patient data stored)</div><table className="w-full text-xs"><tbody>{logs.map(l => <tr key={l.id} className="border-t border-line"><td>{l.ts}</td><td>{l.event}</td><td className="text-mut">ref #{l.ref}</td></tr>)}</tbody></table></div></div>
}
