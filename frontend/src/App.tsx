import { useEffect, useState } from 'react'
import {
  Activity, BarChart3, Building2, Download, FlaskConical,
  Map, RotateCcw, Search, Settings2, ShieldCheck, Siren,
} from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import './App.css'

const API = 'http://127.0.0.1:8000'

type Asset = {id:string;name:string;category:string;zone:string;lat:number;lng:number;importance:number;population:number;condition:string;operational:string;repair_cost:number;repair_duration:number;workforce:number;capacity:number;backup:boolean}
type Scenario = {id:string;name:string;disaster:string;severity:number;description:string;damaged:string[]}
type Intervention = {id:string;type:string;asset_id:string;name:string;cost:number;duration:number;workforce:number}

function App() {
  const [page, setPage] = useState('Overview')
  const [assets, setAssets] = useState<Asset[]>([])
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [scenario, setScenario] = useState('metro-flood')
  const [simulation, setSimulation] = useState<any>(null)
  const [interventions, setInterventions] = useState<Intervention[]>([])
  const [selected, setSelected] = useState<string[]>([])
  const [plan, setPlan] = useState<any>(null)
  const [comparison, setComparison] = useState<any>(null)
  const [whatIf, setWhatIf] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [apiError, setApiError] = useState('')
  const [budget, setBudget] = useState(250000)
  const [teams, setTeams] = useState(8)
  const [horizon, setHorizon] = useState(24)
  const [search, setSearch] = useState('')
  const [severity, setSeverity] = useState(75)
  const [hour, setHour] = useState(0)
  const [selectedAsset, setSelectedAsset] = useState<Asset | null>(null)

  useEffect(() => {
    Promise.all([
      fetch(`${API}/api/assets`).then(assertOk),
      fetch(`${API}/api/scenarios`).then(assertOk),
    ]).then(([a, s]) => { setAssets(a.assets); setScenarios(s.scenarios) })
      .catch(error => setApiError(error.message))
  }, [])

  useEffect(() => {
    if (!scenario) return
    setLoading(true)
    setSelected([])
    setWhatIf(null)
    setPlan(null)
    setComparison(null)
    setSeverity(75)
    setHour(0)
    setApiError('')
    fetch(`${API}/api/simulate`, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scenario_id:scenario})})
      .then(assertOk).then(setSimulation)
      .catch(error => setApiError(error.message))
      .finally(() => setLoading(false))
    fetch(`${API}/api/interventions?scenario_id=${scenario}`)
      .then(assertOk).then(d => setInterventions(d.interventions))
      .catch(error => setApiError(error.message))
  }, [scenario])

  const runOptimize = () => {
    setLoading(true)
    setApiError('')
    fetch(`${API}/api/recovery/optimize`, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scenario_id:scenario,budget,teams,horizon,method:'exact'})})
      .then(assertOk).then(setPlan)
      .catch(error => setApiError(error.message))
      .finally(() => setLoading(false))
  }
  const runComparison = () => {
    setLoading(true)
    setApiError('')
    fetch(`${API}/api/recovery/compare`, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scenario_id:scenario,budget,teams,horizon})})
      .then(assertOk).then(setComparison)
      .catch(error => setApiError(error.message))
      .finally(() => setLoading(false))
  }
  const runWhatIf = () => {
    setLoading(true)
    setApiError('')
    fetch(`${API}/api/recovery/what-if`, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scenario_id:scenario,intervention_ids:selected})})
      .then(assertOk).then(setWhatIf)
      .catch(error => setApiError(error.message))
      .finally(() => setLoading(false))
  }
  const exportJson = () => {
    const blob = new Blob([JSON.stringify({scenario:simulation?.scenario,simulation,whatIf,plan,comparison}, null, 2)], {type:'application/json'})
    const url = URL.createObjectURL(blob); const a = document.createElement('a')
    a.href=url; a.download=`dominoguard-${scenario}.json`; a.click(); URL.revokeObjectURL(url)
  }
  const resetView = () => {
    setSelected([])
    setWhatIf(null)
    setPlan(null)
    setComparison(null)
  }

  const runDisaster = () => {
    setLoading(true)
    setApiError('')
    fetch(`${API}/api/simulate`, {method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({scenario_id:scenario,hour})})
      .then(assertOk).then(setSimulation)
      .catch(error => setApiError(error.message))
      .finally(() => setLoading(false))
  }

  const exportCsv = () => {
    const rows: (string | number)[][] = [
      ['asset_id','name','category','zone','operational','capacity'],
      ...(simulation?.before||[]).map((asset:Asset) => [
        asset.id, asset.name, asset.category, asset.zone, asset.operational,
        asset.capacity,
      ]),
    ]
    const csv = rows.map(row => row.map(value => `"${String(value).replaceAll('"','""')}"`).join(',')).join('\n')
    const blob = new Blob([csv], {type:'text/csv;charset=utf-8'})
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `dominoguard-${scenario}-impact.csv`
    link.click()
    URL.revokeObjectURL(url)
  }

  const exportPdf = () => window.print()

  const nav = [
    ['Overview', Activity], ['Infrastructure Explorer', Map], ['Disaster Simulator', Siren],
    ['Recovery Lab', FlaskConical], ['Recovery Planner', Settings2], ['Strategy Comparison', BarChart3],
  ] as const

  const operational = simulation?.summary_before?.operational ?? 0
  const physical = simulation?.summary_before?.direct_physical_failures ?? 0
  const indirect = simulation?.summary_before?.dependency_outage ?? 0

  return (
    <div className="shell">
      <aside>
        <div className="brand"><div className="brand-mark"><ShieldCheck size={22}/></div><div><strong>DominoGuard</strong><span>Restore One. Recover Many.</span></div></div>
        <nav>{nav.map(([name,Icon]) => <button key={name} className={page===name?'active':''} onClick={()=>setPage(name)}><Icon size={18}/><span>{name}</span></button>)}</nav>
        <div className="side-status"><div><span className="live-dot"/> SYSTEM ACTIVE</div><small>Fictional simulation</small></div>
      </aside>
      <main>
        <header>
          <div><p className="eyebrow">EMERGENCY OPERATIONS • FICTIONAL CITY</p><h1>{page}</h1></div>
          <div className="header-actions">
            <button className="icon-button" title="Reset view" onClick={resetView}><RotateCcw size={18}/></button>
            <button className="icon-button" title="Export CSV" onClick={exportCsv}><Download size={17}/></button>
            <button className="icon-button" title="Print or save PDF" onClick={exportPdf}><BarChart3 size={17}/></button>
            <button className="export" onClick={exportJson}><Download size={17}/> Export JSON</button>
          </div>
        </header>
        {(loading || apiError) && <div className={apiError?'status-banner error':'status-banner'}>{apiError || 'Calculating against the backend model...'}</div>}

        {page === 'Overview' && (
          <>
            <section className="scenario-strip">
              <div><span>ACTIVE DISASTER</span><strong>{simulation?.scenario?.name}</strong><small>{simulation?.scenario?.disaster} • Severity {Math.round((simulation?.scenario?.severity||0)*100)}%</small></div>
              <div><span>PHYSICAL DAMAGE</span><strong className="red">{physical} assets</strong></div>
              <div><span>DEPENDENCY OUTAGES</span><strong className="purple">{indirect} assets</strong></div>
              <div><span>OPERATIONAL</span><strong className="green">{operational}/{assets.length}</strong></div>
            </section>
            <section className="grid-main">
              <div className="panel map-panel">
                <div className="panel-head"><div><span>Digital twin</span><h2>City infrastructure overview</h2></div><span className="map-live"><span className="live-dot"/> LIVE MODEL</span></div>
                <div className="city-map">
                  <div className="zone north">NORTH</div><div className="zone central">CENTRAL</div><div className="zone east">EAST</div><div className="zone south">SOUTH</div><div className="zone west">WEST</div>
                  {simulation?.before?.filter((a:Asset)=>['P','W','H','T','R'].includes(a.id[0])).map((a:Asset) => {
                    const x=18+((a.lng-77.16)/0.12)*64; const y=16+((28.66-a.lat)/0.08)*68
                    return <button title={`${a.name}: ${a.operational}`} key={a.id} className={`map-node ${stateClass(a.operational)}`} style={{left:`${x}%`,top:`${y}%`}} onClick={() => setSelectedAsset(a)}><span>{a.id}</span></button>
                  })}
                </div>
              </div>
              <div className="right-stack">
                <div className="panel metric-card"><span>Critical restoration score</span><strong>{Math.round((operational/assets.length)*100||0)}%</strong><div className="progress"><i style={{width:`${(operational/assets.length)*100||0}%`}}/></div></div>
                <div className="panel metric-card"><span>Available recovery budget</span><strong>₹{budget.toLocaleString('en-IN')}</strong><small>{teams} repair teams • {horizon}h horizon</small></div>
                <div className="panel recommendation"><span>NEXT LEVERAGE OPPORTUNITY</span>{plan?.interventions?.[0]?<><strong>{plan.interventions[0].name}</strong><p>₹{plan.interventions[0].cost.toLocaleString('en-IN')} • {plan.interventions[0].duration}h</p></>:<><strong>Generate a recovery plan</strong><p>Open Recovery Planner to evaluate network-wide benefits.</p></>}</div>
              </div>
            </section>
          </>
        )}

        {page === 'Infrastructure Explorer' && (
          <section className="explorer">
            <div className="panel asset-list"><div className="search"><Search size={16}/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search assets"/></div>
              {assets.filter(a=>a.name.toLowerCase().includes(search.toLowerCase())).slice(0,16).map(a=>{const live=simulation?.before?.find((b:Asset)=>b.id===a.id); return <button key={a.id} className="asset-row" onClick={() => setSelectedAsset(live || a)}><div className={`asset-dot ${stateClass(live?.operational||a.operational)}`}/><div><strong>{a.name}</strong><small>{a.zone} • {a.category}</small></div><span>{live?.operational||a.operational}</span></button>})}
            </div>
            <div className="panel dependency-view">
              <div className="panel-head"><div><span>Dependency graph</span><h2>{selectedAsset ? selectedAsset.name : 'Network relationships'}</h2></div></div>
              {selectedAsset ? (
                <div className="asset-detail">
                  <div className="asset-detail-state"><span className={`asset-dot ${stateClass(selectedAsset.operational)}`}/><strong>{selectedAsset.operational}</strong></div>
                  <dl>
                    <div><dt>Asset ID</dt><dd>{selectedAsset.id}</dd></div>
                    <div><dt>Category</dt><dd>{selectedAsset.category}</dd></div>
                    <div><dt>Zone</dt><dd>{selectedAsset.zone}</dd></div>
                    <div><dt>Service capacity</dt><dd>{Math.round(selectedAsset.capacity * 100)}%</dd></div>
                    <div><dt>Physical state</dt><dd>{selectedAsset.condition}</dd></div>
                    <div><dt>Service population</dt><dd>{selectedAsset.population.toLocaleString('en-IN')}</dd></div>
                    <div><dt>Repair cost</dt><dd>₹{selectedAsset.repair_cost.toLocaleString('en-IN')}</dd></div>
                    <div><dt>Repair duration</dt><dd>{selectedAsset.repair_duration}h</dd></div>
                  </dl>
                </div>
              ) : (
                <div className="network-grid">{assets.slice(0,24).map((a,i)=><div key={a.id} className={`network-node ${stateClass(simulation?.before?.find((b:Asset)=>b.id===a.id)?.operational||a.operational)}`} style={{left:`${8+(i%6)*16}%`,top:`${12+Math.floor(i/6)*23}%`}}>{a.id}</div>)}</div>
              )}
            </div>
          </section>
        )}

        {page === 'Disaster Simulator' && (
          <section className="workbench">
            <div className="panel controls"><div className="panel-head"><div><span>Scenario setup</span><h2>Disaster simulation</h2></div></div>
              <label>Scenario<select value={scenario} onChange={e=>setScenario(e.target.value)}>{scenarios.map(s=><option value={s.id} key={s.id}>{s.name}</option>)}</select></label>
              <label>Severity<div className="range-value">{severity}%</div><input type="range" min="25" max="100" value={severity} onChange={e=>setSeverity(Number(e.target.value))}/></label>
              <label>Simulation hour<div className="range-value">{hour}h</div><input type="range" min="0" max="12" value={hour} onChange={e=>setHour(Number(e.target.value))}/></label>
              <button className="primary" onClick={runDisaster}><Siren size={17}/> Run simulation</button>
            </div>
            <div className="panel impact"><div className="panel-head"><div><span>Impact assessment</span><h2>Before-and-after state</h2></div></div>
              <div className="impact-grid"><div><small>Physical failures</small><strong className="red">{simulation?.summary_before?.physically_failed}</strong></div><div><small>Dependency outages</small><strong className="purple">{simulation?.summary_before?.dependency_outage}</strong></div><div><small>Operational</small><strong className="green">{simulation?.summary_before?.operational}</strong></div><div><small>Degraded</small><strong className="amber">{simulation?.summary_before?.degraded}</strong></div></div>
              <h3>Cascading explanation</h3>{simulation?.explanations?.length?simulation.explanations.map((e:string,i:number)=><p className="explanation" key={i}>• {e}</p>):<p className="muted">Run a scenario to inspect recovered services.</p>}
            </div>
          </section>
        )}

        {page === 'Recovery Lab' && (
          <section className="workbench">
            <div className="panel controls"><div className="panel-head"><div><span>Counterfactual testing</span><h2>Select interventions</h2></div></div>
              <div className="intervention-list">{interventions.slice(0,12).map(i=><button key={i.id} className={selected.includes(i.id)?'selected':''} onClick={()=>setSelected(s=>s.includes(i.id)?s.filter(x=>x!==i.id):[...s,i.id])}><div><strong>{i.name}</strong><small>₹{i.cost.toLocaleString('en-IN')} • {i.duration}h • {i.workforce} team</small></div><span>{i.type}</span></button>)}</div>
              <button className="primary" onClick={runWhatIf}><FlaskConical size={17}/> Compare interventions</button>
            </div>
            <div className="panel impact"><div className="panel-head"><div><span>What-if result</span><h2>Modified network state</h2></div></div>
              <div className="result-hero"><span>Weighted recovery benefit</span><strong>{whatIf?.weighted_recovery||0}</strong></div>
              <div className="impact-grid"><div><small>Operational after</small><strong className="green">{whatIf?.summary_after?.operational??'-'}</strong></div><div><small>Outages after</small><strong className="purple">{whatIf?.summary_after?.dependency_outage??'-'}</strong></div></div>
              <h3>Recovered services</h3>{whatIf?.recovered_services?.length?whatIf.recovered_services.slice(0,8).map((r:any)=><div className="recovered" key={r.asset_id}><span>{r.asset_id} • {r.name}</span><strong>+{Math.round(r.capacity_gain*100)}%</strong></div>):<p className="muted">Select interventions to calculate the combined effect.</p>}
            </div>
          </section>
        )}

        {page === 'Recovery Planner' && (
          <section className="workbench">
            <div className="panel controls"><div className="panel-head"><div><span>Resource constraints</span><h2>Recovery plan</h2></div></div>
              <label>Budget (₹)<input type="number" value={budget} onChange={e=>setBudget(Number(e.target.value))}/></label>
              <label>Repair teams<input type="number" value={teams} onChange={e=>setTeams(Number(e.target.value))}/></label>
              <label>Planning horizon (hours)<input type="number" value={horizon} onChange={e=>setHorizon(Number(e.target.value))}/></label>
              <button className="primary" onClick={runOptimize}><Activity size={17}/> Generate optimized plan</button>
            </div>
            <div className="panel impact"><div className="panel-head"><div><span>Recommended sequence</span><h2>{plan?.method==='exact'?'Exact optimum':'Greedy heuristic'}</h2></div></div>
              {plan?<><div className="plan-stats"><div><small>Total cost</small><strong>₹{plan.total_cost.toLocaleString('en-IN')}</strong></div><div><small>Remaining budget</small><strong>₹{plan.remaining_budget.toLocaleString('en-IN')}</strong></div><div><small>Completion</small><strong>{plan.completion_time}h</strong></div></div><div className="timeline">{(plan.repair_schedule||plan.interventions.map((i:Intervention)=>({id:i.id,name:i.name,start_hour:0,end_hour:i.duration,workforce:i.workforce}))).map((i:any,n:number)=><div className="timeline-row" key={i.id}><span>{n+1}</span><div><strong>{i.name}</strong><small>{i.start_hour}h–{i.end_hour}h • {i.workforce} team</small></div><b>parallel</b></div>)}</div></>:<div className="empty"><Building2 size={32}/><p>Configure constraints and generate a plan.</p></div>}
            </div>
          </section>
        )}

        {page === 'Strategy Comparison' && (
          <section className="comparison">
            <div className="panel chart-panel"><div className="panel-head"><div><span>Baseline comparison</span><h2>Weighted recovery</h2></div><button className="primary small" onClick={runComparison}>Run comparison</button></div>
              <div className="chart"><ResponsiveContainer width="100%" height="100%"><BarChart data={comparison?[{name:'Cheapest',value:comparison.cheapest.weighted_recovery},{name:'Criticality',value:comparison.criticality.weighted_recovery},{name:'DominoGuard',value:comparison.optimized.weighted_recovery}]:[]}><CartesianGrid strokeDasharray="3 3" stroke="#26334a"/><XAxis dataKey="name" stroke="#7f8ba3"/><YAxis stroke="#7f8ba3"/><Tooltip contentStyle={{background:'#111827',border:'1px solid #26334a'}}/><Bar dataKey="value" fill="#3b82f6" radius={[4,4,0,0]}/></BarChart></ResponsiveContainer></div>
            </div>
            <div className="panel comparison-table"><table><thead><tr><th>Strategy</th><th>Benefit</th><th>Cost</th><th>Operational</th></tr></thead><tbody>{comparison?[['Cheapest',comparison.cheapest.weighted_recovery,comparison.cheapest.interventions.reduce((n:number,i:Intervention)=>n+i.cost,0),comparison.cheapest.summary_after.operational],['Criticality',comparison.criticality.weighted_recovery,comparison.criticality.interventions.reduce((n:number,i:Intervention)=>n+i.cost,0),comparison.criticality.summary_after.operational],['DominoGuard',comparison.optimized.weighted_recovery,comparison.optimized.total_cost,comparison.optimized.summary_after.operational]].map(r=><tr key={r[0]}><td>{r[0]}</td><td>{r[1]}</td><td>₹{r[2].toLocaleString('en-IN')}</td><td>{r[3]}</td></tr>):<tr><td colSpan={4}>Run comparison to calculate actual backend metrics.</td></tr>}</tbody></table></div>
          </section>
        )}
      </main>
    </div>
  )
}

async function assertOk(response: Response) {
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new Error(body?.detail || `Request failed (${response.status})`)
  }
  return response.json()
}

function stateClass(state:string) {
  if (state === 'Operational') return 'operational'
  if (state === 'Degraded') return 'degraded'
  if (state === 'Physically failed') return 'failed'
  if (state === 'Dependency outage') return 'outage'
  if (state === 'Temporarily supported') return 'supported'
  return ''
}

export default App
