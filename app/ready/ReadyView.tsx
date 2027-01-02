import Link from "next/link";
import {readySchedule as allReady,type ReadyCard as ReadyCardItem} from "@/data/ready";
import ReadyCard from "./ReadyCard";
import ReadyPosts,{type FilterMeta,type FilterEntry,type FilterSection,type FilterPosted} from "./ReadyPosts";
import {seriesForSlug} from "@/data/readySeries";
import {readyMonthly,monthlySlugs} from "@/data/readyMonthly";
import "./ready.css";

const SITE="https://fph-shop-next.vercel.app";

const monthly=new Set(monthlySlugs);

function isReelItem(item:ReadyCardItem){
  return item.kind==="reel"||Boolean(item.reel);
}

function normSearch(s:string){
  return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9]+/g," ").trim();
}
function metaFor(item:ReadyCardItem):FilterMeta{
  const series=seriesForSlug(item.slug);
  const pin=item.kind==="pinterest"&&item.pin?item.pin:null;
  const text=[item.title,item.slug,item.caption,item.postCaption,item.notice,item.label,item.when,pin?.title,pin?.description,series.label,series.aliases,pin?"pinterest pin":"instagram post"].filter(Boolean).join(" ");
  return {platform:pin?"pinterest":"instagram",series:series.id,search:normSearch(text),doneKey:item.postedKey||`fph-posted-${item.slug}`};
}

