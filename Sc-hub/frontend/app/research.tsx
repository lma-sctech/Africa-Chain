"use client";
import {useEffect,useRef,useState} from "react";
import type {components} from "../schema";
import type {Site} from "./catalogue";
import "./research.css";

type FileData = components["schemas"]["Record"];
type Doc = FileData["document"];
export type Brief = components["schemas"]["Summary"];
export const reviews:Record<string,string>={pending:"À relire", reviewed:"Relu", revise:"À corriger"};
export const metrics:Record<string,(s:Brief|null|undefined)=>boolean>={
  "Toutes":()=>true, "Étudiées":s=>!!s, "Canal documenté":s=>!!s?.documented,
  "Flux ou API":s=>!!s?.channels.some(c=>["RSS","Atom","API"].includes(c)),
  "À confirmer":s=>!!s?.pending, "Relues":s=>s?.review==="reviewed",
  "Incompatibles":s=>s?.compatibility==="Incompatible"
};
export function Facets({rows,value,set}:{rows:Site[],value:string[],set:(v:string[])=>void}){
  const options=["Groupe","Canal","Veille interne","Africa-Chain","Priorité documentaire","Revue","Compatibilité"];
  return <>
    <div className="metrics">{Object.entries(metrics).map(([name,test])=>
      <button key={name} aria-pressed={value[0]===name} onClick={()=>set([name])}>
        <strong>{rows.filter(r=>test(r.research)).length}</strong>{name}</button>)}</div>
    <div className="facets">{options.map((name,i)=>
      <select key={name} aria-label={name} value={value[i+1]||""} onChange={e=>{const v=value.slice();v[i+1]=e.target.value;set(v)}}>
        <option value="">{name}</option>
        {[...new Set(rows.flatMap(s=>dimensions(s)[i]))].filter(Boolean).sort().map(t=><option key={t} value={t}>{name} · {t}</option>)}
      </select>)}
      <button className="light" onClick={()=>set(["Toutes"])}>Réinitialiser</button>
    </div>
  </>
}
function dimensions(s:Site){
  const d=s.research;
  return [[s.group],d?.channels||[],[d?.internal],[d?.public],[d?.priority],[reviews[d?.review||""]],[d?.compatibility]];
}
export function matches(s:Site,v:string[]){
  return metrics[v[0]](s.research)&&dimensions(s).every((values,i)=>!v[i+1]||values.includes(v[i+1]));
}
const tabs=["Synthèse","Rubriques","Canaux","Droits et champs","Références","Revue"];
const labels:Record<string,string>={
  checked:"Vérifié le",publisher:"Éditeur",category:"Catégorie",zone:"Zone",priority:"Priorité documentaire",
  relevance:"Pertinence",focus:"Intérêt pour la veille",compatibility:"Compatibilité technique",label:"Intitulé",
  url:"Référence",family:"Contenu",languages:"Langues",frequency:"Rythme éditorial",access:"Accès",
  kind:"Canal",status:"Disponibilité",detail:"Périmètre",rationale:"Conditions",limits:"Quotas",
  proposal:"Recommandation",question:"Brouillon pour l’éditeur · aucun envoi",note:"Constat"
};
const choices:Record<string,string[]>={
  priority:["P1","P2","P3"],relevance:["Haute","Moyenne","Faible"],
  compatibility:["Non testée","À qualifier","Validée","Incompatible"],
  family:["Actualités","Communiqués","Rapports","Données"],
  kind:["RSS","Atom","API","HTML","Fichiers"],
  status:["Documenté","Identifié","Accès restreint","Non trouvé","À confirmer"],
  decision:["À confirmer","Autorisé","Restreint","Interdit"]
};
const blank={
  topics:{label:"",family:"Actualités",languages:["FR"],url:"",frequency:"À confirmer",access:"À confirmer"},
  channels:{kind:"RSS",status:"À confirmer",detail:"",url:""},
  refs:{label:"",url:"",note:""}
};
export default function Drawer({site,csrf,close,refresh}:{site:Site,csrf:string,close:()=>void,refresh:()=>void}){
  const dialog=useRef<HTMLDialogElement>(null);
  const [record,put]=useState<FileData>();
  const [doc,update]=useState<Doc>();
  const [tab,select]=useState(0);
  const [editing,edit]=useState(false);
  const [busy,wait]=useState(false);
  const [error,fail]=useState("");
  const [comment,note]=useState("");
  const url="/api/v1/sources/"+site.id+"/research";
  function show(r:FileData){put(r);update(r.document);note(r.comment);edit(false)}
  useEffect(()=>{
    const el=dialog.current!;
    el.showModal();
    fetch(url,{cache:"no-store"}).then(async r=>{
      if(!r.ok)throw Error();
      show(await r.json());
    }).catch(()=>fail("Dossier indisponible. Rechargez le catalogue."));
    return ()=>el.close();
  },[url]);
  function leave(){
    if(!busy&&(!(editing||comment!==(record?.comment||""))||confirm("Abandonner les modifications ?")))close();
  }
  async function save(review?:string){
    if(!record||!doc)return;
    const changes=Object.fromEntries(Object.entries(doc).filter(([k,v])=>JSON.stringify(v)!==JSON.stringify(record.document[k as keyof Doc])));
    if(!review&&!Object.keys(changes).length){edit(false);return}
    fail("");wait(true);
    try{
      const res=await fetch(url+(review?"/review":""),{method:review?"POST":"PATCH",
        headers:{"Content-Type":"application/json","X-CSRFToken":csrf},
        body:JSON.stringify({revision:record.revision,...(review?{review,comment}:{changes})})});
      const data=await res.json();
      if(!res.ok){fail(data.detail||"Vérifiez les champs · "+JSON.stringify(data));return}
      show(data);refresh();
    }catch{fail("Échec de l’enregistrement. Rechargez avant de réessayer.")}
    finally{wait(false)}
  }
  function field(k:string,v:string|string[],change:(x:string|string[])=>void,decision=false){
    const list=choices[decision?"decision":k];
    return <label key={k}><span>{labels[k]||k}</span>
      {!editing ? k==="url"&&v ? <a href={String(v)} target="_blank" rel="noopener noreferrer">{v} ↗</a>
      : <div dir="auto">{Array.isArray(v)?v.join(" · "):v||"—"}</div>
      : Array.isArray(v)?<select multiple value={v} onChange={e=>change(Array.from(e.target.selectedOptions,o=>o.value))}>{["FR","AR","EN"].map(l=><option key={l}>{l}</option>)}</select>
      : list?<select value={v} onChange={e=>change(e.target.value)}>{list.map(o=><option key={o}>{o}</option>)}</select>
      : k==="checked"?<input type="date" value={v} onChange={e=>change(e.target.value)}/>
      : <textarea dir="auto" value={v} onChange={e=>change(e.target.value)}/>}
    </label>
  }
  function simple(keys:string[]){
    return doc&&keys.map(k=>field(k,String(doc[k as keyof Doc]),v=>update({...doc,[k]:v})));
  }
  function items(k:keyof typeof blank){
    if(!doc)return;
    const rows=doc[k];
    return <>{rows.map((row,i)=><section key={i}>
      {Object.entries(row).map(([name,v])=>field(name,v,x=>update({...doc,[k]:rows.map((r,j)=>i===j?{...r,[name]:x}:r)})))}
      {editing&&<button className="light" onClick={()=>update({...doc,[k]:rows.filter((_,j)=>i!==j)})}>Retirer</button>}
    </section>)}
    {editing&&<button onClick={()=>update({...doc,[k]:[...rows,blank[k]]})}>+ Ajouter</button>}</>
  }
  return <dialog className="research" ref={dialog} aria-label="Dossier documentaire" onCancel={e=>{e.preventDefault();leave()}}>
    <header><button className="light" onClick={leave}>Fermer</button><h2>{site.name}</h2>
      <small>{reviews[record?.review||""]} · Révision {record?.revision} · Aucune activation de collecte</small>
      <nav>{tabs.map((t,i)=><button key={t} aria-pressed={tab===i} onClick={()=>select(i)}>{t}</button>)}</nav>
    </header>
    {error&&<p role="alert">{error}</p>}
    {record&&doc&&<><fieldset disabled={busy}>
      {tab===0&&simple(["focus","publisher","category","zone","checked","priority","relevance","compatibility","proposal"])}
      {tab===1&&items("topics")}
      {tab===2&&<><p>Liens documentaires uniquement. Aucun test réseau. Un canal identifié peut concerner un autre produit.</p>{items("channels")}</>}
      {tab===3&&<>{simple(["rationale","limits"])}
        {(["rights","permissions"] as const).map(k=><section key={k}><h3>{k==="rights"?"Usages":"Champs conservables"}</h3>
          {Object.entries(doc[k]).map(([name,v])=>field(name,v,x=>update({...doc,[k]:{...doc[k],[name]:x}}),true))}
        </section>)}</>}
      {tab===4&&<><p>Ouvrir une référence contacte directement l’éditeur depuis votre navigateur.</p>{items("refs")}</>}
      {tab===5&&<>{simple(["question"])}
        {!editing&&<><p>{record.reviewed&&new Date(record.reviewed).toLocaleString("fr-FR")} · La revue porte uniquement sur le dossier. Les droits opérationnels restent inchangés.</p>
          <label>Commentaire<textarea maxLength={1000} value={comment} onChange={e=>note(e.target.value)}/></label>
          <button onClick={()=>save("reviewed")}>Valider la revue</button>
          <button className="light" onClick={()=>save("revise")}>À corriger</button>
          <button className="light" onClick={()=>save("pending")}>Rouvrir</button></>}
      </>}
    </fieldset>
    <footer>{editing?<><button disabled={busy} onClick={()=>save()}>Enregistrer les corrections</button>
      <button disabled={busy} className="light" onClick={()=>{show(record);fail("")}}>Annuler</button></>:
      <button disabled={busy||comment!==record.comment} onClick={()=>edit(true)}>Corriger le dossier</button>}</footer></>}
  </dialog>
}
