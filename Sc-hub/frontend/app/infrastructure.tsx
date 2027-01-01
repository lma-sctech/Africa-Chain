"use client";
import { useEffect, useState } from "react";

export function policyLabel(p?:{collection_allowed:boolean}){
 return p?.collection_allowed===true?"Transport RSS/Atom vérifié":p?.collection_allowed===false?"Collecte externe bloquée":"État de collecte inconnu";
}
type Health = {
  checked_at:string;
  node_received:string|null;
  privacy?: {
    state:string; reason:string; collector_isolated:boolean|null;
    gateway_available:boolean|null; direct_access_blocked:boolean|null;
    dns_verified:boolean|null; outbound_policy_active:boolean; collection_allowed:boolean;
    last_verified:string|null;
    agent_version?:number|null; catalogue_transport?:boolean;
  };
  clock: boolean;
  database: boolean;
  online: boolean;
  last_seen: string | null;
  host: null | {vpn:string; link:string; error:string; path:string};
  node: null | {cpu:number|null;memory:number;disk:number;scrapy:boolean;ollama:boolean;qwen:string};
};
const labels:Record<string,string>={
  online:'Connecté',offline:'Déconnecté',unknown:'Indéterminé',direct:'Directe',
  relay:'Relayée',waiting:'En attente',connecting:'Connexion…',connected:'Connecté',
  stopped:'Arrêté',blocked:'Bloqué',ready:'Disponible, déchargé',loaded:'En mémoire',
  missing:'Absent',auth:'Authentification refusée. Vérifier la clé avant de relancer.',
  identity:'Identité du serveur à vérifier',network:'Connexion réseau interrompue',
  port:'Redirection indisponible',policy:'Accès non autorisé',agent:'Signal absent',
  vpn:'VPN indisponible',config:'Configuration à vérifier'
};
const state=(ok?:boolean)=>ok===undefined?'Non mesuré':ok?'Disponible':'Indisponible';
export const reasons: Record<string,string> = {
 offline:"Liaison ou signal de l’agent indisponible.",
 isolation:"Isolation du collecteur non confirmée.",
 unverified:"Aucun contrôle de sortie valide depuis moins de cinq minutes.",
 pending:"Vérification en cours…",
 gateway:"La sonde n’a pas confirmé la sortie réseau.",
 feeds:"Trajet RSS/Atom vérifié. Chaque fiche reste soumise aux droits et à la qualification.",
 policy:"La sonde seule ne valide pas le lecteur. Vérifiez la liaison du catalogue."
};
const verdict=(v?:boolean|null)=>v==null?"Non vérifié":v?"Oui":"Non";
export default function Infrastructure({csrf}:{csrf:string}){
 const [data,setData]=useState<Health>();
 const [failed,setFailed]=useState(false);
 const [notice,setNotice]=useState("");
 const [paused,pause]=useState(false);
 const [samples,record]=useState<NonNullable<Health["node"]>[]>([]);
 const [busy,setBusy]=useState(false);
 async function verify(){
   setBusy(true);
   try {
     const res=await fetch("/api/v1/infrastructure/verify",{method:"POST",headers:{"X-CSRFToken":csrf}});
     setNotice(res.ok?"Contrôle demandé. Actualisation automatique.":"Contrôle indisponible. Vérifiez la liaison ou attendez 30 secondes.");
   } catch {setNotice("Commande non confirmée.")}
   finally {setBusy(false)}
 }
 useEffect(()=>{
   if(paused)return;
   const controller=new AbortController();
   async function update(){
     try{
      const result=await fetch('/api/v1/infrastructure/status',{cache:'no-store',signal:controller.signal});
      if(!result.ok) throw Error();
      const fresh:Health=await result.json(); if(controller.signal.aborted)return; setData(fresh);setFailed(false); const node=fresh.online?fresh.node:null; record(prev=>node?[...prev.slice(-59),node]:[]);
     }catch{if(!controller.signal.aborted)setFailed(true)}
   }
   update();const interval=setInterval(update,10000);
   return ()=>{controller.abort();clearInterval(interval)};
 },[paused]);
 if(failed)return <p role="alert">État indisponible. Vérifiez le portail et votre session.</p>
 if(!data)return <p>Lecture des signaux…</p>
 const h=data.host,n=data.online?data.node:null,p=data.privacy;
 const panels:Record<string,Record<string,string>>={
  'Poste Windows':{'Réponse API Django':new Date(data.checked_at).toLocaleTimeString('fr-FR',{timeZone:'Africa/Casablanca'}),'PostgreSQL':state(data.database),'Planificateur':state(data.clock)},
  'Liaison privée':{'Tailscale':labels[h?.vpn||'unknown'],'Trajet':labels[h?.path||'unknown'],'Tunnel SSH':h?labels[h.link]:'Superviseur absent','Exécutant':state(data.online)},
  'Serveur Ubuntu':{'Module Scrapy installé':verdict(n?.scrapy),'Ollama':state(n?.ollama),'Qwen':labels[n?.qwen||'unknown'],'Processeur':n?.cpu!=null?n.cpu+' %':'—','Mémoire disponible':n?n.memory+' Mio':'—','Disque disponible':n?(n.disk/1024).toFixed(1)+' Gio':'—'}
 };
 function pulse(title:string,value:string,detail:string,color:string,key:"cpu"|"memory"|"disk"){
   const values=samples.flatMap(s=>s[key]==null?[]:[Number(s[key])]);
   const high=Math.max(...values,1),low=key==="cpu"?0:Math.min(...values);
   const points=values.map((v,i)=>[300*i/Math.max(values.length-1,1),48-42*(v-low)/Math.max(1,high-low)].join(",")).join(" ");
   return <div className="box pulse"><span className="muted">{title}</span><strong>{value}</strong>
   <svg className="trace" viewBox="0 0 300 54" preserveAspectRatio="none" aria-hidden="true">{values.length>1?<polyline points={points} stroke={color} strokeWidth={2.5} fill="none"/>:values.length===1?<circle cx="3" cy="46" r="3" fill={color}/>:null}</svg><small>{detail}</small></div>
 }
 return <div className="ops infra"><div className="flex spread"><div><h1>Infrastructure</h1><p>Ubuntu · {paused?"Affichage figé":"Actualisation toutes les 10 secondes"} · {samples.length} points en mémoire · {data.node_received?"Signal reçu à "+new Date(data.node_received).toLocaleTimeString("fr-FR",{timeZone:"Africa/Casablanca"}):"Signal absent"}</p></div>
 <button className="btn" onClick={()=>pause(!paused)}>{paused?"Reprendre":"Figer"}</button></div>
 <div className={"opstrip "+(!data.online?"bad":"")}><div><strong>Agent de collecte</strong><small>Ubuntu · Agent {p?.agent_version?"v"+p.agent_version:"—"}</small></div>
 <div><b>{data.online?"● Agent connecté":"Agent injoignable"}</b><small>Dernier signal · {data.last_seen?new Date(data.last_seen).toLocaleString("fr-FR",{timeZone:"Africa/Casablanca"}):"Aucun"}</small></div>
 <div><b>{labels[h?.link||"unknown"]}</b><small>Tunnel SSH</small></div></div>
 {n?<div className="cards">
 {pulse("Processeur",n.cpu!=null?n.cpu+" %":"—","Utilisation CPU","#078776","cpu")}
 {pulse("Mémoire",(n.memory/1024).toFixed(2)+" Gio","Disponibles","#5c65c7","memory")}
 {pulse("Disque de l’agent",(n.disk/1024).toFixed(2)+" Gio","Espace disponible","#357cba","disk")}
 <div className="box pulse"><span className="muted">Réseau privé</span><strong>{labels[h?.vpn||"unknown"]}</strong><div className="line">Liaison<b>{labels[h?.path||"unknown"]}</b></div><small>Débit non mesuré</small></div>
 </div>:<div className="box pad">Mesures Ubuntu indisponibles.</div>}
 <div className="trio">{Object.entries(panels).map(([title,rows])=><div className="box pad" key={title}><h2>{title}</h2>
 {Object.entries(rows).map(([k,v])=><div key={k} className="line"><span>{k}</span><b>{v}</b></div>)}</div>)}</div>
 {h?.error&&<p role="status">Dernier incident · {labels[h.error]}</p>}
 <article className="box pad"><h2>Confidentialité et sécurité réseau</h2>
 <strong style={{color:p?.collection_allowed?"#146e69":"#933f15"}}>{policyLabel(p)}</strong>
 <p role="status">{reasons[p?.reason||"offline"]}</p>
 {Object.entries({
   "Protocole de l’agent":p?.agent_version ? "v"+p.agent_version : "Non mesuré",
   "Lecteur RSS et Atom":data.online?state(p?.catalogue_transport):"Non mesuré",
   "Isolation déclarée par l’agent":verdict(p?.collector_isolated),
   "Lecteur et agent sans accès IP direct":verdict(p?.direct_access_blocked),
   "Sonde de la passerelle":verdict(p?.gateway_available),
   "Noms transmis à la passerelle sans résolution locale":verdict(p?.dns_verified),
   "Dernière sonde (heure du Maroc)":p?.last_verified?new Date(p.last_verified).toLocaleString('fr-FR',{timeZone:'Africa/Casablanca'}):"Aucune sonde valide"
 }).map(([key,value])=><div key={key} style={{display:"flex",flexWrap:"wrap",justifyContent:"space-between",gap:10,borderTop:"1px solid #dce6e1",padding:"10px 0"}}><span>{key}</span><b>{value}</b></div>)}
 <p>Le contrôle contacte uniquement le service de vérification du projet Tor. Aucune source du catalogue ne sera consultée.</p>
 <button onClick={verify} className="btn primary" disabled={paused||busy||!p?.catalogue_transport||!p?.collector_isolated||p.state==="checking"}>Vérifier maintenant</button>
 {notice&&<p aria-live="polite">{notice}</p>}</article></div>
}
