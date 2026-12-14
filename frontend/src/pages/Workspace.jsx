import React, { useEffect, useRef, useState } from 'react'
import { ZoomIn, ZoomOut, Move, Square, Pentagon, RotateCw, FlipHorizontal, Maximize, Undo2, Upload, RefreshCcw, Download } from 'lucide-react'
import { api, saveBlob } from '../services/api'; import Viewer, { DEFAULT_VIEW } from '../components/Viewer'; import { Badge, Empty } from '../components/ui'
export default function Workspace({ modality, toast, setPage, initialId }) {
  const [studies, setStudies] = useState([]), [sid, setSid] = useState(''), [st, setSt] = useState(null), [idx, setIdx] = useState(0), [anns, setAnns] = useState([]), [view, setView] = useState(DEFAULT_VIEW), [tool, setTool] = useState('pan'), [cmp, setCmp] = useState(false), [undo, setUndo] = useState([]), box = useRef(), file = useRef()
  const loadList = () => api('/studies?modality=' + modality).then(x => { setStudies(x); if (!sid && x[0]) setSid(String(x.find(s => s.id === initialId)?.id ?? x[0].id)) })
  useEffect(() => { setSid(''); setSt(null); loadList() }, [modality])
  const load = async id => { const [s, a] = await Promise.all([api('/studies/' + id), api('/annotations/' + id)]); setSt(s); setAnns(a); setIdx(0); setView(DEFAULT_VIEW); setUndo([]) }
  useEffect(() => { if (sid) load(sid).catch(e => toast(e.message, true)) }, [sid])
  const img = st?.images?.[idx], isDemo = img?.kind === 'demo_illustration', src = img ? `/api/images/${img.id}` : null
  const imgAnns = anns.filter(a => a.image_id === img?.id)
  const up = async files => { if (!files.length) return; const f = new FormData(); f.append('study_id', sid); [...files].forEach(x => f.append('files', x)); try { await api('/images/upload', { method: 'POST', body: f }); toast('Uploaded ' + files.length + ' file(s)'); await load(sid) } catch (e) { toast(e.message, true) } }
  const create = async g => { try { const a = await api('/annotations', { method: 'POST', body: { study_id: +sid, image_id: img.id, label: prompt('Annotation label', 'Region of interest') || 'Region of interest', ...g } }); setAnns(x => [...x, a]); setUndo(u => [...u, a.id]) } catch (e) { toast(e.message, true) } }
  const del = async id => { await api('/annotations/' + id, { method: 'DELETE' }); setAnns(a => a.filter(x => x.id !== id)) }
  const undoLast = async () => { const id = undo.at(-1); if (id) { await del(id); setUndo(u => u.slice(0, -1)) } else toast('Nothing to undo') }
  const edit = async a => { const l = prompt('New label', a.label); if (l) { const r = await api('/annotations/' + a.id, { method: 'PUT', body: { label: l } }); setAnns(x => x.map(y => y.id === a.id ? r : y)) } }
  const v = (k, val) => setView(o => ({ ...o, [k]: val }))
  const dlProcessed = async () => { const r = await fetch('/api/images/process', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ image_id: img.id, brightness: view.bright, contrast: view.contrast, invert: view.invert, rotate: ((view.rot % 360) + 360) % 360, flip: view.flip, grayscale: view.gray }) }); const b = await r.blob(); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'processed_preview.png'; a.click() }
  const T = ({ t, I, tip }) => <button title={tip} className={tool === t ? 'btn' : 'btn2'} onClick={() => setTool(t)}><I size={16} /></button>
  return <div className="space-y-3">
    <div className="flex flex-wrap items-center gap-2"><h1 className="text-xl font-semibold flex-1">{modality === 'XR' ? 'Chest X-Ray Workspace' : 'Brain MRI Workspace'}</h1>
      <select className="inp !w-80" value={sid} onChange={e => setSid(e.target.value)}>{studies.map(s => <option key={s.id} value={s.id}>{s.study_uid} · {s.pid} · {s.case_title || 'no educational case'}</option>)}</select>
      <input ref={file} type="file" hidden multiple accept=".png,.jpg,.jpeg,.dcm,.dicom" onChange={e => { up(e.target.files); e.target.value = '' }} /><button className="btn" onClick={() => file.current.click()}><Upload size={14} className="inline mr-1" />Upload</button></div>
    {!st ? <Empty text="Select a study" /> : <div className="grid lg:grid-cols-4 gap-3">
      <div className="lg:col-span-3 space-y-2" onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); up(e.dataTransfer.files) }}>
        <div className="card flex flex-wrap gap-1.5 items-center">
          <T t="pan" I={Move} tip="Pan" /><T t="box" I={Square} tip="Draw box" /><T t="polygon" I={Pentagon} tip="Draw polygon (double-click to finish)" />
          <button className="btn2" title="Zoom in" onClick={() => v('zoom', Math.min(8, view.zoom * 1.25))}><ZoomIn size={16} /></button><button className="btn2" title="Zoom out" onClick={() => v('zoom', Math.max(0.2, view.zoom / 1.25))}><ZoomOut size={16} /></button>
          <button className="btn2" title="Rotate 90°" onClick={() => v('rot', view.rot + 90)}><RotateCw size={16} /></button><button className="btn2" title="Flip horizontal" onClick={() => v('flip', !view.flip)}><FlipHorizontal size={16} /></button>
          <button className="btn2" onClick={() => v('gray', !view.gray)}>Grayscale</button><button className="btn2" onClick={() => v('invert', !view.invert)}>Invert</button><button className="btn2" onClick={() => setCmp(!cmp)}>{cmp ? 'Single view' : 'Original vs processed'}</button>
          <button className="btn2" title="Undo annotation" onClick={undoLast}><Undo2 size={16} /></button><button className="btn2" title="Fullscreen" onClick={() => box.current.requestFullscreen?.()}><Maximize size={16} /></button><button className="btn2" title="Reset view" onClick={() => setView(DEFAULT_VIEW)}><RefreshCcw size={16} /></button>
          <button className="btn2" disabled={!img} onClick={dlProcessed}>Download processed</button>
          <div className="flex gap-3 text-xs items-center ml-auto"><label>Brightness<input type="range" min="0.2" max="2" step="0.05" value={view.bright} onChange={e => v('bright', +e.target.value)} /></label><label>Contrast<input type="range" min="0.2" max="3" step="0.05" value={view.contrast} onChange={e => v('contrast', +e.target.value)} /></label><span>{Math.round(view.zoom * 100)}%</span></div></div>
        <div ref={box} className={`grid gap-2 bg-bg ${cmp ? 'grid-cols-2' : ''}`}>
          {cmp && <Viewer src={src} view={view} setView={setView} processed={false} label="Original (unprocessed)" tool="pan" />}
          <Viewer src={src} view={view} setView={setView} anns={imgAnns} tool={tool} onCreate={create} label={isDemo ? 'SCHEMATIC ILLUSTRATION - not a real scan' : (cmp ? 'Processed preview' : 'Original with display adjustments')} />
        </div>
        {st.images.length > 1 && <div className="card flex items-center gap-2"><button className="btn2" disabled={idx === 0} onClick={() => setIdx(idx - 1)}>Previous slice</button><input type="range" className="flex-1" min="0" max={st.images.length - 1} value={idx} onChange={e => setIdx(+e.target.value)} /><button className="btn2" disabled={idx === st.images.length - 1} onClick={() => setIdx(idx + 1)}>Next slice</button><span className="text-xs text-mut">{idx + 1}/{st.images.length}</span></div>}
        {!img && <Empty text="No image in this study. Drag and drop PNG, JPG or DICOM files here, or use Upload." />}
        <div className="flex gap-1 overflow-x-auto">{st.images.map((m, i) => <img key={m.id} src={`/api/images/${m.id}`} onClick={() => setIdx(i)} className={`h-16 w-16 object-cover rounded border ${i === idx ? 'border-cyan2' : 'border-line'} cursor-pointer`} />)}</div>
      </div>
      <div className="space-y-3">
        <div className="card text-sm space-y-1"><div className="font-medium">{st.pid} · {st.patient_name}</div><div className="text-mut text-xs">{st.age}y {st.gender} · {st.study_uid} · {st.study_date}</div><div className="flex gap-1"><Badge c={st.priority === 'routine' ? 'slate' : 'amber'}>{st.priority}</Badge><Badge c="cyan">{st.review_status}</Badge></div></div>
        <div className="card text-sm"><div className="font-medium mb-1">Findings</div>
          {st.case && isDemo ? <><div className="text-cyan2 text-xs mb-1">Educational case: {st.case.title}</div><p>{st.case.findings}</p><p className="text-xs text-mut mt-2">Source: {st.case.source}</p></> :
            <p className="text-amber-300">AI model not connected. Automated findings are unavailable.</p>}
          {st.case && !isDemo && <p className="text-xs text-mut mt-2">Educational case findings apply only to the bundled schematic illustration, not to uploaded images.</p>}</div>
        <div className="card text-sm"><div className="font-medium mb-1">AI results panel</div><p className="text-mut text-xs">Labels / confidence: unavailable. Grad-CAM model output unavailable — AI model not connected.</p></div>
        {img && <div className="card text-xs space-y-0.5"><div className="font-medium text-sm mb-1">Image metadata</div><div>{img.original_name} · {img.width}×{img.height} · {img.kind}</div>{Object.entries(img.meta || {}).map(([k, x]) => <div key={k} className="text-mut">{k}: {String(x)}</div>)}</div>}
        <div className="card text-sm"><div className="flex items-center mb-1"><span className="font-medium flex-1">Manual annotations ({imgAnns.length})</span><button className="btn2" onClick={() => saveBlob('annotations.json', JSON.stringify(anns, null, 2))}><Download size={14} /></button></div>
          {imgAnns.length === 0 && <p className="text-xs text-mut">Choose Box or Polygon, then draw on the image. Annotations are manual, not AI-detected.</p>}
          {imgAnns.map(a => <div key={a.id} className="flex items-center gap-2 border-t border-line py-1"><span className="flex-1">{a.label} <span className="text-xs text-mut">({a.kind})</span></span><button className="text-xs text-cyan2" onClick={() => edit(a)}>Edit</button><button className="text-xs text-red-400" onClick={() => del(a.id)}>Delete</button></div>)}</div>
        <button className="btn w-full" onClick={() => setPage('reports')}>Go to reports</button>
      </div></div>}
  </div>
}
