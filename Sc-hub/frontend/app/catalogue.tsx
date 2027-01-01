"use client";
import {Metric,fold} from "./ui";
import { useState, useEffect } from "react";
import Qualification, { rightsLabels, type Review } from "./qualification";
import Drawer, {Facets,matches,reviews,type Brief} from "./research";
export type Site = {
  research?: Brief|null;
  qualification?: Review;
  blockers?: string[];
  id?: number;
  updated?: string;
  name: string;
  url: string;
  group: string;
  kind: string;
  languages: string[];
  publisher: string;
  priority: string;
  pages: number;
  delay: number;
  notes: string;
  excerpt: boolean;
  archived: boolean;
};
const empty: Site = {
  name: "",
  url: "",
  group: "",
  kind: "",
  languages: [],
  publisher: "",
  priority: "",
  pages: 0,
  delay: 0,
  notes: "",
  excerpt: false,
  archived: false,
};
const types: Record<string, string> = {
  news: "Actualités",
  press: "Communiqués",
  both: "Les deux",
};
const priorities: Record<string, string> = {
  high: "Haute",
  normal: "Normale",
  low: "Basse",
};
const path = "/api/v1/sources/catalogue";
export default function Catalogue({ csrf, onSaved,picked,pick,plan,preset }: {picked:number[];pick:(v:number[])=>void;plan:()=>void;preset:string; csrf: string; onSaved: () => void }) {
  const [rows, setRows] = useState<Site[]>([]);
  const [edit, setEdit] = useState<Site | null>(null);
  const [review, setReview] = useState<Site | null>(null);
  const [q, filter] = useState("");
  const [lang, language] = useState("");
  const [archive, toggle] = useState(false);
  const [error, fail] = useState("");
  const [notice, notify] = useState("");
  const [pending, busy] = useState(false);
  const [filters,setFilters]=useState(preset&&!preset.startsWith("#")?["Toutes",preset]:["Toutes"]);
  const [scope,restrict]=useState(preset.startsWith("#")?preset:"");
  const [sort,order]=useState<"name"|"group"|"pages">("name");
  const [dir,direction]=useState(1);
  const [dense,compact]=useState(false);
  const [advanced,expand]=useState(false);
  const [groups,groupView]=useState(false);
  const [focus,focusRow]=useState<Site|null>(null);
  const [detail,inspect]=useState<Site|null>(null);
  const [reload,refresh]=useState(0);
  useEffect(() => {
    fetch(path, { cache: "no-store" })
      .then(async (res) => {
        if (!res.ok) throw Error();
        setRows(await res.json());
      })
      .catch(() => fail("Catalogue indisponible. Rechargez la page."));
  }, [reload]);
  function open(site: Site | null) {
    fail("");
    notify("");
    setEdit(site);
  }
  async function save(site: Site) {
    busy(true);
    fail("");
    notify("");
    try {
      const res = await fetch(path, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify(site),
      });
      const data = await res.json();
      if (!res.ok) {
        fail(data.detail || Object.values(data).flat().join(" "));
        return;
      }
      setRows((old) => [data, ...old.filter((s) => s.id !== data.id)]);
      onSaved();
      setEdit(null);
      filter("");restrict("");setFilters(["Toutes"]);
      language("");
      toggle(data.archived);
      notify(
        data.name +
          (data.archived ? " a été archivée." : " a été enregistrée."),
      );
    } catch {
      fail("Échec de l’enregistrement. Vérifiez la connexion.");
    } finally {
      busy(false);
    }
  }
  const pool=rows.filter(s=>s.archived===archive);
  const rights=(s:Site)=>!s.qualification?.rights||s.qualification.rights==="pending";
  const missing=(s:Site)=>!s.qualification?.sections?.length;
  function reset(){restrict("");filter("");language("");setFilters(["Toutes"]);groupView(false)}
  function head(k:typeof sort,label:string){return <th><button onClick={()=>{direction(k===sort?-dir:1);order(k)}}>{label} {k===sort?(dir===1?"↑":"↓"):"↕"}</button></th>}
  const list = rows.filter(
    (s) =>
      s.archived === archive &&
      matches(s,filters) && (!lang || s.languages.includes(lang) || s.research?.languages.includes(lang.toUpperCase())) &&
      (!scope||(scope==="#section"?missing(s):scope==="#picked"?picked.includes(s.id!):rights(s)))&&
      fold([s.name,s.url,s.publisher,s.group].join(" ")).includes(fold(q)),
  ).sort((a,b)=>dir*String(a[sort]).localeCompare(String(b[sort]),"fr",{numeric:true}));
  const ids=list.map(r=>r.id!);
  const all=ids.length>0&&ids.every(id=>picked.includes(id));
  const actions=(s:Site)=><div className="rowActions">
    {s.research&&<button className="btn" onClick={()=>{focusRow(null);inspect(s)}}>Dossier</button>}
    {!s.archived&&<button className="btn" onClick={()=>{focusRow(null);fail("");notify("");setReview(s)}}>Qualifier</button>}
    <button className="btn" onClick={()=>{focusRow(null);open(s)}}>Modifier</button>
    <button className="btn" disabled={pending} onClick={()=>{
      if(!s.archived&&s.qualification?.rights==="allowed"&&!window.confirm("L’archivage suspendra les droits déclarés. Continuer ?"))return;
      focusRow(null);void save({...s,archived:!s.archived});
    }}>{s.archived?"Restaurer":"Archiver"}</button></div>;
  const report = (
    <>
      {error && <p role="alert">{error}</p>}
      {notice && <p role="status">{notice}</p>}
    </>
  );
  if (review) return <Qualification site={review} csrf={csrf}
    close={()=>setReview(null)}
    saved={site=>{
      setRows(old=>[site,...old.filter(s=>s.id!==site.id)]);
      setReview(null);
      const q=site.qualification;
      notify((q?.version&&q.validated_version===q.version?"Version "+q.version+" validée pour ":"Réglages enregistrés pour ")+site.name+
        (site.blockers?.length?". Des contrôles restent à satisfaire.":". Vérifiez la sélection dans Campagne."));
      onSaved();
    }}/>;
  if (edit)
    return (
      <form
        className="catalog"
        onSubmit={(e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget);
          const values = {
            ...edit,
            ...Object.fromEntries(f),
            pages: Number(f.get("pages")),
            delay: Number(f.get("delay")),
            excerpt: f.has("excerpt"),
            languages: f.getAll("languages").map(String),
          };
          if (!values.languages.length) {
            fail("Sélectionnez au moins une langue.");
            return;
          }
          save(values as Site);
        }}
      >
        <small>CATALOGUE / MAROC</small>
        <h2>{edit.id ? "Modifier la source" : "Nouvelle source"}</h2>
        <label>
          URL de départ
          <input
            type="url"
            name="url"
            autoFocus
            dir="ltr"
            required
            maxLength={700}
            placeholder="https://"
            defaultValue={edit.url}
          />
        </label>
        <p>
          Page publique de la rubrique, sans paramètre, identifiant ou mot de
          passe. Aucun accès au site lors de l’enregistrement.
        </p>
        <section className="fields">
          <label>
            Nom de la source
            <input
              name="name"
              dir="auto"
              required
              maxLength={100}
              defaultValue={edit.name}
            />
          </label>
          <label>
            Éditeur ou institution
            <input
              name="publisher"
              dir="auto"
              maxLength={120}
              defaultValue={edit.publisher}
            />
          </label>
          <label>
            Groupe
            <input
              name="group"
              list="groups"
              required
              maxLength={40}
              defaultValue={edit.group}
            />
          </label>
          <datalist id="groups">
            {Array.from(new Set(rows.map((r) => r.group))).map((g) => (
              <option key={g}>{g}</option>
            ))}
          </datalist>
          <label>
            Contenus
            <select required name="kind" defaultValue={edit.kind}>
              <option value="" disabled>Choisir le contenu</option>
              {Object.entries(types).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
          </label>
          <fieldset>
            <legend>Langues</legend>
            {["fr", "ar", "en"].map((k) => (
              <label key={k}>
                <input
                  name="languages"
                  type="checkbox"
                  value={k}
                  defaultChecked={edit.languages.includes(k)}
                />
                {k === "fr" ? "Français" : k === "ar" ? "Arabe" : "Anglais"}
              </label>
            ))}
          </fieldset>
          <label>
            Priorité
            <select required name="priority" defaultValue={edit.priority}>
              <option value="" disabled>Choisir la priorité</option>
              {Object.entries(priorities).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
          </label>
          <label>
            Pages maximum par passage
            <input
              name="pages"
              type="number"
              min={1}
              max={500}
              required
              defaultValue={edit.pages||""}
            />
          </label>
          <label>
            Délai minimum entre requêtes (s)
            <input
              name="delay"
              type="number"
              min={1}
              max={86400}
              required
              defaultValue={edit.delay||""}
            />
          </label>
        </section>
        <label>
          Conditions d’utilisation et consignes
          <textarea
            maxLength={500}
            name="notes"
            placeholder="Chemins permis, fréquence, justification des droits…"
            defaultValue={edit.notes}
          />
        </label>
        <label>
          <input type="checkbox" name="excerpt" defaultChecked={edit.excerpt} />{" "}
          Conservation d’extraits autorisée
        </label>
        <p>
          L’enregistrement ne lance aucune requête externe. Les droits de collecte,
          le trajet réseau et le plan d’extraction restent à valider.
          {edit.qualification?.version && " Modifier le périmètre suspend l’autorisation. Changer l’URL supprime les anciennes rubriques."}
        </p>
        {report}
        <button disabled={pending}>Enregistrer la source</button>
        <button
          className="light"
          type="button"
          disabled={pending}
          onClick={() => open(null)}
        >
          Annuler
        </button>
      </form>
    );
  return (
    <article className="catalog sourceView">
      <div className="flex spread heading"><h1>Sources</h1><div className="flex"><button className="btn" onClick={()=>open(empty)}>+ Ajouter une source</button>
      <button className="btn primary" onClick={plan}>Préparer la sélection →</button></div></div>
      <div className="cards">
        <Metric title="Sources inscrites" n={pool.length} i={1} action={reset}/>
        <Metric title="Groupes métier" n={new Set(pool.map(s=>s.group)).size} i={6} action={()=>groupView(!groups)}/>
        <Metric title="Droits à confirmer" n={pool.filter(rights).length} i={2} action={()=>{reset();restrict("#rights")}}/>
        <Metric title="Rubriques à préciser" n={pool.filter(missing).length} i={3} action={()=>{reset();restrict("#section")}}/>
      </div>
      {groups&&<div className="box pad">{Array.from(new Set(pool.map(s=>s.group))).sort().map(g=><button key={g} className="line" onClick={()=>{reset();setFilters(["Toutes",g])}}>{g}<b>{pool.filter(s=>s.group===g).length} →</b></button>)}</div>}
      {detail&&<Drawer site={detail} csrf={csrf} close={()=>inspect(null)} refresh={()=>refresh(n=>n+1)}/>}
      {focus&&<dialog ref={el=>{if(el&&!el.open)el.showModal()}} onCancel={()=>focusRow(null)}>
        <div className="flex spread"><span className="hint">Fiche source</span><button className="btn" onClick={()=>focusRow(null)}>Fermer</button></div>
        <h1>{focus.name}</h1><p>{focus.url}</p>
        {Object.entries({"Groupe":focus.group,"Publication":types[focus.kind],"Langues de collecte":focus.languages.join(" / ").toUpperCase(),"Priorité":priorities[focus.priority],"Pages maximum":focus.pages,"Délai":focus.delay+" s","Droits":rightsLabels[focus.qualification?.rights||"pending"],"Rubriques":focus.qualification?.sections?.length||0,"Canaux repérés":focus.research?.channels.join(", ")||"—","Revue":reviews[focus.research?.review||""]||"—"}).map(([k,v])=><div key={k} className="line">{k}<b>{v}</b></div>)}
        <p className="note">L’ajout à la sélection ne lance aucune collecte.</p>{actions(focus)}</dialog>}
      {report}
      <div className="box">
       <div className="tools">
       <input type="search" aria-label="Rechercher une source" placeholder="Rechercher un nom, domaine, groupe…" value={q} onChange={e=>filter(e.target.value)}/>
       <select aria-label="Groupe métier" value={filters[1]||""} onChange={e=>{const v=filters.slice();v[1]=e.target.value;setFilters(v)}}><option value="">Tous les groupes</option>{Array.from(new Set(pool.map(s=>s.group))).sort().map(g=><option key={g}>{g}</option>)}</select>
       <select value={scope} aria-label="Rubriques" onChange={e=>restrict(e.target.value)}><option value="">Toutes les rubriques</option><option value="#section">À préciser</option><option value="#rights">Droits à confirmer</option><option value="#picked">Ma sélection</option></select>
       <select aria-label="Langue" value={lang} onChange={e=>language(e.target.value)}><option value="">Toutes langues</option><option value="fr">Français</option><option value="ar">Arabe</option><option value="en">Anglais</option></select>
       <button className="btn" onClick={()=>compact(!dense)}>{dense?"Confort":"Compact"}</button>
       <button className="btn" aria-expanded={advanced} onClick={()=>expand(!advanced)}>Filtres {filters.slice(2).some(Boolean)||filters[0]!=="Toutes"?"●":""}</button>
       </div>
       {advanced&&<div className="pad"><select aria-label="État" value={archive?"archived":"pending"} onChange={e=>{reset();toggle(e.target.value==="archived")}}><option value="pending">À qualifier</option><option value="archived">Archivées</option></select>
       <Facets rows={pool} value={filters} set={v=>{if(v.length===1)reset();setFilters(v)}}/></div>}
       <div className="scopeHint muted" style={{padding:"0 16px"}}>Cliquez sur le nom pour modifier la fiche. Le filtre de langue inclut les langues repérées dans le dossier. La colonne indique les langues de collecte.</div>
       <div className="scroll siteList"><table className={dense?"dense":""}><thead><tr><th><input type="checkbox" disabled={archive||!ids.length} aria-label="Toutes les lignes visibles" checked={all} onChange={()=>pick(all?picked.filter(id=>!ids.includes(id)):Array.from(new Set([...picked,...ids])))}/></th>
       {head("name","Source")}{head("group","Groupe")}<th>Qualification</th><th>Langues</th>{head("pages","Pages")}<th>Actions</th></tr></thead>
       <tbody>{list.map(s=><tr className={"sourceRow "+(picked.includes(s.id!)?"chosen":"")} key={s.id}><td><input type="checkbox" aria-label={"Sélectionner "+s.name} disabled={archive} checked={picked.includes(s.id!)} onChange={()=>pick(picked.includes(s.id!)?picked.filter(id=>id!==s.id):[...picked,s.id!])}/></td>
       <td><button onClick={()=>focusRow(s)} title={s.name+" · "+s.url}><i className="monogram">{s.name.slice(0,2).toUpperCase()}</i><span dir="auto">{s.name}</span></button></td><td>{s.group}</td><td><span className={s.qualification?.rights==="allowed"?"tag":"badge"}>{rightsLabels[s.qualification?.rights||"pending"]}</span>{s.qualification?.version&&s.qualification.sections?.some(r=>r.format==="rss"||r.format==="atom")?<small style={{display:"block"}}>{s.qualification.validated_version===s.qualification.version?"Flux validé · v"+s.qualification.version:"Flux à valider"}</small>:null}</td><td>{s.languages.join(" / ").toUpperCase()}</td><td>{s.pages}</td><td>{actions(s)}</td></tr>)}</tbody></table>
       {!list.length&&<div className="pad">Aucune source pour ces filtres. <button className="btn" onClick={reset}>Réinitialiser</button></div>}</div>
       <div className="foot"><span>{list.length} sur {pool.length} sources · <b>{picked.length} sélectionnée(s)</b></span><div className="flex"><button onClick={reset}>Réinitialiser</button>{picked.length>0&&<button onClick={()=>pick([])}>Vider la sélection</button>}<button className="btn" onClick={plan}>Préparer la campagne →</button></div></div>
      </div>
    </article>
  );
}
