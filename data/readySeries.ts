// Series / collection lookup for the /ready search & filter bar.
// Mapped by slug so an Instagram post and its Pinterest pin always land in the same series.
export type ReadySeries={id:string;label:string;short:string;aliases:string};

export const READY_SERIES:ReadySeries[]=[
 {id:"five-senses",label:"The Five Senses Collection",short:"The Five Senses",aliases:"five senses senses"},
 {id:"five-star",label:"The Five-Star Collection",short:"The Five-Star",aliases:"five star five-star fivestar hotel"},
 {id:"corners",label:"The Pretty Little Corners Collection",short:"Pretty Little Corners",aliases:"pretty little corners corners"},
 {id:"material-girls",label:"The Material Girls",short:"The Material Girls",aliases:"material girls material"},
 {id:"pattern-play",label:"Pattern Play",short:"Pattern Play",aliases:"pattern play pattern"},
 {id:"designer-home",label:"The Designer Home Edit",short:"The Designer Home Edit",aliases:"designer home edit designer"},
 {id:"little-upgrades",label:"The Little Upgrades Edit",short:"The Little Upgrades Edit",aliases:"little upgrades upgrades"},
 {id:"expensive-details",label:"The Expensive Details",short:"The Expensive Details",aliases:"expensive details series"},
 {id:"pretty-passport",label:"The Pretty Passport",short:"The Pretty Passport",aliases:"pretty passport travel"},
 {id:"moody-lifestyle",label:"The Moody Lifestyle Edit",short:"The Moody Lifestyle Edit",aliases:"moody lifestyle collection v"},
 {id:"moody-home",label:"The Moody Home Collection",short:"The Moody Home Collection",aliases:"moody home collection"},
 {id:"leopard-diaries",label:"The Leopard Diaries",short:"The Leopard Diaries",aliases:"leopard diaries leopard"},
 {id:"good-life",label:"The Good Life Collection",short:"The Good Life Collection",aliases:"good life collection good life"},
 {id:"house-of-patterns",label:"The House of Patterns",short:"The House of Patterns",aliases:"house of patterns houndstooth"},
 {id:"expensive-looking-essentials",label:"The Expensive-Looking Essentials",short:"The Expensive-Looking Essentials",aliases:"expensive looking essentials expensive-looking essentials behind closed doors"},
 {id:"moody-kitchen",label:"The Moody Kitchen Club",short:"The Moody Kitchen Club",aliases:"moody kitchen club moody kitchen italian kitchen"},
 {id:"signature-style",label:"The Signature Style Collection",short:"The Signature Style Collection",aliases:"signature style collection signature style classic girl heritage girl effortless girl"},
 {id:"weather-report",label:"The Weather Report",short:"The Weather Report",aliases:"weather report the weather report rain snow cloud nine golden hour"},
 {id:"other",label:"Standalone / Other",short:"Standalone / Other",aliases:"standalone other"},
];

