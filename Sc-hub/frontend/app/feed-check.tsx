"use client";
import {useState} from "react";

const atom = "http://www.w3.org/2005/Atom";
const xml = "http://www.w3.org/XML/1998/namespace";
const months = "jan feb mar apr may jun jul aug sep oct nov dec".split(" ");

function validDate(value:string, isAtom:boolean) {
  const iso = /^(\d{4})-(\d\d)-(\d\d)T\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)$/i.exec(value);
  const rss = /^(?:[a-z]{3}, )?(\d{1,2}) ([a-z]{3}) (\d{4}) \d\d:\d\d(?::\d\d)? (?:GMT|UT|[+-]\d{4})$/i.exec(value);
  if (!iso && (isAtom || !rss)) return false;
  const [year,month,day] = iso ? iso.slice(1,4).map(Number)
    : [Number(rss![3]), months.indexOf(rss![2].toLowerCase())+1, Number(rss![1])];
  return year>=1000 && month>0 && month<=12 && day>0 &&
    day<=new Date(Date.UTC(year,month,0)).getUTCDate() &&
    !/T24:| 24:/.test(value) && Number.isFinite(Date.parse(value));
}

function check(sample:string, origin:string, budget:number) {
  const input = sample.trim().replace(/^<\?xml\s[^?]*\?>/,"");
  if (!input || input.length>60000 || /<!DOCTYPE|<!ENTITY|<\?|<\s*(?:\w+:)?(?:script|style)\b/i.test(input))
    return "XML refusé · 60 000 caractères maximum, sans DTD, entités déclarées, scripts ni instructions.";
  const doc = new DOMParser().parseFromString(input,"application/xml");
  const root = doc.documentElement;
  if (!root || doc.getElementsByTagNameNS("*","parsererror").length) return "XML illisible.";
  const isAtom = root.localName==="feed" && root.namespaceURI===atom;
  if (!isAtom && (root.localName!=="rss" || root.namespaceURI || root.getAttribute("version")!=="2.0"))
    return "Format non pris en charge · RSS 2.0 ou Atom attendu.";
  const nodes = Array.from(doc.getElementsByTagName("*"));
  if (nodes.length>3000 || nodes.some(n=>n.hasAttributeNS(xml,"base")))
    return "Structure trop complexe ou base de liens redéfinie.";
  const children = (e:Element, name:string) => Array.from(e.children)
    .filter(c=>c.namespaceURI===root.namespaceURI && c.localName===name);
  const field = (e:Element,name:string) => {
    const found=children(e,name);
    return found.length===1 ? found[0].textContent?.trim()||"" : "";
  };
  const channels = isAtom ? [root] : children(root,"channel");
  if (channels.length!==1) return "Un seul canal RSS est attendu.";
  const channel=channels[0];
  const entries=children(channel,isAtom?"entry":"item");
  if (!entries.length || entries.length>500) return "Échantillon attendu · 1 à 500 entrées.";
  const paths=new Set<string>();
  const languages=new Set<string>();
  const issues: string[]=[];
  let duplicates=0;
  const source=new URL(origin);
  entries.forEach((entry,i)=>{
    const problems:string[]=[];
    const title=field(entry,"title");
    if (!title || title.length>240) problems.push("titre absent, ambigu ou trop long");
    const date=isAtom && children(entry,"published").length ? "published" : isAtom ? "updated" : "pubDate";
    if (!validDate(field(entry,date), isAtom)) problems.push("date absente ou invalide");
    const lang=(entry.getAttributeNS(xml,"lang") ?? channel.getAttributeNS(xml,"lang")
      ?? field(channel,"language")).toLowerCase();
    if (!/^(fr|ar|en)(-[a-z0-9]+)*$/.test(lang)) problems.push("langue à confirmer");
    else languages.add(lang.slice(0,2).toUpperCase());
    const links=children(entry,"link").filter(l=>!isAtom || (l.getAttribute("rel")||"alternate")==="alternate");
    const href=links.length!==1 ? "" : isAtom ? links[0].getAttribute("href")||"" : field(entry,"link");
    let path="";
    try {
      const link=new URL(href);
      if (source.protocol!=="https:" || link.origin!==source.origin || link.protocol!=="https:" ||
          !href.startsWith("https://"+source.host+"/") || href.length>700 ||
          /[\s\\?#%]|\/\.{1,2}(?:\/|$)/.test(href) || link.pathname.includes("//") ||
          !/^\/[\w./~-]+$/.test(link.pathname)) throw Error();
      path=link.pathname;
    } catch {problems.push("lien HTTPS simple du même site requis")}
    if (problems.length) issues.push("Entrée "+(i+1)+" · "+problems.join(", "));
    else if (paths.has(path)) duplicates++;
    else paths.add(path);
  });
  return [(isAtom?"Atom":"RSS 2.0")+" · "+entries.length+" entrée(s) · "+([...languages].join(", ")||"langue inconnue"),
    paths.size+" lien(s) distinct(s) conforme(s) · "+duplicates+" doublon(s) · "+issues.length+" à revoir",
    "Plafond interne · "+budget+" pages, découverte comprise. Aucun lancement.",
    ...issues.slice(0,5), ...(issues.length>5?["Autres erreurs masquées."]:[])].join("\n");
}

export default function FeedCheck({origin,pages}:{origin:string,pages:number}) {
  const [sample,set]=useState("");
  const [report,show]=useState("");
  function change(value:string){set(value);show("")}
  return <details>
    <summary>Tester un flux RSS ou Atom hors ligne</summary>
    <p>Collez un échantillon XML expurgé et autorisé. Le navigateur vérifie les métadonnées sans ouvrir les liens, transmettre le XML ni modifier la fiche.</p>
    <label>XML du flux
      <textarea dir="ltr" autoComplete="off" spellCheck={false} value={sample}
        onChange={e=>change(e.target.value)} placeholder="RSS 2.0 ou Atom · 60 000 caractères maximum"/>
    </label>
    <button type="button" disabled={!sample.trim()} onClick={()=>show(check(sample,origin,Math.min(10,pages)))}>Analyser le flux</button>
    <button type="button" className="light" onClick={()=>change("")}>Effacer le XML</button>
    {report&&<p role="status" style={{whiteSpace:"pre-line"}}>{report}</p>}
  </details>
}
