"use client";
import {useEffect,useMemo,useState,type ReactNode} from "react";
import {READY_SERIES} from "@/data/readySeries";

export type FilterMeta={platform:"instagram"|"pinterest";series:string;search:string;doneKey:string|null};
export type FilterEntry={meta:FilterMeta;node:ReactNode};
export type FilterDay={day:string;note:string|null;entries:FilterEntry[]};
export type FilterSection={section:string;days:FilterDay[]};
export type FilterPosted={meta:FilterMeta;node:ReactNode};

type Platform="all"|"instagram"|"pinterest";

function norm(s:string){
  return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9]+/g," ").trim();
}
function readDone(keys:string[]){
  const out=new Set<string>();
  try{for(const k of keys)if(localStorage.getItem(k)==="1")out.add(k)}catch{}
  return out;
}
function plural(n:number,one:string,many:string){return `${n} ${n===1?one:many}`}

export default function ReadyPosts({sections,unscheduled,posted}:{sections:FilterSection[];unscheduled:FilterEntry[];posted:FilterPosted[]}){
  const [q,setQ]=useState("");
  const [platform,setPlatform]=useState<Platform>("all");
  const [series,setSeries]=useState("all");
  const [hideDone,setHideDone]=useState(false);
  const [done,setDone]=useState<Set<string>>(new Set());

  const allKeys=useMemo(()=>{
    const ks=new Set<string>();
    const add=(m:FilterMeta)=>{if(m.doneKey)ks.add(m.doneKey)};
    sections.forEach(s=>s.days.forEach(d=>d.entries.forEach(e=>add(e.meta))));
    unscheduled.forEach(e=>add(e.meta));
    return [...ks];
  },[sections,unscheduled]);

  // Mirror the existing per-card "Posted"/"Pinned" checkboxes (localStorage) so "Hide done" can use them.
  useEffect(()=>{
    const refresh=()=>setDone(readDone(allKeys));
    refresh();
    document.addEventListener("change",refresh);
    window.addEventListener("storage",refresh);
    window.addEventListener("pageshow",refresh);
    return()=>{document.removeEventListener("change",refresh);window.removeEventListener("storage",refresh);window.removeEventListener("pageshow",refresh)};
  },[allKeys]);

  const tokens=useMemo(()=>norm(q).split(" ").filter(Boolean),[q]);
  const isDone=(m:FilterMeta)=>Boolean(m.doneKey&&done.has(m.doneKey));
  const base=(m:FilterMeta)=>tokens.every(t=>m.search.includes(t))&&(!hideDone||!isDone(m));
  const plat=(m:FilterMeta)=>platform==="all"||m.platform===platform;
  const ser=(m:FilterMeta)=>series==="all"||m.series===series;
  const show=(m:FilterMeta)=>base(m)&&plat(m)&&ser(m);

  const every=useMemo(()=>{
    const a:FilterMeta[]=[];
    sections.forEach(s=>s.days.forEach(d=>d.entries.forEach(e=>a.push(e.meta))));
    unscheduled.forEach(e=>a.push(e.meta));
    return a;
  },[sections,unscheduled]);

  const platformCount=(p:Platform)=>every.filter(m=>base(m)&&(p==="all"||m.platform===p)&&(series==="all"||m.series===series)).length;
  const seriesCount=(id:string)=>every.filter(m=>base(m)&&plat(m)&&(id==="all"||m.series===id)).length+posted.filter(p=>base(p.meta)&&plat(p.meta)&&(id==="all"||p.meta.series===id)).length;
  const chips=READY_SERIES.filter(s=>seriesCount(s.id)>0||((series===s.id)&&(every.some(m=>m.series===s.id)||posted.some(p=>p.meta.series===s.id))));

  const shownCount=every.filter(show).length;
  const shownPins=every.filter(m=>show(m)&&m.platform==="pinterest").length;
  const shownIg=shownCount-shownPins;
  const postedShown=posted.filter(p=>show(p.meta));
  const active=tokens.length>0||platform!=="all"||series!=="all"||hideDone;
  const seriesName=series==="all"?null:(READY_SERIES.find(s=>s.id===series)?.label||series);

  let summary:string;
  if(platform==="pinterest")summary=`Showing ${plural(shownPins,"Pinterest pin","Pinterest pins")}`;
  else if(platform==="instagram")summary=`Showing ${plural(shownIg,"Instagram post","Instagram posts")}`;
  else summary=`Showing ${shownCount} ${shownCount===1?"card":"cards"} (${shownIg} Instagram · ${shownPins} Pinterest)`;
  if(seriesName)summary+=` in ${seriesName}`;
  if(q.trim())summary+=` matching “${q.trim()}”`;
  if(hideDone)summary+=", hiding done";

  const clear=()=>{setQ("");setPlatform("all");setSeries("all");setHideDone(false)};

  const unschedShown=unscheduled.filter(e=>show(e.meta));
  const secShown=sections.map(s=>({
    section:s.section,
    days:s.days.map(d=>({...d,entries:d.entries.filter(e=>show(e.meta))})).filter(d=>d.entries.length>0),
  })).filter(s=>s.days.length>0);
  const nothing=unschedShown.length===0&&secShown.length===0&&postedShown.length===0;

  return(<>
    <div className="rd-tools" role="search" aria-label="Find boards and pins">
      <div className="rd-search">
        <svg className="rd-search-icon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" strokeWidth="1.8"/><path d="M16.5 16.5 21 21" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round"/></svg>
        <input type="search" value={q} onChange={e=>setQ(e.target.value)} placeholder="Search boards, series, pins…" aria-label="Search boards, series and pins" autoComplete="off" enterKeyHint="search"/>
        {q&&<button type="button" className="rd-search-clear" onClick={()=>setQ("")} aria-label="Clear search">×</button>}
      </div>
      <div className="rd-pills" role="group" aria-label="Filter by platform">
        {([["all","All"],["instagram","Instagram"],["pinterest","Pinterest"]] as [Platform,string][]).map(([p,label])=>(
          <button key={p} type="button" className="rd-pill" aria-pressed={platform===p} onClick={()=>setPlatform(p)}>{label} ({platformCount(p)})</button>
        ))}
        <label className="rd-hide"><input type="checkbox" checked={hideDone} onChange={e=>setHideDone(e.target.checked)}/> Hide done</label>
      </div>
      <div className="rd-chips" role="group" aria-label="Filter by series or collection">
        <button type="button" className="rd-chip" aria-pressed={series==="all"} onClick={()=>setSeries("all")}>All series ({seriesCount("all")})</button>
        {chips.map(s=>(
          <button key={s.id} type="button" className="rd-chip" aria-pressed={series===s.id} onClick={()=>setSeries(series===s.id?"all":s.id)}>{s.short} ({seriesCount(s.id)})</button>
        ))}
      </div>
      <div className="rd-summary">
        <p className="rd-count" aria-live="polite">{summary}</p>
        {active?<button type="button" className="rd-reset" onClick={clear}>Clear filters</button>:null}
      </div>
    </div>

    {nothing?(
      <div className="rd-empty"><p>Nothing matches these filters.</p><button type="button" className="rd-pill" onClick={clear}>Clear filters</button></div>
    ):null}

    {unschedShown.length>0?(
      <details className="rd-section rd-unsched" open>
        <summary className="rd-section-h">Not scheduled yet ({unschedShown.length})</summary>
        {unschedShown.map(e=>e.node)}
      </details>
    ):null}

    {secShown.map(s=>{
      const n=s.days.reduce((a,d)=>a+d.entries.length,0);
      return(
        <details key={s.section+(active?"-f":"")} className="rd-section rd-collapse rd-older" open={active}>
          <summary className="rd-section-h">{s.section} ({n})</summary>
          {s.days.map(d=>(
            <div key={d.day} className="rd-day">
              <h3 className="rd-day-h">{d.day}</h3>
              {d.note?<p className="rd-daynote">{d.note}</p>:null}
              {d.entries.map(e=>e.node)}
            </div>
          ))}
        </details>
      );
    })}

    {postedShown.length>0?(
      <details key={"posted"+(active?"-f":"")} className="rd-section rd-postedsec rd-collapse" open={active&&(tokens.length>0||series!=="all")}>
        <summary className="rd-section-h">Posted ({postedShown.length})</summary>
        <p className="rd-sub">The 4 Leopard Diaries posts are already posted.</p>
        <ul className="rd-postedlist">
          {postedShown.map(p=>p.node)}
        </ul>
      </details>
    ):null}
  </>);
}
