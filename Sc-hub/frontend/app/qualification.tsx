"use client";
import HtmlReview from "./html-review";
import FeedURL from "./feed-url";
import FeedCheck from "./feed-check";
import { useState } from "react";
import type { Site } from "./catalogue";

const fields = {
  links: ["Liens des articles", "article a"],
  title: ["Titre", "h1"],
  date: ["Date", "time"],
  next_page: ["Page suivante (facultatif)", "a.next"],
  excerpt: ["Extrait (facultatif)", "p.intro"],
};
type Selector = keyof typeof fields;
const keys = Object.keys(fields) as Selector[];
const blank = {name:"",path:"",links:"",title:"",date:"",next_page:"",excerpt:""};
type Section = typeof blank & {format?:string;article_root?:string};
export type Review = {
  rights:"pending"|"allowed"|"denied";
  sections:Section[];
  evidence:string;
  version:number;
  reviewed:string|null;
  validated_version?:number;
  validation?:{at:string;count:number;method:string};
};
type Result = {counts:Partial<Record<Selector,number>>;matched:boolean;
  errors?: Partial<Record<Selector,string>>; unique_links?:number};
export const rightsLabels = {pending:"Droits à confirmer", allowed:"Droits déclarés", denied:"Accès refusé"};

function errorText(data: unknown): string {
  if (typeof data === "string") return data;
  if (Array.isArray(data)) return data.map(errorText).filter(Boolean).join(" ");
  if (data && typeof data === "object") return Object.values(data).map(errorText).filter(Boolean).join(" ");
  return "";
}

