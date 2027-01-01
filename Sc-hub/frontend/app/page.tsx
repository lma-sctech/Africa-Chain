"use client";
import Library from "./library";
import {Agenda,Icon,Metric,tabs} from "./ui";
import type {Site} from "./catalogue";
import Infrastructure,{policyLabel,reasons} from "./infrastructure";
import Catalogue from "./catalogue";
import CataloguePreview from "./catalogue-preview";

import { useState, useEffect } from "react";

type Session = { user: string; csrf: string };
type Job = {
  source__site__name: string;
  source__key: string;
  state: string;
  reason: string;
  counts: Record<string, number>;
};
export type Entry = {
  id:number;
  source__attribution:string;
  source__site__group:string;
  favorite:boolean;
  is_read:boolean;
  source__site__name: string;
  seen: string;
  changed: string;
  title: string;
  excerpt: string;
  url: string;
  published: string;
  language: string;
  kind: string;
};
type Rule = {
  id: number;
  name: string;
  due: string;
  enabled: boolean;
  status: string;
};
type Board = {
  limits:{sources:number;pages:number;pilot:number};
  privacy:{collection_allowed:boolean;reason:string};
  catalogue_count: number;
  online: boolean;
  publications: Entry[];
  schedules: Rule[];
  campaign: null | {
    id: string;
    created: string;
    scheduled: boolean;
    review: string | null;
    stopping: boolean;
    period?:{start:string;end:string}|null;
    jobs: Job[];
  };
};
const states: Record<string, string> = {
  waiting: "En attente",
  running: "En cours",
  done: "Terminée",
  failed: "En échec",
};
const date = (d: string) =>
  new Date(d).toLocaleString("fr-FR", { timeZone: "Africa/Casablanca" });
