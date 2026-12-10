import {ready} from "@/data/ready";
import ReadyCard from "./ReadyCard";
import "./ready.css";
export const metadata={title:"FPH Ready to Post",robots:{index:false,follow:false,googleBot:{index:false,follow:false}}};
const SITE="https://fph-shop-next.vercel.app";
export default function Ready(){
  let lastGroup:string|null=null;
  return(<div className="rd-wrap">
  <h1 className="rd-h">Ready to Post</h1>
  <p className="rd-sub">In posting order for the current TO SCHEDULE folder. Save the image, copy the caption and shop link, then tick Posted when you’ve scheduled it. Nothing here posts for you. Only boards still to post are listed; already-scheduled boards are not on this page.</p>
  {ready.map((r,i)=>{
    const showGroup=r.group && r.group!==lastGroup;
    lastGroup=r.group||lastGroup;
    const key=r.postedKey||`${r.n??i}-${r.slug}`;
    const wrap=r.scheduled?"rd-sched-wrap":undefined;
    return(
      <div key={key} className={wrap}>
        {showGroup?<h2 className="rd-group">{r.group}</h2>:null}
        <ReadyCard slug={r.slug} title={r.title} feed={r.feed} story={r.story} caption={r.caption} url={`${SITE}/b/${r.slug}`} postedKey={r.postedKey} notice={r.notice} when={r.when} scheduled={r.scheduled} reel={r.reel} kind={r.kind} poster={r.poster} postCaption={r.postCaption} formats={r.formats}/>
      </div>
    );
  })}
</div>)}
