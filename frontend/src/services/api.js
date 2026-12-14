export async function api(path, opts = {}) {
  const isForm = opts.body instanceof FormData
  const r = await fetch('/api' + path, { ...opts, headers: opts.body && !isForm ? { 'Content-Type': 'application/json' } : {}, body: opts.body && !isForm ? JSON.stringify(opts.body) : opts.body })
  const j = await r.json().catch(() => ({}))
  if (!r.ok) throw new Error(j.error || j.message || (Array.isArray(j.detail) ? j.detail.map(d => d.loc.at(-1) + ': ' + d.msg).join('; ') : j.detail) || 'Request failed')
  return j
}
export const saveBlob = (name, data, type = 'application/json') => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([data], { type })); a.download = name; a.click() }
