import {boards} from "@/data/boards";

export const CATEGORIES=["Designer Dupes","Kitchen","Living Room","Bedroom & Bath","Entryway & Styling","Hosting & Tablescapes","Gifts & Seasonal"] as const;
export type Category=(typeof CATEGORIES)[number];
export type HomeCard={slug:string;title:string;image:string;categories:Category[];search:string};

export const norm=(s:string)=>s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/&/g," and ").replace(/[^a-z0-9]+/g," ").trim();

// Three older boards carry a price cutoff in their stored title; the homepage shows them without it.
export const displayTitle=(t:string)=>t.replace(/\s*under\s*\$\s*\d+\b/i,"").trim();

const DESIGNER=/\b(arhaus|rh|mcgee|mc gee|west elm|pottery barn|cb2|zara home|soho home|ralph lauren|kathy kuo|anthropologie|varley|aritzia|restoration hardware|serena and lily|dupes?|look for less|vibes)\b/;

type Room=Exclude<Category,"Designer Dupes">;
const ROOM:Record<Room,RegExp>={
 "Kitchen":/\b(kitchen|pantry|pantries|coffee bar|coffee shop|coffee ritual|countertop|counter top|canisters?|cookware|baking|bistro|mug shelf|mugs?|tea|matcha|hot cocoa|morning pour|slow mornings|dark coffee|clean slate|sunday reset|organized home|lazy susan)\b/,
 "Living Room":/\b(living room|family room|fireplace|fireside|mantel|reading nook|library|movie night|coffee table|shelf|shelves|collected home|bookish|book lovers?|night in|lodge|apartment|room upgrade|room reset|walls|gallery|winter room|chapter|candles?|candlelight|candle glow|office|desk|dark side of home)\b/,
 "Bedroom & Bath":/\b(bedroom|bed|bedding|bedside|bath|bathroom|powder room|shower|soak|spa|vanity|closet|guest room|guest suite|nighttime routine|laundry|hotel|dorm|throw|self care|me time|sleep)\b/,
 "Entryway & Styling":/\b(entryway|entry|mudroom|porch|welcome|styling|accents|vases?|frames?|shelf styling|hardware|finishing touch|texture|console|bench|mirror|bookends|trays?|bowls?|taper|tapers|candlesticks?|candle holders|holders|votives?|pumpkins?|pillows?|covers|chair|mood|home decor|decor)\b/,
 "Hosting & Tablescapes":/\b(hosting|thanksgiving table|dessert table|friendsgiving|hostess|tablescapes?|set table|dinner|dining|sideboard|entertaining|brunch|bar|bar cart|cocktail|cocktails|wine|martini|serving|serveware|boards and trays|boards trays|game night|games|party|gathering|dessert|pie|picnic|football|game day|after dinner|gratitude)\b/,
 "Gifts & Seasonal":/\b(gifts?|gift guide|wishlist|wish list|stocking|stuffers|christmas|holiday|halloween|spooky|boo|basket|baskets|fall|autumn|winter|snow|thanksgiving|friendsgiving|galentines|birthday|wedding|bride|for him|for her|him|her|mom|moms|dad|dads|grandma|grandmas|grandpa|grandpas|teen|college|girl|girls|guy|new year|new years|black friday|favorites|little luxuries|travel|girlfriend|hangover)\b/,
};

