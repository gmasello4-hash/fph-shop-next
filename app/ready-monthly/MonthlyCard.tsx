"use client";
import {useEffect,useRef,useState} from "react";
import type {ReadyMonthly} from "@/data/readyMonthly";

const SITE="https://fph-shop-next.vercel.app";
const STATUS={ready:"Ready to post",scheduled:"Scheduled",posted:"Posted"};

async function copyText(t:string){
  try{await navigator.clipboard.writeText(t);return true}catch{}
  const a=document.createElement("textarea");
  a.value=t;a.setAttribute("readonly","");a.style.position="fixed";a.style.opacity="0";a.style.fontSize="16px";
  document.body.appendChild(a);a.select();a.setSelectionRange(0,t.length);
  let ok=false;try{ok=document.execCommand("copy")}catch{}
  document.body.removeChild(a);
  if(!ok)window.prompt("Copy:",t);
  return ok;
}

function CopyButton({text,label,primary}:{text:string;label:string;primary?:boolean}){
  const[copied,setCopied]=useState(false);
  useEffect(()=>{if(!copied)return;const t=setTimeout(()=>setCopied(false),2000);return()=>clearTimeout(t)},[copied]);
  return <button type="button" className={`rm-btn${primary?" rm-primary":""}`} onClick={async()=>{if(await copyText(text))setCopied(true)}} aria-live="polite">{copied?"Copied!":label}</button>;
}

