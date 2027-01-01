const paths=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M3 4h18v16H3z M3 9h18 M3 14h18 M9 9v11','M5 4l15 8-15 8z','M5 3h10l4 4v14H5z M9 11h6 M9 15h6 M14 3v5h5','M3 5h18v16H3z M7 3v5 M17 3v5 M3 10h18 M8 15h3','M2 12h5l3-8 4 16 3-8h5','M12 2 2 7l10 5 10-5z M2 12l10 5 10-5 M2 17l10 5 10-5'];
const glyph={read:'M3 4h18v16H3z M13 4v16 M6 8h4 M6 12h4',star:'M12 2 15 8.5 22 9.5 17 14.5 18.3 22 12 18.4 5.7 22 7 14.5 2 9.5 9 8.5Z',next:'M9 5l7 7-7 7',prev:'M15 5l-7 7 7 7',search:'M16 16l5 5 M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0',close:'M5 5l14 14 M19 5L5 19',fold:'M4 5h16v14H4z M14 5v14 M8 10l2 2-2 2',eye:'M2 12Q12 -2 22 12Q12 26 2 12 M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0'};
export const tabs=["Vue d’ensemble","Sources","Campagne","Publications","Planification","Infrastructure"];
export function Icon({i}:{i:number|keyof typeof glyph}){
 return <svg viewBox="0 0 24 24" aria-hidden="true"><path d={typeof i==="number"?paths[i]:glyph[i]}/></svg>
}
export function Metric({title,n,i,action}:{title:string;n:number;i:number;action:()=>void}){
 return <button className="metric" onClick={action}><span className="flex spread muted">{title}<Icon i={i}/></span><strong>{n.toLocaleString("fr-FR")}</strong></button>
}
export const fold=(value:string)=>value.toLowerCase().normalize("NFD").replace(/[\u0300-\u036fً-ْـ]/g,"").replace(/[أإآ]/g,"ا");
export const dayKey=(d:Date)=>d.toLocaleDateString("sv-SE",{timeZone:"Africa/Casablanca"});
export function Agenda({rules,post}:{rules:{id:number;name:string;due:string;enabled:boolean;status:string}[];post:(path:string,data:object)=>void}){
 const today=dayKey(new Date());
 const first=new Date(today+"T12:00:00Z");
 first.setUTCDate(first.getUTCDate()-(first.getUTCDay()+6)%7);
 const [offset,move]=useState(0);
 const [selected,select]=useState(today);
 const days=Array.from({length:7},(_,i)=>new Date(first.getTime()+(7*offset+i)*86400000));
 const matching=(day:string)=>rules.filter(r=>r.due&&dayKey(new Date(r.due))===day);
 const shift=(n:number)=>{move(offset+n);select(dayKey(new Date(days[0].getTime()+n*604800000)))};
 return <div className="ops"><div className="flex spread"><div><h1>Planification</h1><p>Heure du Maroc · Africa/Casablanca</p></div><span className="badge">Pilote manuel</span></div>
 <div className="split"><div className="list"><div className="box pad"><div className="flex spread"><h2>Passages par jour</h2><div className="flex">
 <button className="btn" aria-label="Semaine précédente" onClick={()=>shift(-1)}>←</button><button className="btn" onClick={()=>{move(0);select(today)}}>Aujourd’hui</button><button className="btn" aria-label="Semaine suivante" onClick={()=>shift(1)}>→</button></div></div>
 <p>{days[0].toLocaleDateString("fr-FR")} — {days[6].toLocaleDateString("fr-FR")}</p>
 <div className="week">{days.map(d=><button key={dayKey(d)} aria-pressed={selected===dayKey(d)} onClick={()=>select(dayKey(d))}>{d.toLocaleDateString("fr-FR",{weekday:"short"})}<b>{d.getUTCDate()}</b>{matching(dayKey(d)).length}</button>)}</div>
 <h3>{new Date(selected+"T12:00:00Z").toLocaleDateString("fr-FR",{dateStyle:"full"})}</h3>
 {matching(selected).map(r=><div className="line" key={r.id}>{r.name}<b>{new Date(r.due).toLocaleTimeString("fr-FR",{timeZone:"Africa/Casablanca"})}</b></div>)}
 {!matching(selected).length&&<p className="note">Aucun passage prévu ce jour.</p>}</div></div>
 <div className="box pad"><h2>Règles de collecte</h2><p>La planification est suspendue pendant le pilote manuel.</p>
 {rules.map(r=><div key={r.id} className="line">{r.name} · {r.status}
 {r.due&&<button className="btn" onClick={()=>post("schedules",{id:r.id,action:"toggle"})}>{r.enabled?"Suspendre":"Activer"}</button>}
 <button className="btn" onClick={()=>post("schedules",{id:r.id,action:"delete"})}>Supprimer</button></div>)}<div className="line">Règles actives<b>{rules.filter(r=>r.enabled).length}</b></div></div></div></div>
}
import {useState} from "react";
