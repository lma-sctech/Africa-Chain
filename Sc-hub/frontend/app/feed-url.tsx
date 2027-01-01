"use client";
import {useEffect,useState} from "react";
import type {Site} from "./catalogue";

const endpoint="/api/v1/sources/feed-url";
const messages:Record<string,string>={
  policy:"La fiche ou la vérification réseau a changé. Vérifiez Infrastructure.",
  isolation:"Isolation du lecteur non confirmée.",
  robots:"Règles robots.txt manquantes, incompatibles ou illisibles. Arrêt du contrôle.",
  refused:"Réponse HTTP refusée ou redirection. Aucun nouvel essai automatique.",
  response:"Vérifiez le type XML, l’encodage UTF-8 et la taille du flux.",
  format:"Le format du flux ne correspond pas à la fiche RSS ou Atom.",
  links:"Au moins un lien sort du domaine ou de la rubrique des articles.",
  metadata:"Vérifiez les langues, les titres et les dates de publication.",
  xml:"Le XML ne correspond pas à un flux exploitable par SC-Hub."
};

export default function FeedURL({site,csrf,saved,wait}:{
  site:Site;csrf:string;saved:(site:Site)=>void;wait:(pending:boolean)=>void;
}){
  const q=site.qualification!;
  const [consent,confirm]=useState(false);
  const [ticket,track]=useState("");
  const [status,note]=useState("");
  const [error,fail]=useState("");
  const permitted=q.rights==="allowed"&&!!q.reviewed&&!!q.evidence.trim();
  const validDelay=site.delay>=1&&site.delay<=45;
  const source_url=new URL(site.url).origin+q.sections[0].path;
  async function begin(){
    if(!consent||!permitted||!validDelay||ticket)return;
    wait(true);fail("");note("Vérification des droits et de la sortie réseau…");
    try{
      const response=await fetch(endpoint,{method:"POST",headers:{"Content-Type":"application/json","X-CSRFToken":csrf},
        body:JSON.stringify({id:site.id,version:q.version,updated:site.updated,source_url,confirmed:true})});
      const data=await response.json();
      if(!response.ok||!data.ticket)throw Error(data.detail||data[0]||"Contrôle indisponible.");
      track(data.ticket);
    }catch(e){note("");confirm(false);fail((e as Error).message);wait(false)}
  }
  useEffect(()=>{
    if(!ticket)return;
    let active=true;
    let timer:number;
    const poll=async()=>{
      try{
        const res=await fetch(endpoint+"/"+ticket,{cache:"no-store"});
        const data=await res.json();
        if(!active)return;
        if(!res.ok)throw Error(data.detail||"Vérification interrompue.");
        if(data.state==="failed")throw Error(messages[data.error]||"Contrôle refusé.");
        if(data.state==="done"){
          wait(false);saved(data.site);return;
        }
        note(data.step===2?"Vérification des notices XML…":data.step===1?"Contrôle des règles et attente du délai de lecture…":"En attente du lecteur Ubuntu…");
        timer=window.setTimeout(poll,2000);
      }catch(e){
        if(active){track("");confirm(false);note("");fail((e as Error).message);wait(false)}
      }
    };
    void poll();
    return ()=>{active=false;window.clearTimeout(timer)};
  },[ticket]);
  return <section className="box pad">
    <h4>Depuis l’URL enregistrée</h4>
    <p>Ubuntu vérifie robots.txt puis lit le flux après au moins {site.delay} s. Aucun article ouvert ou importé. Une réussite valide la version {q.version}.</p>
    {!permitted?<p>Droits à confirmer. Enregistrez une autorisation et sa référence pour activer la lecture par URL.</p>:
      !validDelay?<p>Délai incompatible avec le contrôle en ligne. Utilisez un fichier autorisé.</p>:
      <label><input type="checkbox" checked={consent} onChange={e=>confirm(e.target.checked)}/>Je confirme que les deux requêtes, leur fréquence et le passage par la passerelle sont autorisés.</label>}
    <button type="button" className="btn primary" disabled={!permitted||!validDelay||!consent||!!ticket} onClick={()=>void begin()}>Vérifier le flux par URL</button>
    {status&&<p role="status">{status}</p>}
    {error&&<p role="alert">{error}</p>}
  </section>;
}
