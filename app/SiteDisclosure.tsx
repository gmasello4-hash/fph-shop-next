"use client";
import {usePathname} from "next/navigation";
// Boards whose products are not Amazon links show their own affiliate disclosure instead of the Amazon Associate line.
const disclosures:Record<string,string>={
  "/b/the-kathy-kuo-edit":"This post contains affiliate links. As a Kathy Kuo Home affiliate, I may earn a commission from qualifying purchases.",
};
export default function SiteDisclosure(){
  const path=(usePathname()||"").replace(/\/$/,"");
  return <p className="disc">{disclosures[path]||"As an Amazon Associate I earn from qualifying purchases."}</p>;
}
