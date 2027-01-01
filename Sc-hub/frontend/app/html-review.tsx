"use client";
import {useEffect,useState} from "react";
import type {Site} from "./catalogue";

type Plan={links:string;title:string;date:string;language:string;count:number;candidates:number};
const route="/api/v1/sources/html-review";
const errors:Record<string,string>={
  policy:"Contrôle de sortie expiré ou fiche modifiée. Vérifiez Infrastructure.",
  robots:"Règles de collecte indisponibles ou incompatibles. Lecture interrompue.",
  refused:"Le site a refusé la requête ou demandé une redirection. Aucun nouvel essai automatique.",
  response:"Réponse HTML inexploitable, trop volumineuse ou non UTF-8.",
  links:"L’article doit être lié depuis la liste et appartenir à la rubrique.",
  title:"Aucun titre unique. Précisez le sélecteur de titre.",
  date:"Date absente ou ambiguë. Vérifiez la balise time ou le sélecteur de date.",
  language:"La langue du document HTML est absente ou hors périmètre.",
  analysis:"Analyse interrompue. Vérifiez Scrapy et Qwen dans Infrastructure.",
  stale:"La fiche ou la liaison a changé. Rechargez le catalogue.",
  isolation:"Isolation de l’agent non confirmée."
};
async function request(path:string,csrf:string,body?:object){
  const res=await fetch(route+path,{method:body?"POST":"GET",cache:"no-store",
    headers:{"Content-Type":"application/json","X-CSRFToken":csrf},
    body:body?JSON.stringify(body):undefined});
  const data=await res.json();
  if(!res.ok)throw Error(data.detail||data[0]||"Vérifiez les fichiers, leur taille et le chemin de l’article.");
  return data;
}