export default function Qualification({site,csrf,close,saved}:{
  site:Site;csrf:string;close:()=>void;saved:(site:Site)=>void;
}) {
  const q=site.qualification;
  const [rights,decide]=useState<Review["rights"]>(q?.rights || "pending");
  const [evidence,note]=useState(q?.evidence||"");
  const [rows,setRows]=useState<Section[]>(q?.sections||[]);
  const [sample,setSample]=useState({listing:"",detail:""});
  const [result,show]=useState<Result>();
  const [index,choose]=useState(0);
  const [pending,wait]=useState(false);
  const [error,fail]=useState("");
  const [file,setFile]=useState<File>();
  const [attested,attest]=useState(false);
  const dirty=JSON.stringify(rows)!==JSON.stringify(q?.sections||[])||
    rights!==(q?.rights||"pending")||evidence!==(q?.evidence||"");
  const row=rows[index];
  const feed=row?.format==="rss"||row?.format==="atom";
  const host=new URL(site.url).origin;
  async function validateFeed(){
    if(pending||!file||!attested||dirty||!q?.version||!feed)return;
    if(file.size>512*1024||!file.size){fail("Choisissez un fichier non vide de 512 Kio maximum.");return}
    wait(true);fail("");
    try{
      const xml=new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());
      const res=await fetch("/api/v1/sources/validate-feed",{
        method:"POST",headers:{"Content-Type":"application/json","X-CSRFToken":csrf},
        body:JSON.stringify({id:site.id,updated:site.updated,version:q.version,source_url:host+row.path,xml,confirmed:attested})
      });
      const data=await res.json();
      if(!res.ok)fail(errorText(data)||"Validation refusée.");
      else saved(data);
    }catch{fail("Vérifiez l’encodage UTF-8 du fichier et la connexion au portail.")}
    finally{wait(false)}
  }
  function clear(i:number) {
    setFile(undefined);attest(false);choose(i);show(undefined);fail("");setSample({listing:"",detail:""});
  }
  function change(key:keyof Section,value:string){
    setFile(undefined);attest(false);
    setRows(rows.map((r,i)=>i===index?{...r,[key]:value}:r));show(undefined);
  }
  async function submit(test:boolean,confirmed=false) {
    if(pending)return;
    wait(true);fail("");show(undefined);
    try{
      const res=await fetch("/api/v1/sources/"+(test?"simulate":"qualification"),{
        method:"POST",headers:{"Content-Type":"application/json","X-CSRFToken":csrf},
        body:JSON.stringify(test?{site_id:site.id,section:row,...sample}:{id:site.id,updated:site.updated,rights,evidence,sections:rows,
          confirmed})
      });
      const data=await res.json();
      if(!res.ok)fail(errorText(data)||"Vérifiez les réglages.");
      else if(test)show(data);
      else saved(data);
    } catch {fail("Impossible de joindre le service de qualification.")}
    finally {wait(false)}
  }
  return <form className="catalog qualification" onSubmit={e=>{e.preventDefault();void submit(false,new FormData(e.currentTarget).has("confirmed"))}}>
    <div className="toolbar"><small>QUALIFICATION · {q?.version ? "VERSION "+q.version : "BROUILLON"}</small>
      <button type="button" className="light" disabled={pending} onClick={close}>Retour au catalogue</button></div>
    <h2>{site.name}</h2>
    <p>{host} · {site.pages} pages au total · délai de {site.delay} s</p>
    <p className="warning">Les tests sur fichier restent hors ligne. Seul un contrôle par URL confirmé contacte le site.</p>
    <fieldset disabled={pending}>
      <legend>1. Droits applicables aux rubriques</legend>
      <label>Décision
        <select value={rights} onChange={e=>{setFile(undefined);attest(false);decide(e.target.value as Review["rights"])}}>
          <option value="pending">À vérifier</option>
          <option value="allowed">Collecte autorisée pour ces rubriques</option>
          <option value="denied">Collecte refusée</option>
        </select>
      </label>
      <label>Référence et conditions de la décision
        <textarea value={evidence} onChange={e=>{setFile(undefined);attest(false);note(e.target.value)}} maxLength={500} required={rights!=="pending"}
          placeholder="Référence de l’accord, champs permis et limites. Aucun secret ni identifiant."/>
      </label>
      {q?.reviewed&&<small>Dernière décision enregistrée le {new Date(q.reviewed).toLocaleDateString("fr-FR",{timeZone:"Africa/Casablanca"})}</small>}
      <div className="toolbar">
        <h3>2. Rubriques et plans ({rows.length})</h3>
        <button type="button" className="light" disabled={rows.length>=20||feed} onClick={()=>{
          const path=new URL(site.url).pathname;
          setRows([...rows,{...blank,path:!rows.length&&path!=="/"?path:""}]);clear(rows.length);
        }}>Ajouter une rubrique</button>
      </div>
      <p>Chaque rubrique partage le budget de la fiche. Les sélecteurs CSS peuvent rester vides pendant la préparation.</p>
      {row&&<>
        <div className="toolbar">
          <select aria-label="Rubrique active" value={index} onChange={e=>clear(Number(e.target.value))}>
            {rows.map((s,i)=><option key={i} value={i}>{i+1}. {s.name||"Nouvelle rubrique"}</option>)}
          </select>
          <button type="button" className="light" onClick={()=>{
            setRows(rows.filter((_,i)=>i!==index));clear(Math.max(0,index-1));
          }}>Retirer cette rubrique</button>
        </div>
        <div className="fields">
          <label>Format de lecture
            <select value={row.format||"html"} disabled={rows.length>1} onChange={e=>{
              if(keys.some(k=>row[k])&&!confirm("Effacer les sélecteurs HTML de cette rubrique ?"))return;
              setRows([{...blank,name:row.name,path:row.path,format:e.target.value,article_root:""}]);
              clear(0);
            }}>
              <option value="html">HTML</option><option value="rss">RSS 2.0</option><option value="atom">Atom</option>
            </select>
          </label>
          <label>Nom de rubrique<input required maxLength={80} value={row.name} onChange={e=>change("name",e.target.value)} placeholder="Actualités"/></label>
          <label>{feed?"Chemin du flux":"Chemin de la liste"}<input required dir="ltr" maxLength={400} value={row.path} onChange={e=>change("path",e.target.value)} placeholder={feed?"/flux.xml":"/actualites/"}/></label>
          <label>{feed?"Rubrique des articles":"Dossier des articles (facultatif)"}<input required={feed} dir="ltr" maxLength={400} value={row.article_root||""} onChange={e=>change("article_root",e.target.value)} placeholder={feed?"/actualites/":"Par défaut, sous la liste"}/></label>
          {!feed&&keys.filter(k=>k!=="excerpt"||site.excerpt).map(k=><label key={k}>{fields[k][0]}
            <input dir="ltr" value={row[k]} placeholder={fields[k][1]} maxLength={160} onChange={e=>change(k,e.target.value)}/>
          </label>)}
        </div>
        {feed?<p>Une lecture du flux, dix publications distinctes maximum dans l’ordre du flux. Aucun article ouvert. Choisissez un seul type de contenu sans extrait. Le diagnostic XML reste indicatif.</p>:<details>
          <summary>3. Tester les sélecteurs hors ligne</summary>
          <p>Si la liste et les articles ont des chemins différents, indiquez le dossier des articles sur ce domaine, terminé par /.</p>
          <p>Collez deux fragments HTML autorisés et expurgés. Ils sont analysés localement, sans exécuter de scripts ni conserver le contenu.</p>
          {(["listing","detail"] as const).map(k=><label key={k}>{k==="listing"?"HTML de la liste":"HTML de l’article"}
            <textarea dir="ltr" value={sample[k]} maxLength={60000} onChange={e=>{setSample({...sample,[k]:e.target.value});show(undefined)}}/>
          </label>)}
          <button type="button" disabled={!sample.listing||!sample.detail||!row.name||!row.path} onClick={()=>void submit(true)}>Tester le plan</button>
          {result&&<div role="status"><b>{result.matched?"Correspondances trouvées sur l’échantillon":"Échantillon ou sélecteurs à revoir"}</b>
            {keys.filter(k=>row[k]||["links","title","date"].includes(k)).map(k=><div key={k}>
              {fields[k][0]} · {result.counts[k]??"Non renseigné"}
              {result.errors?.[k]&&<strong className="warning"> · {result.errors[k]}</strong>}
            </div>)}
            {result.unique_links!==undefined&&<p>Liens distincts retenus · {result.unique_links}</p>}
            <p>Test local sur les fragments fournis. La source reste hors campagne.</p>
          </div>}
        </details>}
      </>}
      {!feed&&<>{site.research?.compatibility==="Incompatible"||rights==="denied"?
        <p>Analyse HTML indisponible pour ce dossier.</p>:
        !row||dirty||!q?.version?<p>Pour proposer des sélecteurs avec Scrapy, enregistrez une rubrique HTML puis rouvrez la fiche. Les sélecteurs peuvent rester vides.</p>:
        rows.length!==1||site.excerpt||site.kind==="both"||site.pages<2||row.next_page||row.excerpt?
        <p>La qualification HTML requiert une rubrique, deux pages minimum, un type de contenu unique, sans extrait ni pagination.</p>:
        <HtmlReview site={site} csrf={csrf} saved={saved}/>}</>}
      <FeedCheck origin={site.url} pages={site.pages}/>
      {feed&&<section className="box pad">
        <h3>3. Validation technique du flux</h3>
        {dirty||!q?.version?<p>Enregistrez la qualification puis rouvrez la fiche. Toute modification du périmètre impose une nouvelle validation.</p>:
          rights==="denied"||site.excerpt||site.kind==="both"?<p>Validation indisponible pour cette configuration.</p>:
          <>
            {q.validated_version===q.version&&q.validation?
              <p role="status">Version {q.version} validée le {new Date(q.validation.at).toLocaleString("fr-FR",{timeZone:"Africa/Casablanca"})} · {q.validation.count} notice(s) retenue(s) · {q.validation.method==="url_xml"?"URL vérifiée sur Ubuntu":"fichier local"}.</p>:
              <p>Version {q.version} en attente de validation.</p>}
            <p dir="ltr" style={{overflowWrap:"anywhere"}}>{host+row.path}</p>
            <FeedURL key={site.updated} site={site} csrf={csrf} saved={saved} wait={wait}/>
            <h4>Depuis un fichier local</h4>
            <p>Django vérifie le fichier transmis avec le parseur de collecte. Seuls le résultat, la version, la date et le nombre de notices sont conservés. Aucun article importé. Les droits et la disponibilité en ligne restent à vérifier séparément.</p>
            <label>Fichier du flux autorisé · UTF-8 · 512 Kio maximum
              <input type="file" accept=".xml,.rss,.atom,application/xml,text/xml,application/rss+xml,application/atom+xml"
                onChange={e=>{setFile(e.target.files?.[0]);attest(false);fail("")}}/>
            </label>
            <label><input type="checkbox" checked={attested} disabled={!file} onChange={e=>attest(e.target.checked)}/>
              Je confirme que ce fichier provient du flux indiqué et que je peux l’utiliser pour ce contrôle.</label>
            <button type="button" className="btn" disabled={!file||!attested||pending} onClick={()=>void validateFeed()}>Valider la version {q.version}</button>
          </>}
      </section>}
      {error&&<p role="alert">{error}</p>}
      {rights==="allowed"&&<label key={JSON.stringify(rows.map(r=>r.path))}>
        <input name="confirmed" type="checkbox" required/>Je confirme les droits de collecte pour les rubriques et les limites indiquées.
      </label>}
      <button type="submit">Enregistrer la qualification</button>
    </fieldset>
  </form>
}