const SLUG_SERIES:Record<string,string>={
 // The Five Senses Collection (01/05-05/05)
 "the-art-of-seeing":"five-senses","the-art-of-touch":"five-senses","the-art-of-scent":"five-senses","the-art-of-sound":"five-senses","the-art-of-taste":"five-senses",
 // The Five-Star Collection (01/06-06/06)
 "the-suite":"five-star","the-lobby":"five-star","the-spa":"five-star","the-minibar":"five-star","the-dressing-room":"five-star","turndown-service":"five-star",
 // The Pretty Little Corners Collection (01/06-06/06)
 "the-coffee-corner":"corners","the-vanity-corner":"corners","the-reading-corner":"corners","the-entryway-corner":"corners","the-cocktail-corner":"corners","the-bedside-corner":"corners",
 // The Material Girls
 "marble-obsession":"material-girls","through-the-glass":"material-girls","velvet-underground":"material-girls","into-the-woods":"material-girls","heavy-metal":"material-girls","leather-and-suede":"material-girls",
 // Pattern Play (01/04-04/04)
 "simply-solid":"pattern-play","between-the-lines":"pattern-play","spot-on":"pattern-play","shape-of-things":"pattern-play",
 // The Designer Home Edit (01/06-06/06)
 "the-arhaus-edit":"designer-home","the-rh-edit":"designer-home","the-cb2-edit":"designer-home","the-anthropologie-edit":"designer-home","the-soho-home-edit":"designer-home","the-ralph-lauren-edit":"designer-home",
 // The Little Upgrades Edit (01/04-04/04)
 "pretty-little-vanity-upgrades":"little-upgrades","the-car-essentials-edit":"little-upgrades","the-little-goodnight-things":"little-upgrades","the-just-in-case-bag":"little-upgrades",
 // The Expensive Details (01/06-06/06)
 "the-hardware-edit":"expensive-details","the-soft-glow-edit":"expensive-details","art-of-the-frame":"expensive-details","the-texture-edit":"expensive-details","the-beautifully-set-table":"expensive-details","the-finishing-touch":"expensive-details",
 // The Pretty Passport (01/03-03/03)
 "first-class-energy":"pretty-passport","boarding-pretty":"pretty-passport","little-jetsetters":"pretty-passport",
 // The Moody Lifestyle Edit
 "rich-aunt-aesthetic":"moody-lifestyle","espresso-martini":"moody-lifestyle","house-of-stripes":"moody-lifestyle","plum-perfect":"moody-lifestyle","coastal-after-dark":"moody-lifestyle","dirty-martini":"moody-lifestyle","smells-like-money":"moody-lifestyle","moody-mustard":"moody-lifestyle","not-your-mothers-floral":"moody-lifestyle","glossed-over":"moody-lifestyle","mad-about-plaid":"moody-lifestyle","soft-to-the-touch":"moody-lifestyle","the-no-beige-club":"moody-lifestyle","into-the-blue":"moody-lifestyle",
 // The Moody Home Collection (01/06-06/06)
 "the-collected-living-room":"moody-home","the-boutique-bedroom":"moody-home","the-european-kitchen":"moody-home","the-jewel-box-powder-room":"moody-home","the-sunday-reading-room":"moody-home","the-dinner-club":"moody-home",
 // The Good Life Collection (01/06)
 "the-country-club":"good-life",
 // The House of Patterns (01/06-03/06, 05/06)
 "houndstooth-and-heels":"house-of-patterns","toile-story":"house-of-patterns","wild-things":"house-of-patterns","check-please":"house-of-patterns",
 // The Expensive-Looking Essentials (01/06-04/06)
 "clean-with-class":"expensive-looking-essentials","behind-closed-doors":"expensive-looking-essentials","dirty-laundry":"expensive-looking-essentials","pretty-paperwork":"expensive-looking-essentials",
 // The Leopard Diaries (01/04-04/04)
 "wild-at-home":"leopard-diaries","naturally-wild":"leopard-diaries","dressed-to-prowl":"leopard-diaries","wildest-wishes":"leopard-diaries",
 // The Moody Kitchen Club (01/06-06/06)
 "the-italian-kitchen":"moody-kitchen","the-pretty-pantry":"moody-kitchen","the-french-bistro":"moody-kitchen","the-sunday-supper":"moody-kitchen","the-bakers-edit":"moody-kitchen","counter-culture":"moody-kitchen",
 // The Signature Style Collection (01/06-06/06)
 "the-classic-girl":"signature-style","the-heritage-girl":"signature-style","the-romantic-girl":"signature-style","the-modern-minimalist":"signature-style","the-effortless-girl":"signature-style","the-statement-girl":"signature-style",
 // The Weather Report (01/06-04/06)
 "chance-of-rain":"weather-report","snow-advisory":"weather-report","cloud-nine":"weather-report","golden-hour":"weather-report",
};

export function seriesIdForSlug(slug:string):string{
 return SLUG_SERIES[slug]||"other";
}
export function seriesForSlug(slug:string):ReadySeries{
 const id=seriesIdForSlug(slug);
 return READY_SERIES.find(s=>s.id===id)||READY_SERIES[READY_SERIES.length-1];
}