export default function HtmlReview({site,csrf,saved}:{site:Site;csrf:string;saved:(s:Site)=>void}){
  const q=site.qualification!;
  const [remote,mode]=useState(false);
  const allowed=q.rights==="allowed"&&!!q.reviewed&&!!q.evidence.trim();
  const [listing,list]=useState<File>();
  const [detail,articleFile]=useState<File>();
  const [path,edit]=useState("");
  const [consent,confirm]=useState(false);
  const [ticket,setTicket]=useState("");
  const [plan,show]=useState<Plan>();
  const [message,note]=useState("");
  const [error,fail]=useState("");
  const [busy,wait]=useState(false);
  const section=q.sections[0];
  useEffect(()=>{
    if(!ticket||plan)return;
    let active=true;
    let timer:number;
    const poll=async()=>{
      try{
        const result=await request("/"+ticket,csrf);
        if(!active)return;
        if(result.state==="done"){show(result.plan);note("");return}
        if(result.state==="failed")throw Error(errors[result.error]||"Analyse refusée.");
        note(result.state==="running"?"Scrapy examine les documents sur Ubuntu…":"En attente de l’agent Ubuntu…");
        timer=window.setTimeout(poll,2000);
      }catch(e){if(active){fail((e as Error).message);note("");setTicket("")}}
    };
    void poll();
    return ()=>{active=false;window.clearTimeout(timer)};
  },[ticket,csrf,plan]);
  async function run(){
    if(!consent||!path.trim()||(remote?!allowed:!listing||!detail))return;
    wait(true);fail("");
    try{
      async function read(file:File){
        if(!file.size||file.size>240000)throw Error("Choisissez deux fichiers de 60 000 caractères maximum chacun.");
        const html=new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());
        if(html.length>60000)throw Error("Un document dépasse 60 000 caractères.");
        return html;
      }
      const result=await request("",csrf,{id:site.id,updated:site.updated,article:path.trim(),
        ...(remote?{mode:"url",version:q.version}:{listing:await read(listing!),detail:await read(detail!)}),confirmed:consent});
      setTicket(result.ticket);
    }catch(e){fail((e as Error).message)}finally{wait(false)}
  }
  async function approve(){
    wait(true);fail("");
    try{saved(await request("/"+ticket,csrf,{confirmed:true}))}
    catch(e){fail((e as Error).message)}finally{wait(false)}
  }
  const changed=plan&&(["links","title","date"] as const).some(k=>section[k]!==plan[k]);
  return <section className="box pad" style={{overflowWrap:"anywhere"}}>
    <h3>4. Qualification HTML sur Ubuntu</h3>
    <p>Liste <bdi dir="ltr">{new URL(site.url).origin+section.path}</bdi> · Version {q.version}</p>
    <p>Articles sous <bdi dir="ltr">{section.article_root||section.path.replace(/\/?$/,"/")}</bdi></p>
    {q.validated_version===q.version&&q.validation&&["html_url","html_offline"].includes(q.validation.method)&&
      <p>Validation sur échantillon enregistrée · {q.validation.count} lien(s) distinct(s).</p>}
    <div className="toolbar">
      <button type="button" aria-pressed={!remote} className={remote?"light":""} disabled={busy||!!ticket}
        onClick={()=>{mode(false);confirm(false);edit("");fail("")}}>Fichiers locaux</button>
      <button type="button" aria-pressed={remote} className={remote?"":"light"} disabled={busy||!!ticket}
        onClick={()=>{mode(true);confirm(false);edit("");list(undefined);articleFile(undefined);fail("")}}>Depuis une URL</button>
    </div>
    {remote?<div>
      <p>Trois requêtes maximum via la passerelle vérifiée, espacées de {site.delay} s. SC-Hub consulte robots.txt, la liste puis l’article lié. Aucune redirection ni publication.</p>
      {!allowed&&<p role="status">Lecture bloquée. Enregistrez les droits de collecte et leur référence avant tout accès.</p>}
      <fieldset disabled={!allowed||busy||!!ticket}>
        <label>URL HTTPS de l’article<input dir="ltr" autoComplete="off" maxLength={700} value={path}
          onChange={e=>{edit(e.target.value);confirm(false)}}/></label>
        <label><input type="checkbox" checked={consent} onChange={e=>confirm(e.target.checked)}/>Je confirme que l’autorisation couvre ces pages, la passerelle et cette fréquence.</label>
        <button type="button" disabled={!allowed||!consent||!path.trim()} onClick={()=>void run()}>Vérifier cette URL</button>
      </fieldset>
    </div>:<>
    <p>Deux fichiers HTML UTF-8 expurgés, 60 000 caractères chacun. L’article doit figurer dans la liste et conserver sa balise html avec sa langue. Aucun accès au site. Qwen départage les plans à partir de compteurs uniquement.</p>
    <fieldset disabled={busy||!!ticket}>
      <div className="fields">
        <label>Liste des articles<input type="file" accept=".html,.htm,text/html" onChange={e=>{list(e.target.files?.[0]);confirm(false)}}/></label>
        <label>Document de l’article<input type="file" accept=".html,.htm,text/html" onChange={e=>{articleFile(e.target.files?.[0]);confirm(false)}}/></label>
      </div>
      <label>Chemin exact de l’article sur ce domaine<input value={path} dir="ltr" maxLength={700} onChange={e=>{edit(e.target.value);confirm(false)}}/></label>
      <label><input type="checkbox" checked={consent} onChange={e=>confirm(e.target.checked)}/>Je confirme la provenance des fichiers et leur analyse autorisée par SC-Hub sur Ubuntu.</label>
      <button type="button" disabled={!consent||!listing||!detail||!path.trim()} onClick={()=>void run()}>Analyser avec Scrapy</button>
    </fieldset></>}
    {message&&<p role="status">{message}</p>}
    {plan&&<>
      <p role="status">Relecture réussie sur les deux documents · {plan.count} lien(s) distinct(s) · {plan.language.toUpperCase()} · {plan.candidates>1?"Qwen a classé "+plan.candidates+" plans":"Un seul plan valide, sans appel à Qwen"}</p>
      {Object.entries({"Liens":plan.links,"Titre":plan.title,"Date":plan.date}).map(([label,value])=>
        <div className="line" key={label}>{label}<code dir="ltr">{value}</code></div>)}
      <p>Validation technique uniquement. La collecte HTML reste bloquée. {changed&&q.rights==="allowed"?"La modification suspendra les droits déclarés.":""}</p>
      <button type="button" disabled={busy} onClick={()=>void approve()}>Accepter et valider les sélecteurs</button>{" "}
      <button type="button" className="light" disabled={busy} onClick={()=>{setTicket("");show(undefined);fail("");confirm(false)}}>Écarter</button>
    </>}
    {error&&<p role="alert">{error}</p>}
  </section>
}