// Hand-checked calls for boards whose titles are mood/lifestyle names.
const OVERRIDES:Record<string,Category[]>={
 // Check, Please v2.4 (The House of Patterns 05/06)
 "check-please":["Living Room","Entryway & Styling"],
 // Wild Things v3 (The House of Patterns 03/06)
 "wild-things":["Living Room","Entryway & Styling"],
 // Toile Story v2 (The House of Patterns 02/06)
 "toile-story":["Bedroom & Bath","Living Room"],
 // Amazon Knows My Aesthetic styles a bedroom (burgundy and olive velvet pillows, smoked glass vase, black marble tray, brass box, hurricane holders).
 "amazon-knows-my-aesthetic":["Bedroom & Bath"],
 // Texture Secret styles a living room or entryway console (pleated linen lamp, black vase, brass taper holders, mango wood bowl, olive branches, linen books).
 "texture-secret":["Living Room","Entryway & Styling"],
 // Amazon Finds That Just Make Sense styles clever everyday upgrades (cordless table lamp, velvet curtains, blanket, key cabinet).
 "amazon-finds-that-just-make-sense":["Living Room","Entryway & Styling"],
 // Reel #10: A Very Pretty Sunday styles a Sunday home reset (coffee mugs, bedding, vases, candle warmer, throw blanket).
 "a-very-pretty-sunday":["Living Room","Bedroom & Bath"],
 // Reel #1: The Big Light Is Banned styles ambient lighting (candle warmer lamps, cordless table lamps, picture light, floor lamp).
 "the-big-light-is-banned":["Living Room","Entryway & Styling"],
 // Reel #6: Things I Make Pretty for Absolutely No Reason styles everyday essentials (hand soap, tissue box cover, laundry basket, spray bottles, scrub brushes, vanity tray, sponge holder).
 "things-i-make-pretty":["Kitchen","Bedroom & Bath"],
 // Reel #11: One Room, Three Personalities is a living room styled three ways (pillows, artwork, lamps, tray, bowls).
 "one-room-three-personalities":["Living Room","Entryway & Styling"],
 // Reel #8: The Rich Aunt Starter Pack is a standalone home-meets-style reel (handbag, accessories, perfume, pillow, tray, robe, table lamp, mug).
 "the-rich-aunt-starter-pack":["Living Room","Entryway & Styling"],
 // Silver Lining v4 (standalone Home Meets Style, Batch 246)
 "silver-lining":["Living Room", "Entryway & Styling"],
 // The No-Beige Club v4 (Moody Lifestyle Edit 03/03, Batch 249)
 "the-no-beige-club":["Living Room", "Entryway & Styling"],
 // Into the Blue v3 (Moody Lifestyle Edit III 08/09, Batch 254)
 "into-the-blue":["Living Room", "Entryway & Styling"],
 // The Dinner Club v3 (The Moody Home Collection 03/06, Batch 258)
 "the-dinner-club":["Kitchen", "Hosting & Tablescapes"],
 // The Baker's Edit v2 (The Moody Kitchen Club 02/06, Batch 317)
 "the-bakers-edit":["Kitchen"],
 // Counter Culture v2 (The Moody Kitchen Club 03/06, Batch 318)
 "counter-culture":["Kitchen"],
 // Dirty Laundry v2 (The Expensive-Looking Essentials 02/06, Batch 333)
 "dirty-laundry":["Bedroom & Bath"],
 // Pretty Paperwork v2 (The Expensive-Looking Essentials 03/06, Batch 334)
 "pretty-paperwork":["Living Room", "Entryway & Styling"],
 // The Statement Girl v1 (The Signature Style Collection 05/06, Batch 326)
 "the-statement-girl":["Living Room", "Entryway & Styling"],
 // Chance of Rain v2 (The Weather Report 01/06)
 "chance-of-rain":["Living Room", "Entryway & Styling"],
 // Snow Advisory v3 (The Weather Report 02/06)
 "snow-advisory":["Living Room", "Entryway & Styling"],
 // Cloud Nine v3 (The Weather Report 03/06)
 "cloud-nine":["Living Room", "Bedroom & Bath"],
 // Golden Hour v2 (The Weather Report 04/06)
 "golden-hour":["Living Room", "Entryway & Styling"],
 // The Sunday Supper v2 (The Moody Kitchen Club 06/06)
 "the-sunday-supper":["Kitchen", "Hosting & Tablescapes"],
 // The Romantic Girl v3 (The Signature Style Collection 03/06)
 "the-romantic-girl":["Living Room", "Entryway & Styling"],
 // The European Kitchen v4 (The Moody Home Collection 04/06)
 "the-european-kitchen":["Kitchen"],
 // Moody Mustard v4 (Moody Lifestyle Edit III 07/09)
 "moody-mustard":["Living Room", "Entryway & Styling"],
 // The Boutique Bedroom v4 (The Moody Home Collection 02/06)
 "the-boutique-bedroom":["Bedroom & Bath"],
 // The Pretty Pantry v2 (The Moody Kitchen Club 04/06): pantry storage and organization; kept in Kitchen.
 "the-pretty-pantry":["Kitchen"],
 // The French Bistro v3 (The Moody Kitchen Club 05/06): French-inspired kitchen and tableware; kept in Kitchen.
 "the-french-bistro":["Kitchen"],
 // Clean with Class v2 (The Expensive-Looking Essentials 01/06): kitchen and home cleaning essentials (spray bottles, brushes, caddy, kitchen towels, dishwashing gloves, sink sponge holder); kept in Kitchen.
 "clean-with-class":["Kitchen"],
 // The Modern Minimalist v2 (The Signature Style Collection 04/06): home-meets-fashion decor and style; kept with the other Signature Style Collection boards.
 "the-modern-minimalist":["Living Room", "Entryway & Styling"],
 // Dirty Martini v5 (Moody Lifestyle Edit 01/03): olive decor and style; kept with the other Moody Lifestyle Edit boards. "martini" in the title would otherwise file it under Hosting & Tablescapes.
 "dirty-martini":["Living Room", "Entryway & Styling"],
 // Soho House Girl v4 (Batch 244, standalone Home Meets Style): home-meets-fashion decor and style. "girl" in the title would otherwise file it under Gifts & Seasonal.
 "soho-house-girl":["Living Room", "Entryway & Styling"],
 // The Effortless Girl v2 (The Signature Style Collection 06/06): a home-meets-fashion decor and style board (olive pillow, cream tumbler, wood bowl, ceramic lamp, seagrass basket, cream cardigan, suede bag, wide-leg denim, suede clogs); kept with the other decor and style boards (The Country Club, Houndstooth & Heels) under Living Room and Entryway & Styling. "girl" in the title would otherwise file it under Gifts & Seasonal, and "basket" would add it there too.
 "the-effortless-girl":["Living Room","Entryway & Styling"],
 // The Classic Girl v2 (The Signature Style Collection 01/06): a home-meets-fashion decor and style board (tweed pillows, jewelry box, striped trays, framed art, pleated lamp, tweed jacket, quilted bag, pearl earrings, ballet flats); kept with The Effortless Girl under Living Room and Entryway & Styling. "girl" in the title would otherwise file it under Gifts & Seasonal.
 "the-classic-girl":["Living Room","Entryway & Styling"],
 // The Heritage Girl v2 (The Signature Style Collection 02/06): a home-meets-fashion decor and style board (tartan throw, equestrian art, leather tray, library lamp, horse bookends, cable-knit sweater, riding boots, plaid scarf, burgundy handbag); kept with The Effortless Girl under Living Room and Entryway & Styling. "girl" in the title would otherwise file it under Gifts & Seasonal, and "throw" would add Bedroom & Bath.
 "the-heritage-girl":["Living Room","Entryway & Styling"],
 // The Italian Kitchen v1 (The Moody Kitchen Club 01/06): an Italian-inspired kitchen board (olive oil dispenser, pasta bowls, mortar and pestle, Dutch oven, pasta art, linen towels, gnocchi board, Parmesan grater, garlic keeper); kept in Kitchen.
 "the-italian-kitchen":["Kitchen"],
 // Behind Closed Doors v2 (The Expensive-Looking Essentials 04/06): a closet and drawer organization board (drawer dividers, jewelry trays, closet boxes, hangers, under-sink baskets, cedar fresheners); kept with the other closet boards (Closet After Dark, Linen Closet Reset, Moody Master Closet Edit) under Bedroom & Bath. "baskets" in the item names would otherwise also file it under Gifts & Seasonal.
 "behind-closed-doors":["Bedroom & Bath"],
 // The Country Club v1 (The Good Life Collection 01/06): a heritage tennis and golf decor and style board (framed art, striped pillow, golf book, golfer statue, sweater, skirt, tote, cap, sneakers); kept with the other decor and style boards under Living Room and Entryway & Styling.
 "the-country-club":["Living Room","Entryway & Styling"],
 // Houndstooth & Heels v2 (The House of Patterns 01/06): a houndstooth decor and style board (pillow, bench, throw, hat box, marble tray, jacket, bag, heels, scarf); "throw" in Houndstooth Throw Blanket would otherwise file it under Bedroom & Bath.
 "houndstooth-and-heels":["Living Room","Entryway & Styling"],
 // Not Your Mother's Floral v2 (The Moody Lifestyle Edit, Collection III, 09/09): a dark floral decor and style board (ottoman, wallpaper, art, pillow, jewelry box, candle); kept with the other Moody Lifestyle Edit boards under Living Room and Entryway & Styling.
 "not-your-mothers-floral":["Living Room","Entryway & Styling"],
 // The Sunday Reading Room v2 (The Moody Home Collection 06/06): a reading-room board (club chair, bookcase, floor lamp, tartan throw, rug, books, art, bookends, pillow); "throw" would otherwise file it under Bedroom & Bath and "chair"/"bookends"/"pillow" under Entryway & Styling. Kept with The Collected Living Room under Living Room, like The Reading Corner.
 "the-sunday-reading-room":["Living Room"],
 // Reel #2: The Everyday Tray is a coffee table styling reel (walnut tray, vase, olive branches, books, candle, brass bird); "tray" in the title would otherwise file it under Entryway & Styling only.
 "the-everyday-tray":["Living Room","Entryway & Styling"],
 // Espresso Martini v2 (Moody Lifestyle Edit II, 04/06): a chocolate-brown decor and style board (glasses, ottoman, tray, art, candle); "martini" in the title would otherwise file it under Hosting & Tablescapes.
 "espresso-martini":["Living Room","Entryway & Styling"],
 // Coastal After Dark v2 (Home Meets Style, Collection III): a moody navy coastal decor and style board (striped chair, ocean art, lamp, sea-glass vase); "throw" in Striped Throw would otherwise add Bedroom & Bath.
 "coastal-after-dark":["Living Room","Entryway & Styling"],
 // Smells Like Money v2: a home fragrance board (candle warmer, candle, diffuser, incense burner); "hotel" in Hotel Collection Fragrance Oil would otherwise add Bedroom & Bath.
 "smells-like-money":["Living Room","Entryway & Styling"],
 // Rich Aunt Aesthetic (batch 243, Home Meets Style Collection II): a decor and accessories board (lamp, coffee table book, sculpture, bowl, diffuser); "throw" in Striped throw would otherwise add Bedroom & Bath, and "bowl" files it under Entryway & Styling.
 "rich-aunt-aesthetic":["Living Room","Entryway & Styling"],
 // House of Stripes (The Moody Lifestyle Edit, Collection II, 05/06): a striped decor and style board (pouf, vase, lampshade, storage box, coasters); "pillow" in Olive Velvet Pillow would otherwise be the only room signal.
 "house-of-stripes":["Living Room","Entryway & Styling"],
 // Pilot Reel #1: The 5 PM Lighting Rule is an evening lighting board (table lamps, candle warmer, picture light, sconce); item names give no room signal, so file it with the other lighting boards.
 "5pm-lighting-rule":["Living Room","Entryway & Styling"],
 // Pretty Little Corners: The Coffee Corner is a coffee-station board; keep it in Kitchen only.
 "the-coffee-corner":["Kitchen"],
 // The Bedside Corner is a nightstand board; "gratitude" in Gratitude Journal would otherwise add Hosting & Tablescapes.
 "the-bedside-corner":["Bedroom & Bath"],
 // Pretty Little Corners: The Vanity Corner is a getting-ready board; "mirror" and "tray" would otherwise file it under Entryway & Styling.
 "the-vanity-corner":["Bedroom & Bath"],
 // Five-Star Collection: The Lobby is a hotel-lobby entryway board ("Make an Entrance"); "hotel" in Hotel Scent Diffuser would otherwise file it under Bedroom & Bath.
 "the-lobby":["Entryway & Styling"],
 // Pretty Little Corners: The Reading Corner is a reading-nook board; "chair" would otherwise file it under Entryway & Styling, and "throw"/"mug"/"basket" would add Bedroom & Bath, Kitchen or Gifts & Seasonal.
 "the-reading-corner":["Living Room"],
 // Pretty Little Corners: The Entryway Corner is an entryway board; keep it in Entryway & Styling only.
 "the-entryway-corner":["Entryway & Styling"],
 // Pretty Little Corners: The Cocktail Corner is a home-bar board; keep it in Hosting & Tablescapes only.
 "the-cocktail-corner":["Hosting & Tablescapes"],
 // Five-Star Collection: The Minibar is a hotel minibar board; "tray" would otherwise file it under Entryway & Styling.
 "the-minibar":["Hosting & Tablescapes"],
 // Five-Star Collection: The Suite is a hotel bedroom board; "pillow" in Hotel Bed Pillows and Velvet Lumbar Pillow would otherwise add Entryway & Styling.
 "the-suite":["Bedroom & Bath"],
 // Five Senses Collection: The Art of Seeing is a gallery and decor board (mirror, art, sculpture, picture light, design book); "mirror" and "bowl" would otherwise file it under Entryway & Styling only.
 "the-art-of-seeing":["Living Room","Entryway & Styling"],
 // The Material Girls: Into the Woods is a burl and walnut decor board; "serving" in Burl Serving Tray would otherwise add Hosting & Tablescapes ("bowl", "frame", "bookends", "tray" file it under Entryway & Styling).
 "into-the-woods":["Living Room","Entryway & Styling"],
 // Five-Star Collection: Turndown Service is a bedtime board; keep it in Bedroom & Bath only ("tray" would otherwise add Entryway & Styling).
 "turndown-service":["Bedroom & Bath"],
 // Five-Star Collection: The Dressing Room is a vanity/getting-ready board; "mirror" and "tray" would otherwise file it under Entryway & Styling.
 "the-dressing-room":["Bedroom & Bath"],
 // Five Senses boards: The Art of Touch is a cozy texture board (chair, throw, pillows, ottoman); "chair" and "pillow" would otherwise add Entryway & Styling.
 "the-art-of-touch":["Living Room","Bedroom & Bath"],
 // First Class Energy is a travel board; "sleep" in Silk Sleep Mask would otherwise add Bedroom & Bath.
 "first-class-energy":["Gifts & Seasonal"],
 // Five Senses boards: The Art of Sound is a listening-room board; "basket" in Leather Record Basket would otherwise add Gifts & Seasonal.
 "the-art-of-sound":["Living Room"],
 // The Art of Taste is espresso, olive oil and tabletop serving pieces; keep it in Kitchen and Hosting & Tablescapes.
 "the-art-of-taste":["Kitchen","Hosting & Tablescapes"],
 // Pattern Play boards are home-styling boards; item words ("throw", "mug") would otherwise add Bedroom & Bath or Kitchen.
 "simply-solid":["Entryway & Styling"],
 "between-the-lines":["Entryway & Styling"],
 "spot-on":["Entryway & Styling"],
 "shape-of-things":["Entryway & Styling"],
 "its-in-the-bag":["Gifts & Seasonal"],
 "naturally-wild":["Gifts & Seasonal"],
 "wildest-wishes":["Gifts & Seasonal"],
 "dressed-to-prowl":["Gifts & Seasonal"],
 "the-golden-hour-edit":["Gifts & Seasonal"],
 "the-plum-edit":["Gifts & Seasonal"],
 "the-navy-edit":["Gifts & Seasonal"],
 "the-olive-edit":["Gifts & Seasonal"],
 "the-pink-edit":["Gifts & Seasonal"],
 "almost-the-weekend":["Gifts & Seasonal"],
 "friday-clocked-out":["Hosting & Tablescapes"],
 "the-monday-reset":["Gifts & Seasonal"],
 "the-20-something-edit":["Gifts & Seasonal"],
 "the-top-hits-beauty-edit":["Gifts & Seasonal"],
 "the-midnight-self-care-edit":["Bedroom & Bath","Gifts & Seasonal"],
 "better-together":["Gifts & Seasonal"],
 "be-my-girlfriend":["Gifts & Seasonal"],
 "dark-thoughtful":["Gifts & Seasonal"],
 "little-things-that-make-sense-reel":[],
 "the-most-shopped-cozy-edit":["Living Room"],
 "home-for-the-night":["Living Room"],
 "one-more-chapter":["Living Room"],
 "the-dark-bloom-edit":["Entryway & Styling"],
 "girls-night-after-dark":["Hosting & Tablescapes"],
 "moody-bride-edit":["Gifts & Seasonal"],
 "desk-after-dark":["Living Room"],
 "the-moody-home-office-edit":["Living Room"],
 "out-of-office-the-moody-lunch-hour":["Living Room"],
 "powder-room-after-dark":["Bedroom & Bath"],
 "cream-and-walnut-mood":["Entryway & Styling"],
 "the-hot-cocoa-night-edit":["Kitchen","Gifts & Seasonal"],
 "the-moody-pet-parent-edit":["Gifts & Seasonal"],
 "elevated-pet-corner":[],
 "the-chic-pet-edit":[],
 "the-soft-glow-edit":["Living Room","Entryway & Styling"],
 "gold-pleated-shade-table-lamp":["Living Room","Entryway & Styling"],
 "the-moody-thanksgiving-table":["Hosting & Tablescapes","Gifts & Seasonal"],
 "moody-wedding-shower-gifts":["Gifts & Seasonal"],
 "the-dark-coquette-girl-room":["Bedroom & Bath","Gifts & Seasonal"],
 "the-moody-hot-tub-edit":["Bedroom & Bath"],
 "the-aritzia-look":["Designer Dupes","Gifts & Seasonal"],
 "the-varley-look-for-less":["Designer Dupes","Gifts & Seasonal"],
};

