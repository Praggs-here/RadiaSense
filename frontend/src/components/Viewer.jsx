import React, { useRef, useState } from 'react'
export const DEFAULT_VIEW = { zoom: 1, x: 0, y: 0, rot: 0, flip: false, bright: 1, contrast: 1, gray: false, invert: false }
// Annotations live in SVG with viewBox = image pixels, inside the same transformed box as the <img>, so they stay aligned under zoom/pan/rotate/flip.
export default function Viewer({ src, view, setView, anns = [], tool, onCreate, processed = true, label, height = 520 }) {
  const svg = useRef(), wrap = useRef(), [dim, setDim] = useState({ w: 1, h: 1 }), [draft, setDraft] = useState(null), [poly, setPoly] = useState([]), drag = useRef(null)
  const pt = e => { const p = svg.current.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; const q = p.matrixTransform(svg.current.getScreenCTM().inverse()); return [Math.round(q.x), Math.round(q.y)] }
  const down = e => { if (tool === 'pan') drag.current = { x: e.clientX - view.x, y: e.clientY - view.y }; else if (tool === 'box') setDraft({ s: pt(e), e: pt(e) }); else if (tool === 'polygon') setPoly(p => [...p, pt(e)]) }
  const move = e => { if (drag.current) setView(v => ({ ...v, x: e.clientX - drag.current.x, y: e.clientY - drag.current.y })); else if (draft) setDraft(d => ({ ...d, e: pt(e) })) }
  const up = () => { drag.current = null; if (draft) { const [x1, y1] = draft.s, [x2, y2] = draft.e, w = Math.abs(x2 - x1), h = Math.abs(y2 - y1); setDraft(null); if (w > 3 && h > 3) onCreate?.({ kind: 'box', data: { x: Math.min(x1, x2), y: Math.min(y1, y2), w, h } }) } }
  const finish = () => { if (poly.length >= 3) onCreate?.({ kind: 'polygon', data: { points: poly } }); setPoly([]) }
  const sw = dim.h / 250, fs = dim.h / 35
  const flt = processed ? `brightness(${view.bright}) contrast(${view.contrast})${view.gray ? ' grayscale(1)' : ''}${view.invert ? ' invert(1)' : ''}` : 'none'
  return <div className="relative">
    {label && <div className="absolute top-2 left-2 z-10 text-xs bg-black/70 px-2 py-0.5 rounded">{label}</div>}
    <div ref={wrap} className="bg-black overflow-hidden rounded-lg flex items-center justify-center relative select-none" style={{ height }} onWheel={e => setView(v => ({ ...v, zoom: Math.max(0.2, Math.min(8, v.zoom * (e.deltaY < 0 ? 1.1 : 0.9))) }))}>
      {!src ? <span className="text-mut text-sm">No image</span> :
        <div style={{ transform: `translate(${view.x}px,${view.y}px) scale(${view.zoom}) rotate(${view.rot}deg) scaleX(${view.flip ? -1 : 1})`, position: 'relative', lineHeight: 0 }}>
          <img src={src} alt="" draggable={false} style={{ maxHeight: height - 10, maxWidth: '100%', filter: flt }} onLoad={e => setDim({ w: e.target.naturalWidth, h: e.target.naturalHeight })} />
          <svg ref={svg} viewBox={`0 0 ${dim.w} ${dim.h}`} className="absolute inset-0 w-full h-full" style={{ cursor: tool === 'pan' ? 'grab' : 'crosshair' }} onMouseDown={down} onMouseMove={move} onMouseUp={up} onMouseLeave={up} onDoubleClick={() => tool === 'polygon' && finish()}>
            {anns.map(a => { const d = a.data; return <g key={a.id} stroke="#06B6D4" strokeWidth={sw} fill="rgba(6,182,212,0.12)">{a.kind === 'box' ? <rect x={d.x} y={d.y} width={d.w} height={d.h} /> : <polygon points={d.points.map(p => p.join(',')).join(' ')} />}
              <text x={a.kind === 'box' ? d.x + 4 : d.points[0][0]} y={(a.kind === 'box' ? d.y : d.points[0][1]) - 4} fill="#F59E0B" stroke="none" fontSize={fs}>{a.label}</text></g> })}
            {draft && <rect x={Math.min(draft.s[0], draft.e[0])} y={Math.min(draft.s[1], draft.e[1])} width={Math.abs(draft.e[0] - draft.s[0])} height={Math.abs(draft.e[1] - draft.s[1])} fill="none" stroke="#F59E0B" strokeWidth={sw} strokeDasharray="6" />}
            {poly.length > 0 && <polyline points={poly.map(p => p.join(',')).join(' ')} fill="none" stroke="#F59E0B" strokeWidth={sw} />}
          </svg></div>}
      {tool === 'polygon' && poly.length > 0 && <div className="absolute bottom-2 left-2 flex gap-2"><button className="btn" onClick={finish}>Finish polygon ({poly.length} pts)</button><button className="btn2" onClick={() => setPoly([])}>Cancel</button></div>}
    </div></div>
}
