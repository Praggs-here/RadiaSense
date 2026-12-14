import React, { useEffect, useState } from 'react'
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, PieChart, Pie, Cell, BarChart, Bar, CartesianGrid } from 'recharts'
import { api } from '../services/api'; import { Kpi, Badge, tone, Spinner } from '../components/ui'
const C = ['#06B6D4', '#3B82F6', '#10B981', '#F59E0B', '#EF4444']
const Pie1 = ({ title, data }) => <div className="card h-64"><div className="text-sm mb-1">{title}</div><ResponsiveContainer><PieChart><Pie data={data} dataKey="value" nameKey="name" outerRadius={70} label>{data.map((_, i) => <Cell key={i} fill={C[i % 5]} />)}</Pie><Tooltip /></PieChart></ResponsiveContainer></div>
export default function Overview() {
  const [d, setD] = useState(null); useEffect(() => { api('/dashboard').then(setD) }, [])
  if (!d) return <Spinner />; const k = d.kpis, a = d.analytics
  return <div className="space-y-4"><h1 className="text-xl font-semibold">Clinical Overview</h1>
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3"><Kpi label="Imaging studies" value={k.studies} /><Kpi label="Chest X-ray" value={k.xray} /><Kpi label="MRI" value={k.mri} /><Kpi label="Pending reviews" value={k.pending} />
      <Kpi label="Completed reviews" value={k.completed} /><Kpi label="Flagged educational cases" value={k.flagged_cases} /><Kpi label="Reports" value={k.reports} sub={k.completion_rate != null ? `Approved rate ${(k.completion_rate * 100).toFixed(0)}%` : 'No reports yet'} /><Kpi label="Avg processing latency" value={k.avg_latency_ms != null ? k.avg_latency_ms + ' ms' : 'n/a'} sub="Image upload processing (measured)" /></div>
    <div className="grid lg:grid-cols-4 gap-3"><div className="card h-64 lg:col-span-2"><div className="text-sm mb-1">Studies by date</div><ResponsiveContainer><LineChart data={a.trend}><CartesianGrid stroke="#263449" /><XAxis dataKey="d" tick={{ fontSize: 9, fill: '#94A3B8' }} /><YAxis allowDecimals={false} tick={{ fontSize: 10, fill: '#94A3B8' }} /><Tooltip contentStyle={{ background: '#162235' }} /><Line dataKey="studies" stroke="#06B6D4" dot={false} /></LineChart></ResponsiveContainer></div>
      <Pie1 title="X-ray vs MRI" data={a.modality} /><Pie1 title="Review status" data={a.review_status} /></div>
    <div className="grid lg:grid-cols-3 gap-3"><Pie1 title="Priority" data={a.priority} />
      <div className="card h-64 lg:col-span-2"><div className="text-sm mb-1">Reviewer workload</div><ResponsiveContainer><BarChart data={a.reviewer_workload}><XAxis dataKey="name" tick={{ fontSize: 9, fill: '#94A3B8' }} /><YAxis allowDecimals={false} tick={{ fontSize: 10, fill: '#94A3B8' }} /><Tooltip contentStyle={{ background: '#162235' }} /><Bar dataKey="value" fill="#3B82F6" /></BarChart></ResponsiveContainer></div></div>
    <div className="grid lg:grid-cols-2 gap-3"><div className="card"><div className="text-sm mb-2">Recent studies</div><table className="w-full text-sm"><tbody>{d.recent_studies.map(s => <tr key={s.id} className="border-t border-line"><td>{s.study_uid}</td><td>{s.pid}</td><td>{s.modality}</td><td><Badge c={tone(s.review_status)}>{s.review_status}</Badge></td></tr>)}</tbody></table></div>
      <div className="card"><div className="text-sm mb-2">Pending review queue</div>{d.queue.map(s => <div key={s.id} className="flex justify-between text-sm border-t border-line py-1"><span>{s.study_uid} · {s.modality}</span><Badge c={tone(s.priority)}>{s.priority}</Badge></div>)}</div></div>
    <div className="card text-xs text-mut">System status: API {d.system.status} · database {d.system.database} · AI model: Not connected · All values above are computed from stored records (synthetic demonstration data).</div></div>
}