const ROOMS=CATEGORIES.filter((c):c is Room=>c!=="Designer Dupes");

export function categorize(slug:string,title:string,items:string[]):Category[]{
 const head=norm(title+" "+slug.replace(/-/g," "));
 const out:Category[]=[];
 if(DESIGNER.test(head)) out.push("Designer Dupes");
 const rooms=ROOMS.filter(c=>ROOM[c].test(head));
 if(rooms.length===0){
  const all=norm(items.join(" "));
  // generic titles: use item names, keep the two strongest room signals
  const scored=ROOMS.map(c=>({c,n:(all.match(new RegExp(ROOM[c].source,"g"))||[]).length})).filter(x=>x.n>0).sort((a,b)=>b.n-a.n);
  scored.slice(0,2).forEach(x=>rooms.push(x.c));
 }
 const base=[...out,...ROOMS.filter(c=>rooms.includes(c))];
 const ov=OVERRIDES[slug];
 if(!ov) return base;
 const merged=[...base.filter(c=>c==="Designer Dupes"),...ov];
 return CATEGORIES.filter(c=>merged.includes(c));
}

export function homeCards():HomeCard[]{
 return boards.map(b=>({
  slug:b.slug,
  title:displayTitle(b.title),
  image:b.image,
  categories:categorize(b.slug,b.title,b.items.map(i=>i.name)),
  // compact: unique words only (substring matching still works), keeps the client payload small
  search:[...new Set(norm([b.title,b.slug.replace(/-/g," "),...b.items.map(i=>i.name)].join(" ")).replace(/\bunder \d+\b/g,"").split(" ").filter(Boolean))].join(" "),
 }));
}
