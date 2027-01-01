"use client";

import { useEffect, useState } from "react";
import type { Site } from "./catalogue";

type Candidate = Site & { id: number };
const reasons: Record<string, string> = {
  privacy: "Sortie réseau bloquée",
  feed_required: "Le lecteur actuel exige un flux RSS ou Atom",
  authorization: "Droits à confirmer",
  denied: "Collecte refusée",
  qualification: "Plan à qualifier",
  section: "Rubrique à préciser",
  excluded_domain: "Domaine exclu",
  https: "HTTPS requis",
  archived: "Archivée",
};

type Period={start:string;end:string};
function lastTen(){
  const end=new Intl.DateTimeFormat("sv-SE",{timeZone:"Africa/Casablanca"}).format(new Date());
  const start=new Date(end+"T00:00:00Z");
  start.setUTCDate(start.getUTCDate()-9);
  return {start:start.toISOString().slice(0,10),end};
}
const displayDay=(day:string)=>day.split("-").reverse().join("/");
type Selection = {ids:number[];revisions:Record<string,string>;period?:Period|null};
type Report = Selection & {ready:boolean;required:number;eligible:number;pages:number;priority:string[];
  rows:{id:number;host:string;name:string;pages:number;delay:number;blockers:string[]}[]};
export default function CataloguePreview({limits,openSources,csrf,launch,online,busy,picked,select,diagnostic}: {
  limits:{sources:number;pages:number;pilot:number};
  picked:number[];select:React.Dispatch<React.SetStateAction<number[]>>;diagnostic:()=>void;
  openSources:()=>void;csrf:string;online:boolean;busy:boolean;
  launch:(selection:Selection,key:string)=>void;
}) {
  const [report, setReport] = useState<Report>();
  const [checking, setChecking] = useState(false);
  const [message, setMessage] = useState("");
  const [key, setKey] = useState("");
  const [period, dates]=useState<Period|null>(lastTen);
  const today=lastTen().end;
  const invalid=!!period&&(!period.start||!period.end||period.start>period.end||period.end>today);
  function changeDates(value:Period|null){dates(value);setReport(undefined);setMessage("")}
  async function check(pilot:boolean) {
    setChecking(true);setMessage("");setReport(undefined);
    try {
      const response=await fetch("/api/v1/campaigns/preview",{method:"POST",
        headers:{"Content-Type":"application/json","X-CSRFToken":csrf},
        body:JSON.stringify({selection:{...(pilot?{pilot:true}:{ids:picked}),...(period?{period}:{})}})});
      if(!response.ok)throw Error();
      const result:Report=await response.json();
      if(pilot){setGroup("");select(result.ids)}
      setReport(result);setKey(crypto.randomUUID());
    }catch{setMessage("Contrôle indisponible. Actualisez le catalogue.")}
    finally{setChecking(false)}
  }
  function change(ids:number[]){select(ids);setReport(undefined);setMessage("")}
  const [rows, setRows] = useState<Candidate[]>([]);
  const [group, setGroup] = useState("");
  const [loading, setLoading] = useState(true);
  const [failed, setFailed] = useState(false);
  const [revision, refresh] = useState(0);
  useEffect(() => {
    const ctrl = new AbortController();
    setLoading(true);
    setFailed(false);
    fetch("/api/v1/sources/catalogue", {cache: "no-store", signal: ctrl.signal})
      .then(res => {
        if (!res.ok) throw Error();
        return res.json();
      })
      .then((items: Candidate[]) => {
        if (ctrl.signal.aborted) return;
        const live = items.filter(s => !s.archived).sort((a,b) =>
          a.group.localeCompare(b.group,"fr") || a.name.localeCompare(b.name,"fr"));
        setRows(live);
        setGroup(g => live.some(s => s.group === g) ? g : "");
        select(ids => ids.filter(id => live.some(s => s.id === id)));
      })
      .catch(() => { if (!ctrl.signal.aborted) setFailed(true); })
      .finally(() => { if (!ctrl.signal.aborted) setLoading(false); });
    return () => ctrl.abort();
  }, [revision]);

  const groups = Array.from(new Set(rows.map(s => s.group)));
  const visible = rows.filter(s => !group || s.group === group);
  const chosen = visible.filter(s => picked.includes(s.id));
  const all = visible.length > 0 && chosen.length === visible.length;
  const pages = chosen.reduce((n,s) => n+Math.min(limits.pages,s.pages),0);
  return <article className="catalog preview ops" aria-label="Préparation du catalogue">
    <div className="flex spread"><div><h1>Campagne</h1><p>Préparation manuelle · 1 à {limits.sources} sources · {limits.pages} pages maximum par source</p></div>
    <button className="btn" onClick={openSources}>Modifier la sélection →</button></div>
    <div className="opstrip"><div><strong>{chosen.length} source(s) sélectionnée(s)</strong><small>Découverte → Extraction → Revue manuelle</small></div>
    <div><strong>{pages}</strong><small>Pages maximum</small></div>
    <div><strong>{chosen.filter(s=>s.qualification?.rights==="allowed").length}</strong><small>Droits déclarés</small></div></div>
    {loading ? <p>Lecture du catalogue…</p> : failed ?
      <p role="alert">Catalogue indisponible. <button onClick={()=>refresh(n=>n+1)}>Réessayer</button></p>
      : !rows.length ? <p>Aucune source non archivée.</p> : <>
      <div className="split"><div className="list"><div className="box pad"><h2>Périmètre</h2>
      <div className="toolbar">
        <select disabled={checking} aria-label="Groupe du catalogue" value={group} onChange={e => {
          const value=e.target.value;
          setGroup(value);
          const ids=rows.filter(s=>s.group===value).map(s=>s.id);
          change(value&&ids.length<=limits.sources?ids:[]);
        }}>
          <option value="">Tous les groupes ({groups.length})</option>
          {groups.map(g => <option key={g} value={g}>{g}</option>)}
        </select>
        <button className="light" disabled={checking||(!all&&visible.length>limits.sources)} onClick={()=>change(all ? [] : visible.map(s=>s.id))}>
          {all ? "Tout désélectionner" : "Tout sélectionner"}
        </button>
      </div>
      <p role="status" className="budget">{chosen.length} / {visible.length} sélectionnées · {pages} pages maximum · prévisualisation locale</p>
      <details open={!!group}>
        <summary>Examiner les sources et les exclusions ({visible.length})</summary>
        <div className="candidates">
          {visible.map(s => <label key={s.id}>
            <input type="checkbox" disabled={checking||(!picked.includes(s.id)&&picked.length>=limits.sources)} checked={picked.includes(s.id)}
              onChange={() => change(picked.includes(s.id) ? picked.filter(id=>id!==s.id) : [...picked,s.id])}/>
            <span><b dir="auto">{s.name}</b> · {s.group}
              <small>{s.languages.join(" / ").toUpperCase()} · {Math.min(limits.pages,s.pages)} pages max. · délai de {s.delay} s</small>
              <small className="why">{s.blockers?.map(x=>reasons[x]||"À vérifier").join(" · ") || (s.blockers?"Aucun blocage signalé":"Contrôle requis")}</small>
            </span>
          </label>)}
        </div>
      </details>
      {visible.length>limits.sources&&<p>Choisissez jusqu’à {limits.sources} fiches ou filtrez par groupe.</p>}
      <p>Changer de groupe remplace la sélection. Ce calcul n’enregistre aucune campagne.</p>
      {chosen.map(s=><div key={s.id} className="line">{s.name}<button className="btn" disabled={checking} onClick={()=>change(picked.filter(id=>id!==s.id))}>Retirer</button></div>)}</div>
      <div className="box pad"><h2>Contrôles avant lancement</h2>
      <div className="line">Droits à confirmer<b>{chosen.filter(s=>s.blockers?.includes("authorization")).length}</b></div>
      <div className="line">Rubriques à préciser<b>{chosen.filter(s=>!s.qualification?.sections?.length).length}</b></div>
      <button className="line" onClick={diagnostic}>Diagnostic<b>Infrastructure →</b></button></div></div>
      <div className="box pad"><h2>Préparer une campagne</h2><p className="note">{online?"Agent disponible":"Agent hors ligne"} · Le contrôle ne déclenche aucune collecte.</p>
      <section className="periodBox" aria-label="Période de publication">
        <h3>Dates de publication</h3>
        <div className="toolbar">
          <button className="light" disabled={checking||busy} onClick={()=>changeDates(lastTen())}>10 derniers jours</button>
          <button className="light" disabled={checking||busy||!period} onClick={()=>changeDates(null)}>Sans filtre de date</button>
        </div>
        {period?<div className="fields">
          <label>Du<input type="date" disabled={checking||busy} value={period.start} max={period.end||today} onChange={e=>changeDates({...period,start:e.target.value})}/></label>
          <label>Au<input type="date" disabled={checking||busy} value={period.end} min={period.start} max={today} onChange={e=>changeDates({...period,end:e.target.value})}/></label>
        </div>:<p>Toutes les dates · ordre du flux</p>}
        {invalid&&<p role="alert">Saisissez deux dates dans l’ordre, au plus tard aujourd’hui.</p>}
        <p className="note">{period?"Jours inclus, heure du Maroc. Les dix publications les plus récentes de la période sont retenues par flux.":"Dix publications au maximum par flux."} Les archives absentes du flux ne sont pas récupérées.</p>
      </section>
      <div className="toolbar">
        <button className="btn" disabled={checking||busy||invalid} onClick={()=>void check(true)}>Vérifier le pilote prioritaire</button>
        <button className="btn primary" disabled={checking||busy||invalid||!picked.length||picked.length>limits.sources} onClick={()=>void check(false)}>Contrôler ma sélection</button>
      </div>
      <p>Le pilote prioritaire choisit {limits.pilot} sources admissibles. La sélection manuelle exige que toutes les fiches choisies soient admissibles. À priorité égale, le choix est aléatoire.</p>
      {message&&<p role="alert">{message}</p>}
      {report&&<div role="note">
        <h3>{report.eligible} / {report.required} admissibles · {report.pages} pages prévues</h3>
        {report.period&&<p>Du {displayDay(report.period.start)} au {displayDay(report.period.end)} inclus</p>}
        {report.rows.map(s=><p key={s.id}><b dir="auto">{s.name}</b>
          {report.priority.includes(s.host)?" · Prioritaire":""} · {s.pages} pages · délai {s.delay} s · {
            s.blockers.length?s.blockers.map(x=>reasons[x]||"À vérifier").join(" · "):
              report.ids.includes(s.id)?"Retenue":"Admissible"}</p>)}
        <strong>{!online?"Exécutant indisponible":report.ready?"Sélection prête":"Lancement bloqué"}</strong>
        <button className="btn primary" disabled={!online||!report.ready||busy||checking}
          onClick={()=>launch({ids:report.ids,revisions:report.revisions,...(report.period?{period:report.period}:{})},key)}>Confirmer le lancement</button>
      </div>}
    </div></div></>}
  </article>;
}
