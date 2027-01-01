"use client";
import {useEffect,useRef,useState} from "react";
import {Icon,fold,dayKey} from "./ui";
import type {Entry} from "./page";

const stamp=(d:string)=>new Date(d.length===10?d+"T12:00:00Z":d).toLocaleDateString("fr-FR",{timeZone:"Africa/Casablanca",day:"numeric",month:"short",year:"numeric"});
function toggle(list:Set<number>,id:number){
 const next=new Set(list);
 if(next.has(id))next.delete(id);else next.add(id);
 return next;
}
function source(e:Entry){return e.source__site__name||"Source inconnue"}
function brand(e:Entry){return e.source__attribution||source(e)}
function Type({item}:{item:Entry}){return <span className={"type "+(item.kind==="communiqué"?"press":"")}>{item.kind}</span>}
const unique=(a:string[])=>Array.from(new Set(a)).sort();
const defaults={search:"",publisher:"",group:"",language:"",kind:"",period:"",date:"",mode:0};
export default function Library({items,csrf,reload}:{items:Entry[];csrf:string;reload:()=>Promise<void>}){
 const [f,set]=useState(defaults);
 const [wide,grid]=useState(false);
 const [size,resize]=useState(50);
 const [page,jump]=useState(0);
 const [sort,order]=useState<"title"|"published"|"source__site__name">("published");
 const [asc,reverse]=useState(false);
 const [selected,select]=useState<number>();
 const [opened,open]=useState(false);
 const [saving,setSaving]=useState(false);
 const [error,warn]=useState("");
 const stars=new Set(items.filter(p=>p.favorite).map(p=>p.id));
 const seen=new Set(items.filter(p=>p.is_read).map(p=>p.id));
 async function save(ids:number[],field:"read"|"favorite",value:boolean){
   if(saving)return;
   setSaving(true);warn("");
   try{
     const response=await fetch("/api/v1/publications/reading",{
       method:"POST",headers:{"Content-Type":"application/json","X-CSRFToken":csrf},
       body:JSON.stringify({ids,field,value})
     });
     if(!response.ok)throw Error();
     await reload();
     mark(new Set());
   }catch{warn("Modification non confirmée. Actualisez la bibliothèque.")}
   finally{setSaving(false)}
 }
 const [marked,mark]=useState(new Set<number>());
 const search=useRef<HTMLInputElement>(null);
 const listing=useRef<HTMLDivElement>(null);
 const group=(p:Entry)=>p.source__site__group||"Non classé";
 const since=f.period?dayKey(new Date(Date.now()-(Number(f.period)-1)*86400000)):"";
 const filtered=items.filter(p=>(!f.publisher||source(p)===f.publisher)&&(!f.language||p.language===f.language)
   &&(!f.group||group(p)===f.group)&&(!f.kind||p.kind===f.kind)&&(!f.date||p.published===f.date)&&p.published>=since
   &&fold([source(p),group(p),p.title,p.url,p.excerpt,p.published,p.kind,p.language].join(" ")).includes(fold(f.search)));
 const counts=[filtered.length,filtered.filter(p=>!seen.has(p.id)).length,filtered.filter(p=>stars.has(p.id)).length];
 const results=filtered.filter(p=>f.mode===0||(f.mode===1?!seen.has(p.id):stars.has(p.id)))
  .sort((a,b)=>(asc?1:-1)*a[sort].localeCompare(b[sort],"fr"));
 const pages=Math.ceil(results.length/size);
 const current=Math.min(page,Math.max(0,pages-1));
 const rows=results.slice(current*size,(current+1)*size);
 const item=rows.find(p=>p.id===selected)||rows[0];
 const pos=results.indexOf(item);
 function go(n:number){mark(new Set());jump(n);select(undefined);listing.current?.scrollTo(0,0)}
 function change(patch:Partial<typeof f>){set({...f,...patch});go(0);mark(new Set());open(false)}
 function choose(p:Entry){
   if(!p)return;
   const idx=results.indexOf(p);
   if(Math.floor(idx/size)!==current)go(Math.floor(idx/size));
   select(p.id);grid(false);open(true);
   if(f.mode!==1&&!seen.has(p.id))void save([p.id],"read",true);
 }
 useEffect(()=>{
   function key(e:KeyboardEvent){
     if(e.altKey||e.ctrlKey||e.metaKey||document.querySelector(".pub")?.closest("[hidden]"))return;
     if(e.key==="Escape"){open(false);search.current?.blur();return}
     if((e.target as Element).closest("input,select,textarea"))return;
     if(e.key==="/"){e.preventDefault();search.current?.focus()}
     if(e.key==="j"||e.key==="k")choose(results[pos+(e.key==="j"?1:-1)]);
   }
   document.addEventListener("keydown",key);
   return ()=>document.removeEventListener("keydown",key);
 });
 function fav(p:Entry){return <button disabled={saving} className={"tool "+(stars.has(p.id)?"favorite":"")} aria-pressed={stars.has(p.id)} aria-label={stars.has(p.id)?"Retirer des favoris":"Ajouter aux favoris"} onClick={e=>{e.stopPropagation();void save([p.id],"favorite",!stars.has(p.id))}}><Icon i="star"/></button>}
 function header(k:typeof sort,label:string){return <button onClick={()=>{reverse(sort===k?!asc:k!=="published");order(k);go(0)}}>{label} {sort===k?(asc?"↑":"↓"):"↕"}</button>}
 function options(k:"publisher"|"group"|"language"|"kind"|"period",label:string,title:string,values:string[][]){
   return <select aria-label={label} value={f[k]} onChange={e=>change({[k]:e.target.value})}><option value="">{title}</option>{values.map(([value,name])=><option key={value} value={value}>{name||value}</option>)}</select>
 }
 const all=rows.length>0&&rows.every(p=>marked.has(p.id));
 return <div className={"pub "+(opened?"showread":"")}>
 <div className="flex spread title-row"><div><h1>Publications <span className="total">{items.length.toLocaleString("fr-FR")}</span></h1><div className="muted">Bibliothèque privée · Lecture interne non commerciale</div></div>
 <div className="seg"><button aria-pressed={!wide} onClick={()=>grid(false)}><Icon i="read"/> Lecture</button><button aria-pressed={wide} onClick={()=>{grid(true);open(false)}}><Icon i={1}/> Tableau</button></div></div>
 {error&&<p role="alert">{error}</p>}
 <div className="box barbox"><div className="filters">
 <div className="search"><Icon i="search"/><input type="search" ref={search} aria-label="Recherche" placeholder="Titre, source, texte, URL…" value={f.search} onChange={e=>change({search:e.target.value})}/><kbd>/</kbd></div>
 {options("group","Groupe","Tous les groupes",unique(items.map(group)).map(g=>[g]))}
 {options("publisher","Source de publication","Toutes les sources",unique(items.map(source)).map(s=>[s]))}
 {options("language","Langue de publication","Langues",[["fr","Français"],["ar","Arabe"],["en","Anglais"]])}
 {options("kind","Type de publication","Tous les types",[["actualité","Actualités"],["communiqué","Communiqués"]])}
 {options("period","Période","Toutes les dates",[["1","Aujourd’hui"],["7","7 derniers jours"],["30","30 derniers jours"],["90","90 derniers jours"]])}
 <input type="date" aria-label="Date de publication" value={f.date} onChange={e=>change({date:e.target.value,period:""})}/>
 <button className="plain reset" onClick={()=>change(defaults)}>Réinitialiser</button></div>
 <div className="tabbar">{["Toutes","Non lues","Favoris"].map((s,i)=><button className={f.mode===i?"on":""} key={s} onClick={()=>change({mode:i})}>{s}<em>{counts[i]}</em></button>)}<span className="right muted">{results.length} résultat(s)</span></div></div>
 <div className={"workspace "+(wide?"wide":"")}><div className="box lib">
 {marked.size>0&&<div className="batch flex"><b>{marked.size} sélection(s)</b>
 <button disabled={saving} onClick={()=>{void save([...marked],"read",true)}}>Marquer comme lues</button>
 <button disabled={saving} onClick={()=>{void save([...marked],"favorite",true)}}>Ajouter aux favoris</button>
 <button onClick={()=>mark(new Set())}>Annuler</button></div>}
 <div className="listbox" ref={listing}>
 {rows.length?<table><thead><tr><th><input type="checkbox" aria-label="Sélectionner la page" checked={all} onChange={()=>{const next=new Set(marked);rows.forEach(p=>all?next.delete(p.id):next.add(p.id));mark(next)}}/></th><th>{header("title","Publication")}</th>
 {wide&&<><th className="col">{header("source__site__name","Source")}</th><th className="col">Groupe</th><th className="narrow">Langue</th><th className="col">Type</th></>}
 <th className="dates">{header("published","Date")}</th><th>☆</th></tr></thead>
 <tbody>{rows.map(p=><tr key={p.id} className={(seen.has(p.id)?"":"unread ")+(p===item?"current ":"")+(marked.has(p.id)?"checked":"")} onClick={()=>choose(p)}>
 <td onClick={e=>e.stopPropagation()}><input type="checkbox" aria-label={"Sélectionner "+p.title} checked={marked.has(p.id)} onChange={()=>mark(toggle(marked,p.id))}/></td>
 <td><button className="headline" dir="auto" lang={p.language} title={p.title}>{p.title}</button>{!wide&&<span className="subline"><b>{brand(p)}</b> · {p.kind} · {p.language.toUpperCase()}</span>}</td>
 {wide&&<><td>{brand(p)}</td><td>{group(p)}</td><td>{p.language.toUpperCase()}</td><td><Type item={p}/></td></>}
 <td><time className="pubdate" dateTime={p.published}>{stamp(p.published).slice(0,-5)} <span>{p.published.slice(0,4)}</span></time></td><td>{fav(p)}</td></tr>)}</tbody></table>:<div className="empty"><b>{items.length?"Aucun résultat dans cette vue":"Aucune publication collectée."}</b><button className="btn" onClick={()=>change(defaults)}>Voir la bibliothèque</button></div>}
 </div>
 <div className="pager"><span>{rows.length?current*size+1:0}–{current*size+rows.length} sur {results.length}</span>
 <select aria-label="Taille de page" value={size} onChange={e=>{resize(+e.target.value);mark(new Set());go(0)}}>{[25,50,100].map(n=><option key={n} value={n}>{n} / page</option>)}</select>
 <div className="pages"><button className="tool" aria-label="Page précédente" disabled={!current} onClick={()=>go(current-1)}><Icon i="prev"/></button>
 <input type="number" aria-label="Aller à la page" min={1} max={pages} disabled={!pages} value={pages?current+1:0} onChange={e=>go(Math.max(0,Math.min(+e.target.value,pages)-1))}/> / {pages}
 <button className="tool" aria-label="Page suivante" disabled={current+1>=pages} onClick={()=>go(current+1)}><Icon i="next"/></button></div></div></div>
 {!wide&&<div className="reader box">{item?<><div className="readhead"><div className="flex">
 <button className="tool onlymobile" aria-label="Fermer la lecture" onClick={()=>open(false)}><Icon i="close"/></button><span className="hint">Lecture</span></div>
 <div className="flex">{fav(item)}<button className="tool" aria-label="Publication précédente" disabled={pos<=0} onClick={()=>choose(results[pos-1])}><Icon i="prev"/></button>
 <button className="tool" aria-label="Publication suivante" disabled={pos>=results.length-1} onClick={()=>choose(results[pos+1])}><Icon i="next"/></button></div></div>
 <div className="readbody" key={item.url}><div className="flex spread"><Type item={item}/><span className="muted">{group(item)} · {item.language.toUpperCase()}</span></div>
 <h2 dir="auto" lang={item.language}>{item.title}</h2><div className="muted"><b>{brand(item)}</b> · {stamp(item.published)}</div>
 {item.excerpt&&<p dir="auto">{item.excerpt}</p>}
 <div className="flex"><button disabled={saving} className="btn" onClick={()=>void save([item.id],"read",!seen.has(item.id))}><Icon i="eye"/> {seen.has(item.id)?"Marquer comme non lue":"Marquer comme lue"}</button>
 {item.url.startsWith("https://")&&<a className="btn primary" href={item.url} target="_blank" rel="noopener noreferrer" referrerPolicy="no-referrer">Lire à la source ↗</a>}</div>
 <p className="muted">Ce lien ouvre le site directement depuis votre navigateur.</p>
 <div className="line">Source<b>{source(item)}</b></div><div className="line">Collectée le<b>{stamp(item.seen)}</b></div><div className="line">Mise à jour<b>{stamp(item.changed)}</b></div>
 </div></>:<div className="empty">Sélectionnez une publication.</div>}</div>}
 </div></div>
}
