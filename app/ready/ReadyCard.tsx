"use client";
import {useEffect,useState} from "react";
async function copyText(t:string){
  try{await navigator.clipboard.writeText(t);return true}catch{}
  const a=document.createElement("textarea");a.value=t;a.setAttribute("readonly","");a.style.position="fixed";a.style.opacity="0";document.body.appendChild(a);a.select();a.setSelectionRange(0,t.length);let ok=false;try{ok=document.execCommand("copy")}catch{}document.body.removeChild(a);
  if(!ok)window.prompt("Copy:",t);return ok;
}
function Btn({text,label}:{text:string;label:string}){const[d,setD]=useState(false);
  return <button type="button" className="rd-btn" onClick={async()=>{if(await copyText(text)){setD(true);setTimeout(()=>setD(false),2000)}}}>{d?"Copied!":label}</button>}
export default function ReadyCard({slug,title,feed,story,caption,url,postedKey,notice}:{slug:string;title:string;feed:string|null;story:string|null;caption:string|null;url:string;postedKey?:string;notice?:string|null}){
  const key=postedKey||`fph-posted-${slug}`;const[p,setP]=useState(false);
  useEffect(()=>{setP(localStorage.getItem(key)==="1")},[key]);
  return(<section className={`rd-card${p?" rd-posted":""}`}>
    <h2 className="rd-title">{title}</h2>
    {notice?<p className="rd-flag">{notice}</p>:null}
    <div className="rd-imgs">
      {feed?<figure><img src={feed} alt={`${title} post`} width={1080} height={1080} loading="lazy"/><a className="rd-dl" href={feed} download>Save post image</a></figure>:<p className="rd-need">Post image needed</p>}
      {story?<figure><img src={story} alt={`${title} story`} width={1080} height={1920} loading="lazy"/><a className="rd-dl" href={story} download>Save story image</a></figure>:null}
    </div>
    {caption?<><pre className="rd-cap">{caption}</pre><Btn text={caption} label="Copy caption"/></>:<p className="rd-need">Caption needed</p>}
    <p className="rd-url">{url}</p><Btn text={url} label="Copy link"/>
    <label className="rd-check"><input type="checkbox" checked={p} onChange={e=>{setP(e.target.checked);localStorage.setItem(key,e.target.checked?"1":"0")}}/> Posted</label>
  </section>);
}
