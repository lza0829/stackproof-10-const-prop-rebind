import React, { useEffect, useMemo, useState } from 'react'

async function api(path, opts) {
  const r = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  })
  return r.json()
}

function Gate({ label, ok }) {
  return <span className={`gate ${ok ? 'ok' : 'bad'}`}>{label}:{ok ? '通过' : '未过'}</span>
}

export default function App() {
  const [state, setState] = useState(null)
  const [busy, setBusy] = useState('')
  const [report, setReport] = useState('')

  const refresh = async () => {
    const s = await api('/api/state')
    setState(s)
  }

  useEffect(() => { refresh() }, [])

  const gates = useMemo(() => {
    const cmp = (state?.last_compare || [])
    const cmpOk = cmp.length > 0 && cmp.every(r => r.match)
    return {
      compile: !!state?.last_compile?.ok,
      deps: !!state?.last_deps?.ok,
      compare: cmpOk,
      regression: !!state?.last_regression?.ok,
    }
  }, [state])

  const run = async (name, fn) => {
    setBusy(name)
    try {
      await fn()
      await refresh()
    } finally {
      setBusy('')
    }
  }

  const rows = state?.last_compare || []
  const code = rows[0]?.code || []
  const stages = state?.stages || []

  return (
    <div className="shell">
      <div className="toolbar">
        <strong>栈码证明 · 分屏核验工作台</strong>
        <button disabled={!!busy} onClick={() => run('reload', () => api('/api/workspace/reload', { method: 'POST' }))}>重新加载工作区</button>
        <button disabled={!!busy} onClick={() => run('compare', () => api('/api/evaluate/run', { method: 'POST', body: '{}' }))}>执行样本对拍</button>
        <button disabled={!!busy} onClick={() => run('compile', () => api('/api/proof/compile', { method: 'POST', body: '{}' }))}>运行定理编译</button>
        <button disabled={!!busy} onClick={() => run('deps', () => api('/api/proof/check-deps', { method: 'POST', body: '{}' }))}>核查证明依赖</button>
        <button className="secondary" disabled={!!busy} onClick={() => run('reg', () => api('/api/regression/run', { method: 'POST', body: '{}' }))}>运行全套回归</button>
        <button className="secondary" disabled={!!busy} onClick={() => run('rep', async () => {
          const r = await api('/api/report/export', { method: 'POST', body: '{}' })
          setReport(r.text || '')
        })}>导出文本核验报告</button>
        <div className="gates">
          <Gate label="定理编译" ok={gates.compile} />
          <Gate label="依赖核查" ok={gates.deps} />
          <Gate label="样本对拍" ok={gates.compare} />
          <Gate label="回归" ok={gates.regression} />
        </div>
      </div>

      <div className="split">
        <div className="row2">
          <div className="panel">
            <h2>变换阶段总览</h2>
            <div className="body">
              <table>
                <thead><tr><th>阶段</th><th>状态</th></tr></thead>
                <tbody>
                  {stages.map(s => (
                    <tr key={s.id}><td>{s.title}</td><td>{s.status}</td></tr>
                  ))}
                </tbody>
              </table>
              <p className="muted">计数：对拍 {state?.counters?.compare || 0} · 编译 {state?.counters?.compile || 0} · 依赖 {state?.counters?.deps || 0}</p>
            </div>
          </div>
          <div className="panel dark">
            <h2>源式与字节码对照</h2>
            <div className="body mono">
              <div>当前样本：{rows[0]?.id || '（尚未对拍）'}</div>
              <pre>{code.join('\n') || '—'}</pre>
            </div>
          </div>
        </div>

        <div className="row3">
          <div className="panel dark">
            <h2>虚拟机步进轨迹</h2>
            <div className="body mono">
              <pre>{JSON.stringify(rows[0]?.vm || {}, null, 2)}</pre>
            </div>
          </div>
          <div className="panel">
            <h2>样本对拍与反例表</h2>
            <div className="body">
              <table>
                <thead><tr><th>样本</th><th>标记</th><th>吻合</th><th>源端</th><th>栈机</th></tr></thead>
                <tbody>
                  {rows.map(r => (
                    <tr key={r.id}>
                      <td>{r.id}</td>
                      <td>{r.tag}</td>
                      <td>{r.match ? '是' : '否'}</td>
                      <td className="mono">{r.source?.ok ? r.source?.value : r.source?.fault}</td>
                      <td className="mono">{r.vm?.ok ? r.vm?.value : r.vm?.fault}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          <div className="panel">
            <h2>定理编译状态 / 公理与依赖核查</h2>
            <div className="body">
              <p>编译：{state?.last_compile?.ok ? '通过' : '未通过'}</p>
              <pre className="mono" style={{whiteSpace:'pre-wrap'}}>{state?.last_compile?.log || ''}</pre>
              <p>依赖：admitted={state?.last_deps?.admitted} axioms={state?.last_deps?.axioms}</p>
              <pre className="mono" style={{whiteSpace:'pre-wrap'}}>{state?.last_deps?.log || ''}</pre>
              <h2 style={{marginTop:12}}>回归测试套件 / 核验报告导出</h2>
              <p>回归：{state?.last_regression?.ok ? '通过' : '未通过'} · {state?.last_regression?.log}</p>
              <pre className="mono" style={{whiteSpace:'pre-wrap'}}>{report || '（点击导出文本核验报告）'}</pre>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