async function api<T>(
  path: string,
  csrf = "",
  body?: object,
  method = body ? "POST" : "GET",
): Promise<T> {
  const res = await fetch("/api/v1/" + path, {
    method,
    cache: "no-store",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
    body: body && JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({ detail: "Réponse incorrecte" }));
  if (!res.ok) throw Error(data.detail || data[0] || "Opération refusée");
  return data;
}
export default function Hub() {
  const [auth, set] = useState<Session>({ user: "", csrf: "" });
  const [d, show] = useState<Board>();
  const [error, warn] = useState("");
  const [busy, wait] = useState(false);
  const [lost, markLost] = useState(false);
  const [tab, go] = useState(tabs[0]);
  const [sites,loadSites]=useState<Site[]>([]);
  const [loaded,ready]=useState(false);
  const [picked,pick]=useState<number[]>([]);
  const [preset,preselect]=useState("");
  const [revision,invalidate]=useState(0);
  const [visited,visit]=useState(false);
  function navigate(name:string,filter=""){
    preselect(filter);go(name);warn("");if(name==="Publications")visit(true);
    window.scrollTo(0,0);
    requestAnimationFrame(()=>document.querySelector("#nav button.active")?.scrollIntoView({block:"nearest",inline:"center"}));
  }
  useEffect(()=>{
    if(!auth.user)return;
    let active=true;
    api<Site[]>("sources/catalogue").then(list=>{
      if(!active)return;
      const available=list.filter(s=>!s.archived);
      loadSites(list);ready(true);pick(old=>old.filter(id=>available.some(s=>s.id===id)));
    }).catch(()=>{if(active)ready(false)});
    return ()=>{active=false};
  },[auth.user,revision,tab]);
  const active=sites.filter(s=>!s.archived);
  const groups=Array.from(new Set(active.map(s=>s.group))).sort();
  const pendingRights=active.filter(s=>!s.qualification?.rights||s.qualification.rights==="pending").length;
  const noSection=active.filter(s=>!s.qualification?.sections?.length).length;
  async function run(action: () => Promise<void>) {
    if (busy) return;
    wait(true);
    warn("");
    try {
      await action();
    } catch (e) {
      warn((e as Error).message);
    } finally {
      wait(false);
    }
  }
  useEffect(() => {
    api<Session>("session")
      .then(set)
      .catch(() => warn("Connexion impossible"));
  }, []);
  const reload = async () => show(await api<Board>("dashboard"));
  useEffect(() => {
    if (!auth.user) return;
    let ok = true;
    async function tick() {
      if (document.hidden) return;
      try {
        const data = await api<Board>("dashboard");
        if (ok) {
          show(data);
          markLost(false);
        }
      } catch {
        if (ok) markLost(true);
      }
    }
    tick();
    const id = setInterval(tick, 4000);
    return () => {
      ok = false;
      clearInterval(id);
    };
  }, [auth.user]);
  function post(path: string, body: object) {
    return run(async () => {
      await api(path, auth.csrf, body);

      await reload();
    });
  }
  const c = d?.campaign;
  const banner = error && <p role="alert">{error}</p>;
  if (!auth.user)
    return (
      <main className="login">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const data = Object.fromEntries(new FormData(e.currentTarget));
            run(async () =>
              set(await api<Session>("session", auth.csrf, data)),
            );
          }}
        >
          <strong className="flex"><Icon i={6}/> SC-Hub</strong>
          <small>POSTE DE COLLECTE · MAROC</small>
          <h1>Espace privé</h1>
          <label>
            Identifiant
            <input name="username" autoComplete="username" required />
          </label>
          <label>
            Mot de passe
            <input type="password" name="password" required />
          </label>
          {banner}
          <button className="btn primary" disabled={busy || !auth.csrf}>Se connecter →</button>
        </form>
      </main>
    );
  return <>
    <aside id="nav" aria-label="Navigation principale"><div className="logo"><span className="mark"><Icon i={6}/></span>SC-Hub</div><small>PILOTAGE</small>
    {tabs.map((name,i)=><div key={name}>{i===5&&<small>SYSTÈME</small>}<button className={tab===name?"active":""} aria-pressed={tab===name} onClick={()=>navigate(name)}><Icon i={i}/>{name}</button></div>)}
    <footer><b>{lost?"Signal indisponible":d?.online?"● Agent connecté":"○ Agent hors ligne"}</b>SC-Hub · Maroc<br/>Lecture interne</footer></aside>
    <main><header><div>SC-Hub <span className="divider">　 /　 Espace privé</span></div><div className="flex">
    <span className="badge">{policyLabel(lost?undefined:d?.privacy)}</span><span className="avatar">{auth.user.slice(0,2).toUpperCase()}</span>
    <button disabled={busy} onClick={()=>run(async()=>{set(await api<Session>("session",auth.csrf,undefined,"DELETE"));show(undefined);loadSites([]);ready(false);visit(false);pick([]);navigate(tabs[0])})}>Déconnexion</button>
    </div></header><section id="view">
    {banner}{lost&&<p role="alert">Données potentiellement anciennes. Vérifiez la liaison et votre session.</p>}
    {!d&&<p>Chargement du poste de collecte…</p>}
    {d&&<>
    {tab===tabs[0]&&<div className="ops">
      <div className="flex spread"><div><h1>Vue d’ensemble</h1><p>{new Date().toLocaleDateString("fr-FR",{weekday:"long",day:"numeric",month:"long",year:"numeric",timeZone:"Africa/Casablanca"})} · Poste de collecte</p></div>
      <button className="btn primary" onClick={()=>navigate("Campagne")}>{c?"Voir la campagne":"Préparer une campagne"} →</button></div>
      <div className={"opstrip "+(!d.online||lost?"bad":"")}><div><strong>{lost?"Signal indisponible":d.online?"Agent connecté":"Agent hors ligne"} · {policyLabel(lost?undefined:d.privacy)}</strong><small>{d.online&&!lost?reasons[d.privacy?.reason]:"Vérifier le tunnel et le signal de l’agent."}</small></div>
      <button className="btn" onClick={()=>navigate("Infrastructure")}>Voir le diagnostic →</button></div>
      <div className="cards">{[d.catalogue_count,picked.length,d.publications.length,d.schedules.filter(r=>r.enabled).length].map((n,i)=>
      <Metric key={i} n={n} i={i+1} title={["Sources","Sélection","Publications","Règles actives"][i]} action={()=>navigate(tabs[i+1])}/>)}</div>
      <div className="split"><div className="box pad"><h2>Catalogue par groupe</h2>
      {!loaded&&<p>Catalogue indisponible ou en cours de chargement.</p>}
      {groups.map(g=>{const n=active.filter(s=>s.group===g).length;return <button key={g} className="line" onClick={()=>navigate("Sources",g)}><span style={{flex:1}}>{g}</span><span className="bar" style={{width:"35%"}}><i style={{width:(100*n/active.length)+"%"}}/></span><b>{n}</b></button>})}</div>
      <div className="list"><div className="box pad"><h2>À traiter</h2>
      <button className="line" onClick={()=>navigate("Sources","#rights")}>Droits à confirmer<b>{loaded?pendingRights:"—"} →</b></button>
      <button className="line" onClick={()=>navigate("Sources","#section")}>Rubriques à préciser<b>{loaded?noSection:"—"} →</b></button>
      <p>Une source peut apparaître dans les deux listes.</p></div>
      <div className="box pad"><h2>Agenda</h2><button className="line" onClick={()=>navigate("Planification")}>{d.schedules.find(r=>r.enabled)?.name||"Aucun passage prévu"}<b>Planifier →</b></button></div>
      <div className="box pad"><h2>Dernière publication</h2>{d.publications[0]?<button className="line" onClick={()=>navigate("Publications")}><span dir="auto">{d.publications[0].title}</span><b>→</b></button>:<p>Aucune publication collectée.</p>}</div></div></div>
    </div>}
    {tab==="Infrastructure"&&<Infrastructure csrf={auth.csrf}/>}
    {tab==="Sources"&&<Catalogue csrf={auth.csrf} preset={preset} picked={picked} pick={pick} plan={()=>navigate("Campagne")} onSaved={()=>{invalidate(x=>x+1);void reload().catch(()=>markLost(true))}}/>}
    {tab==="Campagne"&&!c&&<CataloguePreview limits={d.limits} csrf={auth.csrf} busy={busy} online={d.online&&!lost}
      picked={picked} select={pick} diagnostic={()=>navigate("Infrastructure")}
      launch={(selection,key)=>post("campaigns",{selection,key})} openSources={()=>navigate("Sources")}/>}
            {tab === "Campagne" && c && (
              <article className="box pad currentCampaign">
                <h2>
                  {c.stopping
                    ? "Arrêt demandé"
                    : c.review
                      ? "Bilan à examiner"
                      : "Collecte en cours"}
                </h2>
                {c.period&&<p>Publications du {c.period.start.split("-").reverse().join("/")} au {c.period.end.split("-").reverse().join("/")} inclus · heure du Maroc</p>}
                <p>Début le {date(c.created)} · {c.jobs.filter(j=>j.state==="done"||j.state==="failed").length} / {c.jobs.length} traitées</p>
                {c.jobs.map((j) => (
                  <p key={j.source__key}>
                    {j.source__site__name} · {j.reason || states[j.state]}{" "}
                    {j.counts.scanned!=null&&<span>· {j.counts.matched} dans la période sur {j.counts.scanned} entrées distinctes {j.counts.matched>10?"· limité aux 10 plus récentes ":""}{j.counts.starts_late?"· le flux ne remonte pas au début de la période ":""}</span>}
                    {j.counts.pages != null && (
                      <>
                        · {j.counts.pages} pages · {j.counts.new} nouvelles · {j.counts.changed}{" "}
                        modifiées · {j.counts.same} inchangées
                      </>
                    )}
                  </p>
                ))}
                <p>
                  {c.scheduled
                    ? "Clôture automatique après 15 min de revue."
                    : "Les départs programmés sont bloqués tant que ce bilan reste ouvert."}
                </p>
                {c.review && c.jobs.some((j) => j.state === "failed") && (
                  <button
                    disabled={busy}
                    onClick={() => post("campaigns/" + c.id + "/retry", {})}
                  >
                    Reprendre les échecs
                  </button>
                )}
                <button
                  disabled={busy || c.stopping}
                  onClick={() => {
                    if (
                      confirm(
                        "Le bilan sera effacé. Les publications validées resteront disponibles.",
                      )
                    )
                      post(
                        "campaigns/" + c.id + (c.review ? "/close" : "/cancel"),
                        {},
                      );
                  }}
                >
                  {c.review ? "Clôturer" : "Arrêter"}
                </button>
              </article>
            )}

    {visited&&<div hidden={tab!=="Publications"}><Library items={d.publications} csrf={auth.csrf} reload={reload}/></div>}
    {tab==="Planification"&&<Agenda rules={d.schedules} post={post}/>}
    </>}</section></main>
  </>;
}
