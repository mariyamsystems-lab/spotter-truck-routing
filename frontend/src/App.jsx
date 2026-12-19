
import React,{useEffect,useRef,useState} from 'react'
import L from 'leaflet'
const COLORS=['#22c55e','#eab308','#f97316','#dc2626','#7f1d1d']
const NAMES=['Low','Moderate','High','Severe','No Travel']
const ROUTE_COLORS=['#2563eb','#9333ea','#0891b2']
const API_BASE=(import.meta.env.VITE_API_BASE_URL||'').replace(/\/$/,'')
export default function App(){
 const now=new Date(); now.setMinutes(now.getMinutes()-now.getTimezoneOffset())
 const [form,setForm]=useState({origin:'Chicago, IL',destination:'St. Louis, MO',departure:now.toISOString().slice(0,16),load_lb:35000,spacing_miles:25})
 const [data,setData]=useState(null),[error,setError]=useState(''),[loading,setLoading]=useState(false),[hour,setHour]=useState(0),[selected,setSelected]=useState(0)
 const mapRef=useRef(null),layerRef=useRef(null)
 useEffect(()=>{ if(!mapRef.current){mapRef.current=L.map('map').setView([39.5,-98.35],4);L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap contributors'}).addTo(mapRef.current);layerRef.current=L.layerGroup().addTo(mapRef.current)} },[])
 useEffect(()=>{ if(!data||!layerRef.current)return; const layer=layerRef.current; layer.clearLayers(); const bounds=[]
   data.routes.forEach((r,i)=>{const line=L.polyline(r.geometry,{color:ROUTE_COLORS[i%3],weight:i===selected?6:3,opacity:i===selected?0.95:0.45}).addTo(layer);line.bindTooltip(`Route ${i+1}${i===data.recommended_route_id?' ★ Recommended':''}`);bounds.push(...r.geometry)
     r.checkpoints.forEach(c=>{const risk=c.hourly_risk?.[hour]??c.risk_level; L.circle([c.lat,c.lon],{radius:9000,color:COLORS[risk],fillColor:COLORS[risk],fillOpacity:i===selected?0.38:0.12,weight:1}).addTo(layer)
       if(i===selected)L.circleMarker([c.lat,c.lon],{radius:6,color:'#fff',weight:2,fillColor:COLORS[c.risk_level],fillOpacity:1}).addTo(layer).bindPopup(`<b>Mile ${c.mile}</b><br/>ETA ${new Date(c.eta).toLocaleString()}<br/>Risk: ${c.risk}<br/>Wind ${c.wind_mph} mph<br/>Rain ${c.rain_in_hr} in/hr<br/>Snow ${c.snow_in_hr} in/hr`)})})
   L.marker([data.origin.lat,data.origin.lon]).addTo(layer).bindPopup('Origin');L.marker([data.destination.lat,data.destination.lon]).addTo(layer).bindPopup('Destination')
   if(bounds.length)mapRef.current.fitBounds(bounds,{padding:[30,30]})
 },[data,hour,selected])
 async function submit(e){e.preventDefault();setLoading(true);setError('')
  try{const res=await fetch(`${API_BASE}/api/plan/`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...form,load_lb:Number(form.load_lb),spacing_miles:Number(form.spacing_miles),departure:new Date(form.departure).toISOString()})});const j=await res.json();if(!res.ok)throw new Error(j.error||'Request failed');setData(j);setSelected(j.recommended_route_id);setHour(0)}catch(err){setError(err.message)}finally{setLoading(false)}}
 const route=data?.routes[selected]
 return <div className="app"><header><h1>🚛 Weather-Aware Truck Routing</h1><p>Compare up to 3 routes by weather risk, load and travel time.</p></header>
 <form onSubmit={submit} className="panel grid">
  <label>Origin<input value={form.origin} onChange={e=>setForm({...form,origin:e.target.value})} required/></label>
  <label>Destination<input value={form.destination} onChange={e=>setForm({...form,destination:e.target.value})} required/></label>
  <label>Departure<input type="datetime-local" value={form.departure} onChange={e=>setForm({...form,departure:e.target.value})} required/></label>
  <label>Load weight (lb)<input type="number" min="0" value={form.load_lb} onChange={e=>setForm({...form,load_lb:e.target.value})} required/></label>
  <label>Checkpoint spacing<select value={form.spacing_miles} onChange={e=>setForm({...form,spacing_miles:e.target.value})}><option>10</option><option>25</option><option>50</option></select></label>
  <button disabled={loading}>{loading?'Planning routes…':'Find safest route'}</button>
 </form>
 {error&&<div className="error">{error}</div>}
 <div className="panel"><div className="sliderRow"><strong>Weather heatmap forecast</strong><span>+{hour} hours</span></div><input type="range" min="0" max="48" value={hour} onChange={e=>setHour(Number(e.target.value))} style={{width:'100%'}}/>
 <div className="legend">{NAMES.map((n,i)=><span key={n}><i style={{background:COLORS[i]}}></i>{n}</span>)}</div></div>
 <div id="map"></div>
 {data&&<><p className="note">{data.notes}</p><section className="cards">{data.routes.map((r,i)=><button key={r.id} onClick={()=>setSelected(i)} className={'card '+(i===selected?'active':'')}><h3>Route {i+1} {i===data.recommended_route_id?'★ Recommended':''}</h3><p>{r.distance_miles} miles · {r.duration_hours} hours</p><p>Max risk: <b style={{color:COLORS[NAMES.indexOf(r.summary.max_risk)]}}>{r.summary.max_risk}</b></p><p>No Travel {r.summary.no_travel_miles} mi · Severe {r.summary.severe_miles} mi · High {r.summary.high_miles} mi</p><p>Average risk {r.summary.average_risk} · checkpoints every ~{r.effective_spacing_miles} mi</p></button>)}</section>
 {route&&<section className="panel"><h2>Route {selected+1} checkpoints (weather at ETA)</h2><div className="tableWrap"><table><thead><tr><th>Mile</th><th>ETA</th><th>Wind</th><th>Rain</th><th>Snow</th><th>Risk</th></tr></thead><tbody>{route.checkpoints.map((c,i)=><tr key={i}><td>{c.mile}</td><td>{new Date(c.eta).toLocaleString()}</td><td>{c.wind_mph} mph</td><td>{c.rain_in_hr} in/hr</td><td>{c.snow_in_hr} in/hr</td><td><span className="badge" style={{background:COLORS[c.risk_level]}}>{c.risk}</span></td></tr>)}</tbody></table></div></section>}</>}
 </div>
}
