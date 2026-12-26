"use client";
import {useEffect,useState} from "react";
async function copyText(t:string){
  try{await navigator.clipboard.writeText(t);return true}catch{}
  const a=document.createElement("textarea");a.value=t;a.setAttribute("readonly","");a.style.position="fixed";a.style.opacity="0";document.body.appendChild(a);a.select();a.setSelectionRange(0,t.length);let ok=false;try{ok=document.execCommand("copy")}catch{}document.body.removeChild(a);
  if(!ok)window.prompt("Copy:",t);return ok;
}
function Btn({text,label}:{text:string;label:string}){const[d,setD]=useState(false);
  return <button type="button" className="rd-btn" onClick={async()=>{if(await copyText(text)){setD(true);setTimeout(()=>setD(false),2000)}}}>{d?"Copied!":label}</button>}
export type ReadyPin={image:string;title:string;description:string;destination:string};
export default function ReadyCard({slug,title,feed,story,caption,url,postedKey,notice,when,scheduled,reel,kind,poster,postCaption,formats,time,label,assetsNeeded,pin,hasShopPage}:{slug:string;title:string;feed:string|null;story:string|null;caption:string|null;url:string|null;postedKey?:string;notice?:string|null;when?:string|null;scheduled?:boolean;reel?:string|null;kind?:string|null;poster?:string|null;postCaption?:string|null;formats?:string[]|null;time?:string|null;label?:string|null;assetsNeeded?:boolean;pin?:ReadyPin|null;hasShopPage?:boolean}){
  const key=postedKey||`fph-posted-${slug}`;const[p,setP]=useState(false);
  const isReel=kind==="reel";const isPost=kind==="post";const isPin=kind==="pinterest"&&Boolean(pin);
  useEffect(()=>{if(!scheduled)setP(localStorage.getItem(key)==="1")},[key,scheduled]);
  if(isPin&&pin){
    return(<section className={`rd-card rd-pincard${p?" rd-posted":""}`}>
      <h2 className="rd-title">{title}</h2>
      <p className="rd-badge rd-pinbadge">PINTEREST PIN · 1000×1500</p>
      {notice?<p className="rd-flag">{notice}</p>:null}
      <div className="rd-imgs">
        <figure><img src={pin.image} alt={`${title} Pinterest pin`} width={1000} height={1500} loading="lazy"/><a className="rd-dl" href={pin.image} download>Save pin image</a></figure>
      </div>
      <p className="rd-sublabel">Pin Title</p><pre className="rd-cap">{pin.title}</pre><Btn text={pin.title} label="Copy pin title"/>
      <p className="rd-sublabel">Pin Description</p><pre className="rd-cap">{pin.description}</pre><Btn text={pin.description} label="Copy pin description"/>
      {hasShopPage===false||!pin.destination?null:<><p className="rd-sublabel">Destination URL</p><p className="rd-url"><a href={pin.destination}>{pin.destination}</a></p><Btn text={pin.destination} label="Copy destination URL"/></>}
      <label className="rd-check"><input type="checkbox" checked={p} onChange={e=>{setP(e.target.checked);localStorage.setItem(key,e.target.checked?"1":"0")}}/> Pinned</label>
    </section>);
  }
  return(<section className={`rd-card${p?" rd-posted":""}${scheduled?" rd-scheduled":""}`}>
    {time?<p className="rd-time">{time}{label?<span className="rd-label">{label}</span>:null}</p>:null}
    <h2 className="rd-title">{title}</h2>
    {formats&&formats.length?<div className="rd-badges">{formats.map(f=><p key={f} className="rd-badge">{f}</p>)}</div>:isReel?<p className="rd-badge">REEL</p>:isPost?<p className="rd-badge">POST</p>:null}
    {!time&&when?<p className="rd-when">{when}</p>:null}
    {notice?<p className="rd-flag">{notice}</p>:null}
    {assetsNeeded?<p className="rd-need">Assets needed: no image or caption found for this slot.</p>:null}
    <div className="rd-imgs">
      {reel?<figure><video src={reel} poster={poster||undefined} controls playsInline preload="metadata" width={1080} height={1920}/>{poster?<figcaption className="rd-sublabel">Reel</figcaption>:null}<a className="rd-dl" href={reel} download>Download video</a></figure>:null}
      {feed?<figure><img src={feed} alt={`${title} ${isReel&&!postCaption?"cover":"post"}`} width={1080} height={isReel&&!postCaption?1920:1080} loading="lazy"/>{postCaption?<figcaption className="rd-sublabel">Static board (post)</figcaption>:null}<a className="rd-dl" href={feed} download>{isReel&&!postCaption?"Save cover image":"Save post image"}</a></figure>:reel?null:<p className="rd-need">Post image needed</p>}
      {story?<figure><img src={story} alt={`${title} story`} width={1080} height={1920} loading="lazy"/><a className="rd-dl" href={story} download>Save story image</a></figure>:null}
    </div>
    {caption?<><p className="rd-sublabel">{postCaption?"Reel caption":"Caption"}</p><pre className="rd-cap">{caption}</pre><Btn text={caption} label="Copy caption"/></>:<p className="rd-need">Caption needed</p>}
    {postCaption?<><p className="rd-sublabel">Post caption (static board)</p><pre className="rd-cap">{postCaption}</pre><Btn text={postCaption} label="Copy post caption"/></>:null}
    {url?<><p className="rd-url">{url}</p><Btn text={url} label="Copy link"/></>:null}
    {scheduled?null:<label className="rd-check"><input type="checkbox" checked={p} onChange={e=>{setP(e.target.checked);localStorage.setItem(key,e.target.checked?"1":"0")}}/> Posted</label>}
  </section>);
}
