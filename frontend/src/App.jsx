import React, { useState } from 'react'
import { LayoutDashboard, ScanLine, Brain, FileText, Users, ClipboardCheck, Cpu, PanelLeft, AlertTriangle } from 'lucide-react'
import Overview from './pages/Overview'; import Workspace from './pages/Workspace'; import Reports from './pages/Reports'; import Patients from './pages/Patients'; import Review from './pages/Review'; import AiStatus from './pages/AiStatus'; import { useToast } from './components/ui'
const NAV = [['overview', 'Clinical Overview', LayoutDashboard], ['xr', 'Chest X-Ray', ScanLine], ['mri', 'Brain MRI', Brain], ['reports', 'Reports', FileText], ['patients', 'Patients', Users], ['review', 'Review Queue', ClipboardCheck], ['ai', 'AI & Audit', Cpu]]
export default function App() {
  const [page, setPage] = useState('overview'), [openId, setOpenId] = useState(null), [open, setOpen] = useState(true), [toastEl, toast] = useToast()
  return <div className="flex min-h-screen"><aside className={`bg-side border-r border-line transition-all ${open ? 'w-56' : 'w-14'} shrink-0`}>
    <div className="p-3 flex items-center gap-2"><button onClick={() => setOpen(!open)}><PanelLeft size={20} /></button>{open && <span className="font-semibold text-cyan2">RadiaSense</span>}</div>
    {NAV.map(([k, l, I]) => <button key={k} onClick={() => setPage(k)} className={`w-full flex items-center gap-3 px-4 py-2.5 text-sm hover:bg-line ${page === k ? 'bg-line text-cyan2' : 'text-mut'}`}><I size={18} />{open && l}</button>)}</aside>
    <main className="flex-1 min-w-0"><div className="bg-amber-500/15 text-amber-200 text-xs px-4 py-1.5 flex items-center gap-2 border-b border-line"><AlertTriangle size={14} />Academic research prototype — not a clinical diagnostic tool. All patients and cases are synthetic/educational. AI model: Not connected.</div>
      <div className="p-5">{page === 'overview' && <Overview />}{page === 'xr' && <Workspace key={'xr' + openId} initialId={openId} modality="XR" toast={toast} setPage={setPage} />}{page === 'mri' && <Workspace key={'mri' + openId} initialId={openId} modality="MRI" toast={toast} setPage={setPage} />}{page === 'reports' && <Reports toast={toast} />}
        {page === 'patients' && <Patients toast={toast} />}{page === 'review' && <Review toast={toast} openStudy={r => { setOpenId(r.id); setPage(r.modality === 'XR' ? 'xr' : 'mri') }} />}{page === 'ai' && <AiStatus toast={toast} />}</div></main>{toastEl}</div>
}
