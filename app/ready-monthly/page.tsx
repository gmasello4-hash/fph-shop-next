import Link from "next/link";
import {readySchedule} from "@/data/ready";
import {readyMonthly, monthlySlugs} from "@/data/readyMonthly";
import MonthlyCard from "./MonthlyCard";
import "../ready/ready.css";
import "./monthly.css";

export const metadata={title:"FPH Monthly Stories",robots:{index:false,follow:false,googleBot:{index:false,follow:false}}};

export default function ReadyMonthlyPage(){
  const monthly=new Set(monthlySlugs);
  const items=[...readySchedule.sections.flatMap(s=>s.days.flatMap(d=>d.items)),...readySchedule.unscheduled].filter(i=>!monthly.has(i.slug));
  const reelCount=items.filter(i=>i.kind==="reel"||Boolean(i.reel)).length;
  const postCount=items.length-reelCount;
  const months=[...readyMonthly].sort((a,b)=>a.volume-b.volume);

  return(
    <div className="rd-wrap rm-wrap">
      <nav className="rd-nav" aria-label="Ready views">
        <Link href="/ready" className="rd-tab">Ready to Post ({postCount})</Link>
        <Link href="/ready-to-reel" className="rd-tab">Ready to Reel ({reelCount})</Link>
        <Link href="/ready-monthly" className="rd-tab rd-tab-active" aria-current="page">Monthly Stories ({months.length})</Link>
      </nav>
      <h1 className="rd-h rm-h">Monthly Stories</h1>
      <p className="rd-sub rm-sub">The monthly Hello series, each with its Story, feed post and Pinterest pin.</p>
      {months.length?months.map(m=><MonthlyCard key={m.slug} item={m}/>):(
        <section className="rm-empty">
          <p className="rm-empty-script">Hello, a new month</p>
          <h2>Hello January is coming soon.</h2>
          <p>Each month’s Story, feed post, Pinterest pin, captions and link-sticker URL will appear here once approved.</p>
        </section>
      )}
    </div>
  );
}