function imageType(blob:Blob,src:string){
  if(blob.type.startsWith("image/"))return blob.type;
  const clean=src.split(/[?#]/)[0].toLowerCase();
  if(clean.endsWith(".jpg")||clean.endsWith(".jpeg"))return "image/jpeg";
  if(clean.endsWith(".webp"))return "image/webp";
  return "image/png";
}

function supportsFileShare(){
  return typeof navigator!=="undefined"&&typeof navigator.share==="function"&&typeof navigator.canShare==="function";
}

function SaveImage({src,filename,label,primary,preload}:{src:string;filename:string;label:string;primary?:boolean;preload?:boolean}){
  const fileRef=useRef<File|null>(null);
  const pending=useRef<Promise<File>|null>(null);
  const sharing=useRef(false);
  const[notice,setNotice]=useState<string>("");
  const[manual,setManual]=useState(false);

  function load():Promise<File>{
    if(fileRef.current)return Promise.resolve(fileRef.current);
    if(pending.current)return pending.current;
    pending.current=fetch(src).then(async res=>{
      if(!res.ok)throw new Error("Image could not be loaded");
      const blob=await res.blob();
      const type=imageType(blob,src);
      const ext=type==="image/jpeg"?"jpg":type==="image/webp"?"webp":"png";
      const file=new File([blob],`${filename}.${ext}`,{type});
      fileRef.current=file;
      return file;
    }).finally(()=>{pending.current=null});
    return pending.current;
  }

  // Fetch ahead of the tap so iOS Safari can open the share sheet during the same user gesture.
  useEffect(()=>{
    if(preload&&supportsFileShare())load().catch(()=>{});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  },[src,preload]);

  function prepare(){if(supportsFileShare())load().catch(()=>{});}

  function showFallback(message:string){
    setManual(true);
    setNotice(message);
  }

  async function share(file:File,win?:Window|null){
    if(!supportsFileShare()||!navigator.canShare({files:[file]})){
      if(win)win.location.href=src;
      else{
        const opened=window.open(src,"_blank");
        if(opened)opened.opener=null;
        else showFallback("Open the full-size image, then press and hold it to save.");
      }
      return;
    }
    try{
      win?.close();
      await navigator.share({files:[file]});
      setNotice("");
    }catch(e){
      const name=e instanceof Error||e instanceof DOMException?(e as DOMException).name:"";
      if(name==="AbortError")return;
      if(name==="NotAllowedError"&&fileRef.current){
        showFallback("The image is ready. Tap Save again, or open the full-size image and press and hold it to save.");
        return;
      }
      showFallback("Open the full-size image, then press and hold it to save.");
    }
  }

  function onClick(e:React.MouseEvent<HTMLAnchorElement>){
    setNotice("");setManual(false);
    if(!supportsFileShare())return; // Default: open the full-size image in a new tab.
    const file=fileRef.current;
    if(file){
      try{
        if(!navigator.canShare({files:[file]}))return;
      }catch{return;}
      e.preventDefault();
      if(sharing.current)return;
      sharing.current=true;
      void share(file).finally(()=>{sharing.current=false});
      return;
    }
    e.preventDefault();
    if(sharing.current)return;
    sharing.current=true;
    setNotice("Preparing image…");
    void load().then(async f=>{
      setNotice("");
      await share(f);
    }).catch(()=>{
      showFallback("The image could not be shared. Open the full-size image, then press and hold it to save.");
    }).finally(()=>{sharing.current=false});
  }

  return(
    <div className="rm-save">
      <a className={`rm-btn${primary?" rm-primary":""}`} href={src} target="_blank" rel="noopener noreferrer"
        onClick={onClick} onPointerDown={prepare} onFocus={prepare}>{label}</a>
      {notice?<p className="rm-hint" role="status">{notice}</p>:null}
      {manual?<a className="rm-btn" href={src} target="_blank" rel="noopener noreferrer">Open full-size image</a>:null}
    </div>
  );
}

export default function MonthlyCard({item}:{item:ReadyMonthly}){
  const title=`Hello ${item.month}`;
  const url=`${SITE}/b/${item.slug}`;
  return(
    <section className="rm-card" id={item.slug}>
      <header className="rm-cardhead">
        <p className="rm-volume">VOLUME {String(item.volume).padStart(2,"0")} OF 12</p>
        <h2>{title}</h2>
        <p className="rm-status">{STATUS[item.status]}</p>
      </header>

      <figure className="rm-figure rm-story">
        <figcaption className="rm-label">Story · 1080×1920</figcaption>
        <a href={item.storyImage} target="_blank" rel="noopener noreferrer" aria-label={`Open full-size ${title} Story image`}>
          <img src={item.storyImage} alt={`${title} Story`} width={1080} height={1920}/>
        </a>
        <SaveImage src={item.storyImage} filename={`fph-${item.slug}-story`} label="Save Story image" primary preload/>
        <p className="rm-hint">Choose Save Image from the share menu, or press and hold the Story image to save it.</p>
      </figure>

      <div className="rm-actions">
        <CopyButton text={url} label="Copy link-sticker URL" primary/>
        <p className="rm-url"><a href={url}>{url}</a></p>
        <CopyButton text={item.caption} label="Copy caption"/>
      </div>

      <figure className="rm-figure rm-secondary">
        <figcaption className="rm-label">Instagram feed post · 1080×1350</figcaption>
        <img src={item.feedImage} alt={`${title} Instagram feed post`} width={1080} height={1350} loading="lazy"/>
        <SaveImage src={item.feedImage} filename={`fph-${item.slug}-feed`} label="Save feed image"/>
        <a className="rm-download" href={item.feedImage} download={`fph-${item.slug}-feed${item.feedImage.toLowerCase().match(/\.(png|jpe?g|webp)(?=$|[?#])/)?.[0]||""}`}>Download feed image</a>
      </figure>

      <figure className="rm-figure">
        <figcaption className="rm-label">Pinterest pin · 1000×1500</figcaption>
        <img src={item.pinImage} alt={`${title} Pinterest pin`} width={1000} height={1500} loading="lazy"/>
        <SaveImage src={item.pinImage} filename={`fph-${item.slug}-pin`} label="Save pin image"/>
        <a className="rm-download" href={item.pinImage} download={`fph-${item.slug}-pin${item.pinImage.toLowerCase().match(/\.(png|jpe?g|webp)(?=$|[?#])/)?.[0]||""}`}>Download pin image</a>
      </figure>

      <div className="rm-copy">
        <p className="rm-label">Caption</p>
        <pre className="rm-text">{item.caption}</pre>
        <CopyButton text={item.caption} label="Copy caption"/>
      </div>

      <div className="rm-copy">
        <p className="rm-label">Pinterest title</p>
        <pre className="rm-text">{item.pinterestTitle}</pre>
        <CopyButton text={item.pinterestTitle} label="Copy pin title"/>
        <p className="rm-label">Pinterest description</p>
        <pre className="rm-text">{item.pinterestDescription}</pre>
        <CopyButton text={item.pinterestDescription} label="Copy pin description"/>
      </div>
    </section>
  );
}