export default function ReadyView({mode}:{mode:"posts"|"reels"}){
  // Monthly Stories lives only on /ready-monthly.
  const readySchedule={...allReady,
    sections:allReady.sections.map(s=>({...s,days:s.days.map(d=>({...d,items:d.items.filter(i=>!monthly.has(i.slug))}))})),
    unscheduled:allReady.unscheduled.filter(i=>!monthly.has(i.slug)),
    posted:allReady.posted.filter(p=>!monthly.has(p.slug))};
  const wantReels=mode==="reels";
  const match=(item:ReadyCardItem)=>wantReels?isReelItem(item):!isReelItem(item);

  const postCount=
    readySchedule.sections.reduce((acc,s)=>acc+s.days.reduce((da,d)=>da+d.items.filter(i=>!isReelItem(i)).length,0),0)+
    readySchedule.unscheduled.filter(i=>!isReelItem(i)).length;
  const reelCount=
    readySchedule.sections.reduce((acc,s)=>acc+s.days.reduce((da,d)=>da+d.items.filter(i=>isReelItem(i)).length,0),0)+
    readySchedule.unscheduled.filter(i=>isReelItem(i)).length;

  const sections=readySchedule.sections
    .map(s=>({
      ...s,
      days:s.days
        .map(d=>({...d,items:d.items.filter(match)}))
        .filter(d=>d.items.length>0),
    }))
    .filter(s=>s.days.length>0);

  const unscheduled=readySchedule.unscheduled.filter(match);
  const posted=wantReels?[]:readySchedule.posted;

  if(!wantReels){
    const fSections:FilterSection[]=sections.map((s,si)=>({section:s.section,days:s.days.map(d=>({day:d.day,note:d.note,entries:d.items.map((r,i)=>({meta:metaFor(r),node:<ReadyCard key={r.postedKey||`${si}-${d.day}-${i}`} slug={r.slug} title={r.title} feed={r.feed} story={r.story} caption={r.caption} url={r.hasShopPage===false?null:`${SITE}/b/${r.slug}`} postedKey={r.postedKey} notice={r.notice} when={r.when} scheduled={r.scheduled} reel={r.reel} kind={r.kind} poster={r.poster} postCaption={r.postCaption} formats={r.formats} time={r.time} label={r.label}/>}))}))}));
    const fUnscheduled:FilterEntry[]=unscheduled.map((r,i)=>({meta:metaFor(r),node:<ReadyCard key={r.postedKey||`unsched-${i}-${r.slug}`} slug={r.slug} title={r.title} feed={r.feed} story={r.story} caption={r.caption} url={r.hasShopPage===false?null:`${SITE}/b/${r.slug}`} postedKey={r.postedKey} notice={r.notice} when={r.when} scheduled={r.scheduled} reel={r.reel} kind={r.kind} poster={r.poster} postCaption={r.postCaption} formats={r.formats} pin={r.pin} hasShopPage={r.hasShopPage}/>}));
    const fPosted:FilterPosted[]=posted.map(p=>{const series=seriesForSlug(p.slug);return {meta:{platform:"instagram",series:series.id,search:normSearch([p.title,p.slug,p.url,series.label,series.aliases,"posted instagram post"].join(" ")),doneKey:null},node:<li key={p.slug}>
                {p.feed?<img src={p.feed} alt={p.title} width={1080} height={1080} loading="lazy"/>:null}
                <span><span className="rd-postedbadge">Posted</span> {p.title}<br/><a href={p.url}>{p.url}</a></span>
              </li>}});
    return(
    <div className="rd-wrap rd-posts">
      <nav className="rd-nav" aria-label="Ready views">
        <Link href="/ready" className="rd-tab rd-tab-active">
          Ready to Post ({postCount})
        </Link>
        <Link href="/ready-to-reel" className="rd-tab">
          Ready to Reel ({reelCount})
        </Link>
        <Link href="/ready-monthly" className="rd-tab">
          Monthly Stories ({readyMonthly.length})
        </Link>
      </nav>
      <h1 className="rd-h">Ready to Post</h1>
      <p className="rd-shift">Times may shift: the queue sometimes publishes about 2 hours early and out of order.</p>
      <p className="rd-sub">
        All Instagram and Pinterest posts, grouped by day in posting order (all times CT). Save the image, copy the caption and shop link, then tick Posted when you’ve scheduled it. Nothing here posts for you.
      </p>
      <ReadyPosts sections={fSections} unscheduled={fUnscheduled} posted={fPosted}/>
    </div>
    );
  }

  return(
    <div className="rd-wrap">
      <nav className="rd-nav" aria-label="Ready views">
        <Link href="/ready" className={`rd-tab${!wantReels?" rd-tab-active":""}`}>
          Ready to Post ({postCount})
        </Link>
        <Link href="/ready-to-reel" className={`rd-tab${wantReels?" rd-tab-active":""}`}>
          Ready to Reel ({reelCount})
        </Link>
        <Link href="/ready-monthly" className="rd-tab">
          Monthly Stories ({readyMonthly.length})
        </Link>
      </nav>
      <h1 className="rd-h">{wantReels?"Ready to Reel":"Ready to Post"}</h1>
      <p className="rd-shift">Times may shift: the queue sometimes publishes about 2 hours early and out of order.</p>
      <p className="rd-sub">
        {wantReels
          ?"All Reels in one place, grouped by day in posting order (all times CT). Download the video and cover, copy the caption and shop link, then tick Posted when you’ve scheduled it. Nothing here posts for you."
          :"All Instagram and Pinterest posts, grouped by day in posting order (all times CT). Save the image, copy the caption and shop link, then tick Posted when you’ve scheduled it. Nothing here posts for you."}
      </p>
      {sections.map((s,si)=>(
        <div key={s.section} className="rd-section">
          <h2 className="rd-section-h">{s.section}</h2>
          {s.days.map(d=>(
            <div key={d.day} className="rd-day">
              <h3 className="rd-day-h">{d.day}</h3>
              {d.note?<p className="rd-daynote">{d.note}</p>:null}
              {d.items.map((r,i)=>(
                <ReadyCard key={r.postedKey||`${si}-${d.day}-${i}`} slug={r.slug} title={r.title} feed={r.feed} story={r.story} caption={r.caption} url={r.hasShopPage===false?null:`${SITE}/b/${r.slug}`} postedKey={r.postedKey} notice={r.notice} when={r.when} scheduled={r.scheduled} reel={r.reel} kind={r.kind} poster={r.poster} postCaption={r.postCaption} formats={r.formats} time={r.time} label={r.label}/>
              ))}
            </div>
          ))}
        </div>
      ))}
      {posted.length>0?(
        <div className="rd-section rd-postedsec">
          <h2 className="rd-section-h">Posted</h2>
          <p className="rd-sub">The 4 Leopard Diaries posts are already posted.</p>
          <ul className="rd-postedlist">
            {posted.map(p=>(
              <li key={p.slug}>
                {p.feed?<img src={p.feed} alt={p.title} width={1080} height={1080} loading="lazy"/>:null}
                <span><span className="rd-postedbadge">Posted</span> {p.title}<br/><a href={p.url}>{p.url}</a></span>
              </li>
            ))}
          </ul>
        </div>
      ):null}
      <details className="rd-section rd-unsched" open={wantReels}>
        <summary className="rd-section-h">Not scheduled yet ({unscheduled.length})</summary>
        {unscheduled.map((r,i)=>(
          <ReadyCard key={r.postedKey||`unsched-${i}-${r.slug}`} slug={r.slug} title={r.title} feed={r.feed} story={r.story} caption={r.caption} url={r.hasShopPage===false?null:`${SITE}/b/${r.slug}`} postedKey={r.postedKey} notice={r.notice} when={r.when} scheduled={r.scheduled} reel={r.reel} kind={r.kind} poster={r.poster} postCaption={r.postCaption} formats={r.formats} pin={r.pin} hasShopPage={r.hasShopPage}/>
        ))}
      </details>
    </div>
  );
}
