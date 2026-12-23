"use client";
import {useMemo,useState} from "react";
import {CATEGORIES,norm,type Category,type HomeCard} from "@/data/homeCategories";

type Filter="All"|Category;

export default function HomeBrowser({cards}:{cards:HomeCard[]}){
 const [q,setQ]=useState("");
 const [cat,setCat]=useState<Filter>("All");
 const tokens=useMemo(()=>norm(q).split(" ").filter(Boolean),[q]);
 const shown=useMemo(()=>cards.filter(c=>(cat==="All"||c.categories.includes(cat))&&tokens.every(t=>c.search.includes(t))),[cards,cat,tokens]);
 const filtered=tokens.length>0||cat!=="All";
 const clear=()=>{setQ("");setCat("All");};
 return(<>
 <div className="home-tools">
  <div className="search">
   <svg className="search-icon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" strokeWidth="1.8"/><path d="M16.5 16.5 21 21" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round"/></svg>
   <input type="search" value={q} onChange={e=>setQ(e.target.value)} placeholder="Search boards, rooms, brands…" aria-label="Search boards" autoComplete="off" enterKeyHint="search"/>
   {q&&<button type="button" className="search-clear" onClick={()=>setQ("")} aria-label="Clear search">×</button>}
  </div>
  <div className="pills" role="group" aria-label="Filter boards by category">
   {(["All",...CATEGORIES] as Filter[]).map(c=>(<button key={c} type="button" className="pill" aria-pressed={cat===c} onClick={()=>setCat(c)}>{c}</button>))}
  </div>
  <p className="count" aria-live="polite">{filtered?`Showing ${shown.length} of ${cards.length} boards`:`${cards.length} boards`}</p>
 </div>
 {shown.length===0?(<div className="empty"><p>No boards match{q?` “${q}”`:""}{cat!=="All"?` in ${cat}`:""}.</p><button type="button" className="pill" onClick={clear}>Clear filters</button></div>)
 :shown.map(b=>(<a key={b.slug} href={`/b/${b.slug}`} className="card"><img src={b.image} alt={b.title} width={1000} height={1500} loading="lazy" decoding="async"/><h2>{b.title}</h2></a>))}
 </>);
}
