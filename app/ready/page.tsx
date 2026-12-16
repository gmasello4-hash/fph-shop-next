import {readySchedule} from "@/data/ready";
import ReadyCard from "./ReadyCard";
import "./ready.css";
export const metadata={title:"FPH Ready to Post",robots:{index:false,follow:false,googleBot:{index:false,follow:false}}};
const SITE="https://fph-shop-next.vercel.app";
export default function Ready(){
  const {sections,posted,unscheduled}=readySchedule;
  return(<div className="rd-wrap">
  <h1 className="rd-h">Ready to Post</h1>
  <p className="rd-shift">Times may shift: the queue sometimes publishes about 2 hours early and out of order.</p>
  <p className="rd-sub">Grouped by day in posting order (all times CT). Save the image, copy the caption and shop link, then tick Posted when you’ve scheduled it. Nothing here posts for you.</p>
  {sections.map((s,si)=>(
    <div key={s.section} className="rd-section">
      <h2 className="rd-section-h">{s.section}</h2>
      {s.days.map(d=>(
        <div key={d.day} className="rd-day">
          <h3 className="rd-day-h">{d.day}</h3>
          {d.note?<p className="rd-daynote">{d.note}</p>:null}
          {d.items.map((r,i)=>(
            <ReadyCard key={r.postedKey||`${si}-${d.day}-${i}`} slug={r.slug} title={r.title} feed={r.feed} story={r.story} caption={r.caption} url={`${SITE}/b/${r.slug}`} postedKey={r.postedKey} notice={r.notice} when={r.when} scheduled={r.scheduled} reel={r.reel} kind={r.kind} poster={r.poster} postCaption={r.postCaption} formats={r.formats} time={r.time} label={r.label}/>
          ))}
        </div>
      ))}
    </div>
  ))}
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
  <details className="rd-section rd-unsched">
    <summary className="rd-section-h">Not scheduled yet ({unscheduled.length})</summary>
    {unscheduled.map((r,i)=>(
      <ReadyCard key={r.postedKey||`unsched-${i}-${r.slug}`} slug={r.slug} title={r.title} feed={r.feed} story={r.story} caption={r.caption} url={`${SITE}/b/${r.slug}`} postedKey={r.postedKey} notice={r.notice} when={r.when} scheduled={r.scheduled} reel={r.reel} kind={r.kind} poster={r.poster} postCaption={r.postCaption} formats={r.formats}/>
    ))}
  </details>
</div>)}
