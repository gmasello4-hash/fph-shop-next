#!/usr/bin/env python3
"""Build data/ready.ts for /ready grouped by Gina's confirmed posting schedule (Dec 15, 2026, 7:46 PM CT).

Reads the pre-restructure /ready data snapshot (scripts/ready-schedule-source.json, the cards that
were on /ready at commit e4878f8) so re-runs are idempotent, and writes:
  - scheduled and confirmed cards
  - approved, waiting on queue slots
  - posted (the 4 Leopard Diaries posts)
  - not scheduled yet (everything else that was on /ready)
Captions are copied verbatim from existing caption files / earlier /ready cards. Nothing is invented.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path("/workspace/fph-shop-next")
SRC = ROOT / "scripts" / "ready-schedule-source.json"
OUT = ROOT / "data" / "ready.ts"
SITE = "https://fph-shop-next.vercel.app"
Q = Path("/workspace/fph-desktop-queue")
FB = Path("/workspace/gina-plans/pins/FPH-Boards")
HIST = Path("/workspace/ready-schedule-dec15/hist")

CONFIRMED = "Scheduled and confirmed in the queue"
WAITING = "Approved, waiting on queue slots (retries Wed and Thu at 8:30pm)"


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8").replace("\r\n", "\n").strip() + "\n"


def load_boards():
    t = (ROOT / "data" / "boards.ts").read_text()
    return {b["slug"]: b for b in json.loads(re.search(r"export const boards:Board\[\]=(\[.*\]);\s*$", t, re.S).group(1))}


def main() -> int:
    boards = load_boards()
    old = json.loads(SRC.read_text())
    old_posts = {r["slug"]: r for r in old if r.get("group") == "Still to post"}
    old_reels = {r["n"]: r for r in old if (r.get("group") or "").startswith("Week of reels")}
    old_coming = [r for r in old if (r.get("group") or "").startswith("Approved on the older site")]

    def post_card(slug: str, title: str, feed: str, caption: str, key: str | None = None) -> dict:
        return {"slug": slug, "title": title, "feed": feed, "story": None, "reel": None, "kind": "post",
                "caption": caption, "postedKey": key or f"fph-posted-{slug}"}

    def from_ready_post(slug: str, title: str | None = None) -> dict:
        r = old_posts[slug]
        return post_card(slug, title or re.sub(r"^\d+ - ", "", r["title"]).replace(" (POST)", ""), r["feed"], r["caption"], r.get("postedKey"))

    def file_post(slug: str, title: str, feed: str, cap: Path) -> dict:
        return post_card(slug, title, feed, read(cap))

    def older_reel(slug: str, title: str, cap: Path) -> dict:
        return {"slug": slug, "title": title, "feed": f"/ready/{slug}-cover.png", "story": None,
                "reel": f"/ready/{slug}-reel.mp4", "poster": f"/ready/{slug}-cover.png", "kind": "reel",
                "caption": read(cap), "postedKey": f"fph-posted-{slug}-reel"}

    def week_reel(day: int, title: str) -> dict:
        r = old_reels[day]
        return {"slug": r["slug"], "title": title, "feed": r["feed"], "story": None, "reel": r["reel"],
                "poster": r.get("poster"), "kind": "reel", "caption": r["caption"], "postedKey": r["postedKey"],
                "notice": r.get("notice")}

    def atw_reel() -> dict:
        return {"slug": "almost-the-weekend", "title": "Almost the Weekend Reel", "feed": "/ready/almost-the-weekend-cover.png",
                "story": None, "reel": "/ready/almost-the-weekend-reel.mp4", "poster": "/ready/almost-the-weekend-cover.png",
                "kind": "reel", "caption": read(FB / "almost-the-weekend-reel-12s" / "caption.txt"),
                "postedKey": "fph-posted-almost-the-weekend-reel"}

    def coming_post(slug: str, feed: str, extra_notice: str = "") -> dict:
        r = next(x for x in old if x["slug"] == slug and (x.get("group") or "").startswith("Approved on the older site"))
        return dict(post_card(slug, r["title"], feed, r["caption"], r.get("postedKey")),
                    notice="No original posting caption was on file. This is the shop title, link, and product list only, with no intro from Gina and no hashtags. Gina's intro and hashtags are needed before posting." + extra_notice)

    def pink_post() -> dict:
        cap = read(FB / "the-pink-edit" / "caption.txt").split("\nPinterest title:")[0].strip() + "\n"
        return dict(post_card("the-pink-edit", "The Pink Edit", "/ready/the-pink-edit-post.png", cap),
                    notice="Caption as on file, unchanged (Pinterest title/description lines left off): no “Shop this board” link or title line, product links are full Amazon URLs, #ad sits on the hashtag line, and the hashtags include #holidaygiftguide. The image is the approved square 1080x1080 post; no 4:5 version exists on the box.")

    S = Q / "still-to-post-captions"
    cards = {
        "black": lambda: file_post("the-black-edit-gifts", "The Black Edit", "/ready/the-black-edit-gifts-post.png", FB / "the-black-edit-gifts/caption.txt"),
        "camel": lambda: file_post("the-camel-edit-gifts", "The Camel Edit", "/ready/the-camel-edit-gifts-post.png", FB / "the-camel-edit-gifts/caption.txt"),
        "offduty": lambda: older_reel("the-off-duty-it-girl", "The Off-Duty It Girl Reel", FB / "the-off-duty-it-girl/caption.txt"),
        "olive": lambda: file_post("the-olive-edit", "The Olive Edit", "/ready/the-olive-edit-post.png", FB / "the-olive-edit/caption.txt"),
        "espresso": lambda: file_post("the-espresso-edit-gifts", "The Espresso Edit", "/ready/the-espresso-edit-gifts-post.png", FB / "the-espresso-edit-gifts/caption.txt"),
        "navy": lambda: file_post("the-navy-edit", "The Navy Edit", "/ready/the-navy-edit-post.png", FB / "the-navy-edit/caption.txt"),
        "expkitchen": lambda: older_reel("the-expensive-looking-kitchen", "The Expensive-Looking Kitchen Reel", FB / "the-expensive-looking-kitchen/caption.txt"),
        "footballmom": lambda: file_post("the-football-mom-edit", "The Football Mom Edit", "/ready/the-football-mom-edit-post.png", S / "04 - The Football Mom Edit.txt"),
        "toucholive": lambda: file_post("a-touch-of-olive", "A Touch of Olive", "/ready/a-touch-of-olive-post.png", S / "04 - A Touch of Olive.txt"),
        "afterdark": lambda: file_post("after-dark", "After Dark", "/ready/after-dark-post.png", S / "05 - After Dark.txt"),
        "coolmom": lambda: older_reel("the-cool-mom-starter-pack", "The Cool Mom Starter Pack Reel", FB / "the-cool-mom-starter-pack/caption.txt"),
        "bag": lambda: from_ready_post("its-in-the-bag", "It's in the Bag (v3.2)"),
        "brrr": lambda: file_post("cozy-and-moody-brrr-basket", "The Cozy & Moody Brrr Basket", "/boards/cozy-and-moody-brrr-basket.png", HIST / "cozy-and-moody-brrr-basket-0.txt"),
        "hangover": lambda: file_post("the-holiday-hangover", "The Holiday Hangover", "/ready/the-holiday-hangover-post.png", S / "08 - The Holiday Hangover.txt"),
        "slate": lambda: file_post("a-clean-slate", "A Clean Slate", "/ready/a-clean-slate-post.png", S / "09 - A Clean Slate.txt"),
        "coffeebar": lambda: older_reel("the-moody-coffee-bar", "The Moody Coffee Bar Reel", FB / "the-moody-coffee-bar/caption.txt"),
        "newyear": lambda: file_post("new-year-better-bedroom", "New Year, Better Bedroom", "/ready/new-year-better-bedroom-post.png", S / "10 - New Year, Better Bedroom.txt"),
        "entry": lambda: file_post("winter-entryway", "Winter Entryway", "/ready/winter-entryway-post.png", S / "04 - Winter Entryway.txt"),
        "westelm": lambda: file_post("west-elm-warm-tones", "West Elm Vibes, Amazon Prices", "/ready/west-elm-warm-tones-post.png", S / "05 - West Elm Vibes, Amazon Prices.txt"),
        "bookish": lambda: older_reel("the-bookish-girl", "The Bookish Girl Reel", Q / "OLD - posted/reels-removed-dec13/still-to-post-captions/26 The Bookish Girl - caption.txt"),
        "pottery": lambda: file_post("pottery-barn-fireside", "Pottery Barn Vibes, Amazon Prices", "/ready/pottery-barn-fireside-post.png", S / "06 - Pottery Barn Vibes, Amazon Prices.txt"),
        "cb2": lambda: from_ready_post("cb2-after-dark"),
        "rl": lambda: from_ready_post("ralph-lauren-library", "Ralph Lauren Vibes, Amazon Prices (#04)"),
        "zara": lambda: from_ready_post("zara-home-kitchen"),
        "soho": lambda: from_ready_post("soho-home-at-home"),
        "chapter": lambda: from_ready_post("one-more-chapter"),
        "giftcloset": lambda: file_post("the-gift-closet", "The Gift Closet", "/boards/the-gift-closet.png", HIST / "the-gift-closet-0.txt"),
        "metime": lambda: from_ready_post("a-little-me-time"),
        "forhim": lambda: from_ready_post("for-him-the-good-stuff"),
        "soak": lambda: from_ready_post("the-long-soak"),
        "anthro": lambda: from_ready_post("anthropologie-but-moody"),
        "midweek": lambda: from_ready_post("midweek-mood"),
        "college": lambda: from_ready_post("college-age-the-campus-upgrade"),
        "teenboy": lambda: from_ready_post("teen-boy-the-desk-to-gym-edit"),
        "atw": lambda: from_ready_post("almost-the-weekend"),
        "atwreel": atw_reel,
        "decorguide": lambda: from_ready_post("gift-guide-decor-lover"),
        "aritzia": lambda: from_ready_post("the-aritzia-look"),
        "collected": lambda: from_ready_post("the-collected-home"),
        "monday": lambda: from_ready_post("the-monday-reset"),
        "kitchen": lambda: from_ready_post("kitchen-glow-up"),
        "candleReel": lambda: week_reel(1, "The Candle Glow Edit Reel (Week of reels, Day 1)"),
        "bar": lambda: from_ready_post("meet-me-at-the-bar"),
        "choccherry": lambda: from_ready_post("chocolate-cherry"),
        "candlePost": lambda: from_ready_post("candle-glow-edit", "The Candle Glow Edit (#25)"),
        "lodge": lambda: from_ready_post("the-lodge-life"),
        "collectedReel": lambda: week_reel(2, "The Collected Home Reel (Week of reels, Day 2)"),
        "darkfem": lambda: from_ready_post("dark-feminine-life"),
        "wildReel": lambda: week_reel(3, "Wild at Home Reel (Week of reels, Day 3)"),
        "rl239": lambda: from_ready_post("ralph-lauren-vibes-239"),
        "prowlReel": lambda: week_reel(5, "Dressed to Prowl Reel (Week of reels, Day 5)"),
        "mcgee": lambda: from_ready_post("mcgee-and-co-vibes"),
        "varley": lambda: from_ready_post("the-varley-look-for-less"),
        "wishesReel": lambda: week_reel(4, "Wildest Wishes Reel (Week of reels, Day 4)"),
        "mcgeeReel": lambda: week_reel(6, "McGee & Co. Vibes, Amazon Prices Reel (Week of reels, Day 6)"),
        "latteReel": lambda: week_reel(7, "The Latte Girl Wishlist Reel (Week of reels, Day 7)"),
        "friday": lambda: from_ready_post("friday-clocked-out"),
        "guest": lambda: coming_post("luxury-guest-room", "/ready/luxury-guest-room-post.png"),
        "hosting": lambda: coming_post("neutral-hosting", "/ready/neutral-hosting-post.png"),
        "pink": pink_post,
        "burgundy": lambda: dict(file_post("the-burgundy-edit-gifts", "The Burgundy Edit", "/ready/the-burgundy-edit-gifts-post.png", FB / "the-burgundy-edit-gifts" / "caption.txt"),
                                  notice="Image is the approved square 1080x1080 arch post; no 4:5 version exists on the box."),
        "bathcounter": lambda: coming_post("bathroom-counter", "/ready/bathroom-counter-post.png"),
        "coffeebaredit": lambda: coming_post("coffee-bar-edit", "/ready/coffee-bar-edit-post.png"),
        "housewarming": lambda: coming_post("housewarming-gifts-that-look-expensive", "/ready/housewarming-gifts-that-look-expensive-post.png",
                                             extra_notice=" An older caption is on file (/workspace/fph-manual-post-kit/42-fph-housewarming-gifts-expensive-taupe-plaster-caption.txt), left off here: it links the old site (feelingprettyhome.vercel.app) instead of the shop board, has no numbered product list, and has 7 hashtags."),
        "matteblack": lambda: coming_post("matte-black-kitchen-edit", "/ready/matte-black-kitchen-edit-post.png"),
        "elevkitchen": lambda: coming_post("elevated-kitchen-edit", "/ready/elevated-kitchen-edit-post.png"),
        "mugshelf": lambda: coming_post("mug-shelf-edit", "/boards/mug-shelf-edit.png",
                                         extra_notice=" Image is the 2:3 (1000x1500) pin; no 4:5 crop exists on the box."),
        "lightoak": lambda: coming_post("light-oak-and-ivory-edit", "/ready/light-oak-ivory-edit-post.png"),
        "organicoffice": lambda: coming_post("organic-office", "/ready/organic-office-post.png"),
        # Six boards approved Dec 21, 2026; Gina's schedule update Dec 21, 2026 10:26 PM CT placed them.
        "bath": lambda: dict(post_card("the-luxury-bath-edit", "The Luxury Bath Edit", "/ready/the-luxury-bath-edit-post.png", read(ROOT / "scripts" / "the-luxury-bath-edit-caption.txt")),
                             notice="Held until Gina deletes the old slot The Luxury Bath Edit, Thu Dec 31, 11am, in Instagram Scheduled content. Planned for Sat Jan 2, 11am once it is deleted."),
        "euro": lambda: dict(post_card("the-european-apartment", "The European Apartment", "/ready/the-european-apartment-post.png", read(ROOT / "scripts" / "the-european-apartment-caption.txt")),
                             notice="Held until Gina deletes the old slot The European Apartment, Thu Dec 31, 3pm, in Instagram Scheduled content. Planned for Sat Jan 2, 3pm once it is deleted. All 9 items are third-party sellers; check stock on item 8 (Marble Pedestal Bowl) before posting."),
        "moodyentry": lambda: dict(post_card("moody-entryway-room", "Moody Entryway (Room Board 01)", "/ready/moody-entryway-room-post.png", read(ROOT / "scripts" / "moody-entryway-room-caption.txt")),
                                   notice="Held until Gina deletes the old slot Moody Entryway, Thu Dec 31, 7am, in Instagram Scheduled content. Planned for Sat Jan 2, 7am once it is deleted. All 7 items are third-party sellers; check stock on item 4 (Woven Rattan Wall Sconces) and item 5 (Aged Terracotta Vase) before posting."),
        "dining": lambda: dict(post_card("moody-paneled-dining-room", "Moody Paneled Dining Room", "/ready/moody-paneled-dining-room-post.png", read(ROOT / "scripts" / "moody-paneled-dining-room-caption.txt")),
                               notice="5 of 7 items are third-party sellers (armchairs and lamp are sold by Amazon); check stock on item 1 (Fluted Natural Oak Oval Dining Table) before posting."),
        "fireplace": lambda: dict(post_card("moody-fireplace-living-room", "Moody Fireplace Living Room", "/ready/moody-fireplace-living-room-post.png", read(ROOT / "scripts" / "moody-fireplace-living-room-caption.txt")),
                                  notice="4 of 7 items are third-party sellers (sectional, swivel chair, and walnut side table are sold by Amazon); check stock on item 5 (Vintage Muted Neutral Distressed Area Rug) and check if a larger framed size is offered for item 4 (river art, listed at 12\"×16\") before posting."),
        "rustic": lambda: dict(post_card("moody-rustic-entryway", "Moody Rustic Entryway", "/ready/moody-rustic-entryway-post.png", read(ROOT / "scripts" / "moody-rustic-entryway-caption.txt")),
                              notice="6 of 7 items are third-party sellers (ceramic table lamp is sold by Amazon); check new stock on item 6 (brass & frosted glass sconces) and item 7 (aged stoneware vase) before posting."),
        "hangoverheld": lambda: dict(cards["hangover"](),
                                    notice="Held until Gina deletes the old slot Holiday Hangover, Sat Jan 2, 11am, in Instagram Scheduled content. Planned for Fri Jan 1, 3pm once it is deleted."),
        # Dec 23, 2026 6:42 AM CT (Gina): boards-only scheduling. Moved out of Not scheduled yet.
        "warmmodern": lambda: dict(post_card("the-warm-modern-living-room", "The Warm Modern Living Room", "/ready/the-warm-modern-living-room-post.png", read(ROOT / "scripts" / "the-warm-modern-living-room-caption.txt")), notice="3 of 8 items are sold by Amazon (sofa, rug, walnut side table) and 2 are third-party sellers (coffee table, floor lamp); check stock on newer listings — item 3 (artwork B0HCZYPXGD), item 6 (armchair B0DLK5GMKF), and item 8 (chandelier B0HJW4J7SP) — before posting."),
        "hardware": lambda: dict(post_card("the-hardware-edit", "The Hardware Edit", "/ready/the-hardware-edit-post.png", read(ROOT / "scripts" / "the-hardware-edit-caption.txt")), notice="Item 3 is sold by Amazon and the other 8 are third-party sellers — check stock on items 1, 4, 8, and 9 before posting. Item 6 is a 10-pack; item 5 is a walnut shelf with 9 hooks."),
        "softglow": lambda: dict(post_card("the-soft-glow-edit", "The Soft Glow Edit", "/ready/the-soft-glow-edit-post.png", read(ROOT / "scripts" / "the-soft-glow-edit-caption.txt")), notice="Items 1, 6, 8, and 9 are 2-pack listings (single fixture shown on board). Check stock on third-party listings (items 1, 2, 4, 5, 6, and 9) before posting."),
        "kathykuo": lambda: dict(post_card("the-kathy-kuo-edit", "The Kathy Kuo Edit", "/ready/the-kathy-kuo-edit-post.png", read(ROOT / "scripts" / "the-kathy-kuo-edit-caption.txt"))),
        "caressentials": lambda: post_card("the-car-essentials-edit", "The Car Essentials Edit", "/ready/the-car-essentials-edit-post.png", read(ROOT / "scripts" / "the-car-essentials-edit-caption.txt")),
        "goodnight": lambda: post_card("the-little-goodnight-things", "The Little Goodnight Things", "/ready/the-little-goodnight-things-post.png", read(ROOT / "scripts" / "the-little-goodnight-things-caption.txt")),
        "justincase": lambda: post_card("the-just-in-case-bag", "The Just-In-Case Bag", "/ready/the-just-in-case-bag-post.png", read(ROOT / "scripts" / "the-just-in-case-bag-caption.txt")),
        "glossed": lambda: post_card("glossed-over", "Glossed Over", "/ready/glossed-over-post.png", read(ROOT / "scripts" / "glossed-over-caption.txt")),
        "firstclass": lambda: post_card("first-class-energy", "First Class Energy", "/ready/first-class-energy-post.png", read(ROOT / "scripts" / "first-class-energy-caption.txt")),
        "simplysolid": lambda: post_card("simply-solid", "Simply Solid", "/ready/simply-solid-post.png", read(ROOT / "scripts" / "simply-solid-caption.txt")),
        "betweenthelines": lambda: post_card("between-the-lines", "Between the Lines", "/ready/between-the-lines-post.png", read(ROOT / "scripts" / "between-the-lines-caption.txt")),
        # Jan 2, 2027 6:59 AM CT (Gina): three Instagram posts and four Reels moved into Confirmed.
        "intothewoods": lambda: post_card("into-the-woods", "Into the Woods", "/ready/into-the-woods-post.png", read(ROOT / "scripts" / "into-the-woods-caption.txt")),
        "sohohousegirl": lambda: post_card("soho-house-girl", "Soho House Girl", "/ready/soho-house-girl-post.png", read(ROOT / "scripts" / "soho-house-girl-caption.txt")),
        "silverlining": lambda: post_card("silver-lining", "Silver Lining", "/ready/silver-lining-post.png", read(ROOT / "scripts" / "silver-lining-caption.txt")),
        "everydaytrayreel": lambda: older_reel("the-everyday-tray", "The Everyday Tray Reel", ROOT / "scripts" / "the-everyday-tray-reel-caption.txt"),
        "threepersonalitiesreel": lambda: older_reel("one-room-three-personalities", "One Room, Three Personalities Reel", ROOT / "scripts" / "one-room-three-personalities-reel-caption.txt"),
        "makeprettyreel": lambda: older_reel("things-i-make-pretty", "Things I Make Pretty for Absolutely No Reason Reel", ROOT / "scripts" / "things-i-make-pretty-reel-caption.txt"),
        "biglightreel": lambda: older_reel("the-big-light-is-banned", "The Big Light Is Banned Reel", ROOT / "scripts" / "the-big-light-is-banned-reel-caption.txt"),
    }

    confirmed = [
        # Dec 21, 2026 (Gina via Side Hustle): already-posted items removed from /ready; Wed Dec 16-Fri Dec 18 are now empty and dropped.
        # Dec 21, 2026 10:26 PM CT (Gina): The Holiday Hangover and New Year, Better Bedroom moved off their old Sat Dec 19 slots.
        # Dec 21, 2026 10:31 PM CT (Gina): The Moody Coffee Bar Reel, The Bookish Girl Reel, Soho Home Vibes and One More Chapter posted; Sat Dec 19-Mon Dec 21 dropped.
        ("Tue Dec 22", [("7am", "giftcloset"), ("11am", "metime"), ("3pm", "forhim"), ("7pm", "soak")], None),
        ("Wed Dec 23", [("7am", "anthro"), ("11am", "midweek"), ("3pm", "college"), ("7pm", "teenboy")], None),
        ("Thu Dec 24", [("7am", "guest"), ("11am", "atw"), ("12pm", "atwreel"), ("3pm", "decorguide"), ("7pm", "hosting")], None),
        ("Fri Dec 25", [("7am", "aritzia"), ("11am", "kitchen"), ("3pm", "bar"), ("7pm", "choccherry")], "Noon Reel slot empty — Candle Glow Reel skipped."),
        ("Sat Dec 26", [("7am", "candlePost"), ("11am", "lodge"), ("12pm", "collectedReel"), ("3pm", "pink"), ("7pm", "burgundy")], None),
        ("Sun Dec 27", [("7am", "collected"), ("11am", "darkfem")], "Noon Reel slot empty — Wild at Home Reel skipped."),
        ("Mon Dec 28", [("7am", "monday")], None),
        # Dec 22, 2026 7:19 PM CT (Gina): final scheduling retry; these moved from Waiting into Confirmed.
        ("Tue Dec 29", [("12pm", "wishesReel"), ("7pm", "matteblack")], None),
        ("Wed Dec 30", [("7am", "elevkitchen"), ("11am", "mugshelf"), ("12pm", "mcgeeReel")], None),
        ("Thu Dec 31", [("12pm", "latteReel"), ("7pm", "newyear")], None),
        # Dec 23, 2026 6:42 AM CT (Gina): Warm Modern Living Room Fri Jan 1 7am; The Hardware Edit Fri Jan 1 7pm.
        ("Fri Jan 1", [("7am", "warmmodern"), ("11am", "friday"), ("7pm", "hardware")], None),
        ("Sat Jan 2", [("7pm", "dining")], None),
        ("Sun Jan 3", [("11am", "fireplace"), ("3pm", "rustic")], None),
        # Dec 23, 2026 6:42 AM CT (Gina): The Kathy Kuo Edit Mon Jan 4 7am.
        ("Mon Jan 4", [("7am", "kathykuo")], None),
        # Dec 27, 2026 (Gina via Side Hustle): newly scheduled Instagram slots Thu Jan 7 and Fri Jan 8; matching Pinterest pins stay in Not scheduled yet.
        ("Thu Jan 7", [("7am", "caressentials"), ("11am", "goodnight"), ("3pm", "justincase"), ("7pm", "glossed")], None),
        ("Fri Jan 8", [("7am", "firstclass"), ("11am", "simplysolid"), ("3pm", "betweenthelines")], None),
        # Jan 2, 2027 6:59 AM CT (Gina): "Collections update, line by line:
        # Confirmed in: Everyday Tray Reel Jan 13 noon, One Room Three Personalities Jan 15 noon, Things I Make Pretty Jan 16 noon, Big Light Is Banned Jan 17 noon, Into the Woods Jan 18 7pm, Soho House Girl Jan 19 3pm, Silver Lining Jan 19 7pm."
        # Instagram scheduling only; matching Pinterest pins stay in Not scheduled yet. Reels stay on /ready-to-reel only.
        ("Wed Jan 13", [("12pm", "everydaytrayreel")], None),
        ("Fri Jan 15", [("12pm", "threepersonalitiesreel")], None),
        ("Sat Jan 16", [("12pm", "makeprettyreel")], None),
        ("Sun Jan 17", [("12pm", "biglightreel")], None),
        ("Mon Jan 18", [("7pm", "intothewoods")], None),
        ("Tue Jan 19", [("3pm", "sohohousegirl"), ("7pm", "silverlining")], None),
    ]
    waiting = [
        # Dec 22, 2026 7:19 PM CT (Gina): final scheduling retry. Seven items moved to Confirmed; the uncertain items stay here with their times.
        ("Sun Dec 27", [("3pm", "rl239", "Uncertain"), ("TBD", "camel")], None),
        ("Mon Dec 28", [("TBD", "coffeebaredit"), ("12pm", "prowlReel"), ("3pm", "bathcounter", "Uncertain"), ("7pm", "mcgee", "Uncertain")], "No time was given for Coffee Bar Edit."),
        ("Tue Dec 29", [("11am", "varley", "Uncertain"), ("3pm", "housewarming", "Uncertain")], None),
        ("Wed Dec 30", [("3pm", "lightoak", "Uncertain"), ("7pm", "organicoffice", "Uncertain")], None),
        ("Fri Jan 1", [("3pm", "hangoverheld", "Held until old slot deleted")], "Held until Gina deletes the old slot Holiday Hangover, Sat Jan 2, 11am, in Instagram Scheduled content."),
        ("Sat Jan 2", [("7am", "moodyentry", "Held until old slot deleted"), ("11am", "bath", "Held until old slot deleted"), ("3pm", "euro", "Held until old slot deleted")], "Held until Gina deletes the old slots in Instagram Scheduled content: Moody Entryway Thu Dec 31, 7am; The Luxury Bath Edit Thu Dec 31, 11am; The European Apartment Thu Dec 31, 3pm."),
        # Dec 23, 2026 6:42 AM CT (Gina): The Soft Glow Edit Sun Jan 3 7pm — uncertain (scheduling card timed out).
        ("Sun Jan 3", [("7pm", "softglow", "Uncertain")], None),
    ]

    out_sections = []
    used_slugs_posts = set()
    used_reel_days = set()
    problems = []

    def build(section_name, days):
        out_days = []
        for entry in days:
            day, slots, note = entry
            items = []
            for slot in slots:
                t, key = slot[0], slot[1]
                label = slot[2] if len(slot) > 2 else None
                c = cards[key]()
                if c["slug"] not in boards:
                    problems.append(f"{c['title']}: slug {c['slug']} missing from boards.ts")
                for f in (c.get("feed"), c.get("reel")):
                    if f and not (ROOT / "public" / f.lstrip("/")).exists():
                        problems.append(f"{c['title']}: missing asset {f}")
                if not c.get("caption"):
                    problems.append(f"{c['title']}: missing caption")
                if c["kind"] == "post":
                    used_slugs_posts.add(c["slug"])
                if t == "TBD":
                    c.update({"section": section_name, "day": day, "time": "Time TBD", "label": label,
                              "when": f"{day}, time TBD"})
                else:
                    time = {"7am": "7:00 AM", "11am": "11:00 AM", "12pm": "12:00 PM", "3pm": "3:00 PM", "7pm": "7:00 PM"}[t]
                    c.update({"section": section_name, "day": day, "time": f"{time} CT", "label": label,
                              "when": f"{day}, {time} CT"})
                items.append(c)
            out_days.append({"day": day, "note": note, "items": items})
        return {"section": section_name, "days": out_days}

    out_sections.append(build(CONFIRMED, confirmed))
    out_sections.append(build(WAITING, waiting))

    # Dec 22, 2026 7:19 PM CT (Gina): uncertain slots; keep any existing card notice after the uncertain note.
    UNCERTAIN = "Uncertain — restart interrupted scheduling; check Instagram Scheduled content before rescheduling."
    UNCERTAIN_RL = "Uncertain since Dec 18 — check Instagram Scheduled content before rescheduling."
    uncertain_posts = {"bathroom-counter", "mcgee-and-co-vibes", "the-varley-look-for-less",
                       "housewarming-gifts-that-look-expensive", "light-oak-and-ivory-edit", "organic-office"}
    UNCERTAIN_SG = "Uncertain — scheduling card timed out; check Instagram Scheduled content to confirm Sun Jan 3, 7pm."
    for day in out_sections[1]["days"]:
        for c in day["items"]:
            note = None
            if c["slug"] == "ralph-lauren-vibes-239" and c.get("kind") != "reel":
                note = UNCERTAIN_RL
            elif c["slug"] in uncertain_posts and c.get("kind") != "reel":
                note = UNCERTAIN
            elif c["slug"] == "the-soft-glow-edit" and c.get("kind") != "reel":
                note = UNCERTAIN_SG
            if note:
                c["notice"] = note + (" " + c["notice"] if c.get("notice") else "")

    posted = []
    for n, slug, title, feed, cap in [
        ("01/04", "wild-at-home", "Wild at Home", "/ready/wild-at-home-post.png", Q / "OLD - posted/wild-at-home-23/23 - Wild at Home.txt"),
        ("02/04", "naturally-wild", "Naturally Wild", "/ready/naturally-wild-post.png", S / "22 - Naturally Wild.txt"),
        ("03/04", "dressed-to-prowl", "Dressed to Prowl", "/ready/dressed-to-prowl-post.png", S / "19 - Dressed to Prowl.txt"),
        ("04/04", "wildest-wishes", "Wildest Wishes", "/ready/wildest-wishes-post.png", S / "21 - Wildest Wishes.txt"),
    ]:
        posted.append({"slug": slug, "title": f"{title} (Leopard Diaries {n})", "feed": feed, "url": f"{SITE}/b/{slug}"})

    # Already posted and removed from /ready (Dec 21, 2026). Their /b/<slug> shop pages stay live.
    removed_posted = {
        "the-black-edit-gifts", "the-off-duty-it-girl", "the-olive-edit", "the-espresso-edit-gifts",
        "the-navy-edit", "the-expensive-looking-kitchen", "the-football-mom-edit", "a-touch-of-olive",
        "after-dark", "the-cool-mom-starter-pack", "its-in-the-bag", "cozy-and-moody-brrr-basket",
        "a-clean-slate", "winter-entryway", "west-elm-warm-tones", "pottery-barn-fireside",
        "cb2-after-dark", "ralph-lauren-library", "zara-home-kitchen",
        # Posted Dec 19-21, 2026 (Gina confirmed Dec 21, 10:31 PM CT).
        "the-moody-coffee-bar", "the-bookish-girl", "soho-home-at-home", "one-more-chapter",
    }
    unscheduled = []
    for r in old:
        if r["slug"] in removed_posted:
            continue  # posted; keep off /ready
        g = r.get("group") or ""
        if g == "Still to post" and r["slug"] in ("dressed-to-prowl", "wildest-wishes", "naturally-wild"):
            continue  # Leopard Diaries posts -> Posted
        if g == "Still to post" and r["slug"] in used_slugs_posts:
            continue
        if g.startswith("Week of reels"):
            continue  # all 7 week reels are in the waiting section
        if g.startswith("Approved on the older site") and r["slug"] in used_slugs_posts:
            continue  # now scheduled (e.g. Luxury Guest Room, Neutral Hosting)
        rr = dict(r)
        rr["section"] = "Not scheduled yet"
        unscheduled.append(rr)

    # Dec 21, 2026 10:26 PM CT (Gina): the six newly approved boards moved into Confirmed (Dec 31-Jan 3) or Waiting (Jan 1-2, held pending deletions).

    # Gina approved Small Amazon Gifts That Look Expensive (Last-Minute Finds, Reel 01), Dec 22, 2026 6:42 AM CT.
    unscheduled.append({"n": None, "slug": "last-minute-small-gifts-reel-01", "title": "Small Amazon Gifts That Look Expensive Reel",
                        "feed": "/ready/last-minute-small-gifts-reel-01-cover.png", "story": None,
                        "reel": "/ready/last-minute-small-gifts-reel-01-reel.mp4", "poster": "/ready/last-minute-small-gifts-reel-01-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "last-minute-small-gifts-reel-01-caption.txt"),
                        "postedKey": "fph-posted-last-minute-small-gifts-reel-01-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    # Gina approved Little Things That Just Make Sense (batch 265, Reel), Dec 22, 2026 8:37 AM CT.
    unscheduled.append({"n": None, "slug": "little-things-that-make-sense-reel", "title": "Little Things That Just Make Sense Reel",
                        "feed": "/ready/little-things-that-make-sense-reel-cover.png", "story": None,
                        "reel": "/ready/little-things-that-make-sense-reel-reel.mp4", "poster": "/ready/little-things-that-make-sense-reel-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "little-things-that-make-sense-reel-caption.txt"),
                        "postedKey": "fph-posted-little-things-that-make-sense-reel-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    # Gina approved The Kitchen Little Luxuries (batch 266, Reel), Dec 22, 2026 9:54 AM CT.
    unscheduled.append({"n": None, "slug": "the-kitchen-little-luxuries-reel", "title": "The Kitchen Little Luxuries Reel",
                        "feed": "/ready/the-kitchen-little-luxuries-reel-cover.png", "story": None,
                        "reel": "/ready/the-kitchen-little-luxuries-reel-reel.mp4", "poster": "/ready/the-kitchen-little-luxuries-reel-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "the-kitchen-little-luxuries-reel-caption.txt"),
                        "postedKey": "fph-posted-the-kitchen-little-luxuries-reel-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    # Gina approved Art of the Frame (Expensive Details Series 03/06, batch 273, 4:5), Dec 22, 2026 8:50 PM CT.
    unscheduled.append({"n": None, "slug": "art-of-the-frame", "title": "Art of the Frame",
                        "feed": "/ready/art-of-the-frame-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "art-of-the-frame-caption.txt"),
                        "postedKey": "fph-posted-art-of-the-frame", "group": "Approved, not scheduled yet",
                        "notice": "Waiting to be scheduled: blocked by Instagram\u2019s 45-post queue limit (Dec 23, 2026); slots free up as posts publish. Check stock on third-party listings (items 1–5 and 9) before posting. Item 2 is an 8-piece set (4 shown), item 4 is a mini 2.5×3.5\" frame, and item 5 is a set of 2 ledges (1 shown).",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    # Gina approved The Texture Edit (Expensive Details Series 04/06, batch 274, 4:5), Dec 23, 2026 12:39 AM CT.
    unscheduled.append({"n": None, "slug": "the-texture-edit", "title": "The Texture Edit",
                        "feed": "/ready/the-texture-edit-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-texture-edit-caption.txt"),
                        "postedKey": "fph-posted-the-texture-edit", "group": "Approved, not scheduled yet",
                        "notice": "Waiting to be scheduled: blocked by Instagram\u2019s 45-post queue limit (Dec 23, 2026); slots free up as posts publish. Item 5 is sold by Amazon; items 1, 3, 4, 6, 7, and 8 are third-party listings. Quick stock glance on items 2 and 9 before scheduling.",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    # Gina approved The Finishing Touch v2 (Expensive Details Series 06/06, batch 276, 4:5), Dec 23, 2026 12:43 AM CT.
    unscheduled.append({"n": None, "slug": "the-finishing-touch", "title": "The Finishing Touch",
                        "feed": "/ready/the-finishing-touch-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-finishing-touch-caption.txt"),
                        "postedKey": "fph-posted-the-finishing-touch", "group": "Approved, not scheduled yet",
                        "notice": "Waiting to be scheduled: blocked by Instagram\u2019s 45-post queue limit (Dec 23, 2026); slots free up as posts publish. Quick stock glance before posting: items #01, #03, and #07 are lower-review Amazon listings.",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    # Gina approved The Beautifully Set Table v2 (Expensive Details Series 05/06, 4:5), Dec 23, 2026 12:47 AM CT.
    unscheduled.append({"n": None, "slug": "the-beautifully-set-table", "title": "The Beautifully Set Table",
                        "feed": "/ready/the-beautifully-set-table-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-beautifully-set-table-caption.txt"),
                        "postedKey": "fph-posted-the-beautifully-set-table", "group": "Approved, not scheduled yet",
                        "notice": "Waiting to be scheduled: blocked by Instagram\u2019s 45-post queue limit (Dec 23, 2026); slots free up as posts publish.",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved The Arhaus Edit v3 (Designer Home Edit 01/06, 4:5), Dec 23, 2026.
    unscheduled.append({"n": None, "slug": "the-arhaus-edit", "title": "The Arhaus Edit",
                        "feed": "/ready/the-arhaus-edit-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-arhaus-edit-caption.txt"),
                        "postedKey": "fph-posted-the-arhaus-edit", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina asked (Dec 23, 2026) for the matching 1000x1500 (2:3) Pinterest pin of each approved
    # Designer Home Edit board on /ready so she can pin it manually. Separate "PINTEREST PIN" card
    # right after its board. To add 02/06-06/06: copy the pin PNG to public/ready/<slug>-pinterest.png,
    # save its pinterest-pin.txt as scripts/<slug>-pinterest-pin.txt, and append pinterest_pin(...).
    def pinterest_pin(slug: str, title: str, has_shop_page: bool = True) -> dict:
        txt = read(ROOT / "scripts" / f"{slug}-pinterest-pin.txt")
        fields = {}
        # Accept both "Pin Title:"/"Pin Description:" and plain "Title:"/"Description:".
        # "Board suggestion:" is a note for Gina, not part of the pin description.
        for part in re.split(r"\n(?=(?:Pin )?(?:Title|Description):|Destination URL:|Board suggestion:)", txt.strip()):
            k, _, val = part.partition(":")
            k = k.strip()
            if k in ("Title", "Pin Title"):
                k = "Pin Title"
            elif k in ("Description", "Pin Description"):
                k = "Pin Description"
            fields[k] = val.strip()
        # Greeting pins with no shop page have no Destination URL. Do not invent /b/<slug>.
        if has_shop_page:
            destination = fields["Destination URL"]
        else:
            destination = ""
        card = {"n": None, "slug": slug, "title": f"{title} — Pinterest Pin",
                "feed": None, "story": None, "caption": None, "kind": "pinterest",
                "pin": {"image": f"/ready/{slug}-pinterest.png", "title": fields["Pin Title"],
                        "description": fields["Pin Description"], "destination": destination},
                "postedKey": f"fph-posted-{slug}-pinterest", "group": "Approved, not scheduled yet",
                "when": None, "scheduled": False, "section": "Not scheduled yet"}
        if not has_shop_page:
            card["hasShopPage"] = False
        return card

    unscheduled.append(pinterest_pin("the-arhaus-edit", "The Arhaus Edit"))

    # Gina approved The RH Edit v3 (Designer Home Edit 02/06, 4:5) + its 1000x1500 Pinterest pin v2, Dec 23, 2026.
    unscheduled.append({"n": None, "slug": "the-rh-edit", "title": "The RH Edit",
                        "feed": "/ready/the-rh-edit-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-rh-edit-caption.txt"),
                        "postedKey": "fph-posted-the-rh-edit", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-rh-edit", "The RH Edit"))

    # Gina approved The Anthropologie Edit v2 (Designer Home Edit 04/06, 4:5) + its 1000x1500 Pinterest pin v2, Dec 23, 2026.
    unscheduled.append({"n": None, "slug": "the-anthropologie-edit", "title": "The Anthropologie Edit",
                        "feed": "/ready/the-anthropologie-edit-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-anthropologie-edit-caption.txt"),
                        "postedKey": "fph-posted-the-anthropologie-edit", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-anthropologie-edit", "The Anthropologie Edit"))

    # Gina approved The Soho Home Edit v3 (Designer Home Edit 05/06, 4:5) + its 1000x1500 Pinterest pin v3, Dec 23, 2026.
    unscheduled.append({"n": None, "slug": "the-soho-home-edit", "title": "The Soho Home Edit",
                        "feed": "/ready/the-soho-home-edit-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-soho-home-edit-caption.txt"),
                        "postedKey": "fph-posted-the-soho-home-edit", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-soho-home-edit", "The Soho Home Edit"))

    # Gina approved The CB2 Edit v2 (Designer Home Edit 03/06, 4:5) + its 1000x1500 Pinterest pin v2, Dec 24, 2026.
    unscheduled.append({"n": None, "slug": "the-cb2-edit", "title": "The CB2 Edit",
                        "feed": "/ready/the-cb2-edit-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-cb2-edit-caption.txt"),
                        "postedKey": "fph-posted-the-cb2-edit", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-cb2-edit", "The CB2 Edit"))

    # Gina approved The Ralph Lauren Edit v1 (Designer Home Edit 06/06, 4:5) + its 1000x1500 Pinterest pin v1, Dec 24, 2026.
    unscheduled.append({"n": None, "slug": "the-ralph-lauren-edit", "title": "The Ralph Lauren Edit",
                        "feed": "/ready/the-ralph-lauren-edit-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-ralph-lauren-edit-caption.txt"),
                        "postedKey": "fph-posted-the-ralph-lauren-edit", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-ralph-lauren-edit", "The Ralph Lauren Edit"))

    # Gina approved 01/04 Pretty Little Vanity Upgrades v3 (The Little Upgrades Edit, 4:5) + its 1000x1500 Pinterest pin v3, Dec 24, 2026.
    unscheduled.append({"n": None, "slug": "pretty-little-vanity-upgrades", "title": "Pretty Little Vanity Upgrades",
                        "feed": "/ready/pretty-little-vanity-upgrades-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "pretty-little-vanity-upgrades-caption.txt"),
                        "postedKey": "fph-posted-pretty-little-vanity-upgrades", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("pretty-little-vanity-upgrades", "Pretty Little Vanity Upgrades"))

    # Gina approved 02/04 The Car Essentials Edit v2 (The Little Upgrades Edit, 4:5) + its 1000x1500 Pinterest pin v2, Dec 25, 2026.
    # Dec 27, 2026: The Car Essentials Edit Instagram card moved to Scheduled (Thu Jan 7 / Fri Jan 8); its Pinterest pin stays below.
    unscheduled.append(pinterest_pin("the-car-essentials-edit", "The Car Essentials Edit"))

    # Gina approved 03/04 The Little Goodnight Things v2 (The Little Upgrades Edit, 4:5) + its 1000x1500 Pinterest pin v2, Dec 25, 2026.
    # Dec 27, 2026: The Little Goodnight Things Instagram card moved to Scheduled (Thu Jan 7 / Fri Jan 8); its Pinterest pin stays below.
    unscheduled.append(pinterest_pin("the-little-goodnight-things", "The Little Goodnight Things"))

    # Gina approved 04/04 The Just-In-Case Bag v2 (The Little Upgrades Edit finale, 4:5) + its 1000x1500 Pinterest pin v2, Dec 25, 2026.
    # Dec 27, 2026: The Just-In-Case Bag Instagram card moved to Scheduled (Thu Jan 7 / Fri Jan 8); its Pinterest pin stays below.
    unscheduled.append(pinterest_pin("the-just-in-case-bag", "The Just-In-Case Bag"))

    # Gina approved Glossed Over v3 (The Moody Lifestyle Edit, Collection V, 4:5) + its 1000x1500 Pinterest pin v3, Dec 25, 2026.
    # Dec 27, 2026: Glossed Over Instagram card moved to Scheduled (Thu Jan 7 / Fri Jan 8); its Pinterest pin stays below.
    unscheduled.append(pinterest_pin("glossed-over", "Glossed Over"))

    # Gina approved Not Your Mother's Floral v2 (The Moody Lifestyle Edit, Collection III, 09/09) + its 1000x1500 Pinterest pin, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "not-your-mothers-floral", "title": "Not Your Mother's Floral",
                        "feed": "/ready/not-your-mothers-floral-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "not-your-mothers-floral-caption.txt"),
                        "postedKey": "fph-posted-not-your-mothers-floral", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("not-your-mothers-floral", "Not Your Mother's Floral"))

    # Gina approved 01/03 First Class Energy v2 (The Pretty Passport Collection, 4:5) + its 1000x1500 Pinterest pin v2, Dec 25, 2026.
    # Dec 27, 2026: First Class Energy Instagram card moved to Scheduled (Thu Jan 7 / Fri Jan 8); its Pinterest pin stays below.
    unscheduled.append(pinterest_pin("first-class-energy", "First Class Energy"))

    # Gina approved 01/04 Simply Solid v2 (Pattern Play — The Collection, 4:5) + its 1000x1500 Pinterest pin v2, Dec 25, 2026.
    # Dec 27, 2026: Simply Solid Instagram card moved to Scheduled (Thu Jan 7 / Fri Jan 8); its Pinterest pin stays below.
    unscheduled.append(pinterest_pin("simply-solid", "Simply Solid"))

    # Gina approved 02/04 Between the Lines v4 (Pattern Play — The Collection, 4:5) + its 1000x1500 Pinterest pin v4, Dec 25, 2026.
    # Dec 27, 2026: Between the Lines Instagram card moved to Scheduled (Thu Jan 7 / Fri Jan 8); its Pinterest pin stays below.
    unscheduled.append(pinterest_pin("between-the-lines", "Between the Lines"))

    # Gina approved 03/04 Spot On v3 (Pattern Play — The Collection, 4:5) + its 1000x1500 Pinterest pin v3, Dec 25, 2026.
    unscheduled.append({"n": None, "slug": "spot-on", "title": "Spot On",
                        "feed": "/ready/spot-on-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "spot-on-caption.txt"),
                        "postedKey": "fph-posted-spot-on", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("spot-on", "Spot On"))

    # Gina approved 04/04 Shape of Things v2 (Pattern Play — The Collection, 4:5) + its 1000x1500 Pinterest pin v2, Dec 25, 2026.
    unscheduled.append({"n": None, "slug": "shape-of-things", "title": "Shape of Things",
                        "feed": "/ready/shape-of-things-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "shape-of-things-caption.txt"),
                        "postedKey": "fph-posted-shape-of-things", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("shape-of-things", "Shape of Things"))

    # Gina approved 04/05 The Art of Sound v3 (The Five Senses Collection, 4:5) + its 1000x1500 Pinterest pin v3, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-art-of-sound", "title": "The Art of Sound",
                        "feed": "/ready/the-art-of-sound-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-art-of-sound-caption.txt"),
                        "postedKey": "fph-posted-the-art-of-sound", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-art-of-sound", "The Art of Sound"))

    # Gina approved 05/05 The Art of Taste v2 (The Five Senses Collection, 4:5) + its 1000x1500 Pinterest pin v2, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-art-of-taste", "title": "The Art of Taste",
                        "feed": "/ready/the-art-of-taste-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-art-of-taste-caption.txt"),
                        "postedKey": "fph-posted-the-art-of-taste", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-art-of-taste", "The Art of Taste"))

    # Gina approved 01/06 The Coffee Corner v3 (The Pretty Little Corners Collection, 4:5) + its 1000x1500 Pinterest pin v3, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-coffee-corner", "title": "The Coffee Corner",
                        "feed": "/ready/the-coffee-corner-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-coffee-corner-caption.txt"),
                        "postedKey": "fph-posted-the-coffee-corner", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-coffee-corner", "The Coffee Corner"))

    # Gina approved 02/06 The Vanity Corner v4 (The Pretty Little Corners Collection, 4:5) + its 1000x1500 Pinterest pin v4, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-vanity-corner", "title": "The Vanity Corner",
                        "feed": "/ready/the-vanity-corner-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-vanity-corner-caption.txt"),
                        "postedKey": "fph-posted-the-vanity-corner", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-vanity-corner", "The Vanity Corner"))

    # Gina approved 06/06 The Bedside Corner v3 (The Pretty Little Corners Collection, 4:5) + its 1000x1500 Pinterest pin v3, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-bedside-corner", "title": "The Bedside Corner",
                        "feed": "/ready/the-bedside-corner-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-bedside-corner-caption.txt"),
                        "postedKey": "fph-posted-the-bedside-corner", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-bedside-corner", "The Bedside Corner"))

    # Gina approved 05/06 The Dressing Room v3 (The Five-Star Collection, 4:5) + its 1000x1500 Pinterest pin v3, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-dressing-room", "title": "The Dressing Room",
                        "feed": "/ready/the-dressing-room-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-dressing-room-caption.txt"),
                        "postedKey": "fph-posted-the-dressing-room", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-dressing-room", "The Dressing Room"))

    # Gina approved 02/06 The Lobby v5 (The Five-Star Collection, 4:5) + its 1000x1500 Pinterest pin v5, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-lobby", "title": "The Lobby",
                        "feed": "/ready/the-lobby-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-lobby-caption.txt"),
                        "postedKey": "fph-posted-the-lobby", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-lobby", "The Lobby"))

    # Gina approved 03/06 The Spa v4 (The Five-Star Collection, 4:5) + its 1000x1500 Pinterest pin v4, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-spa", "title": "The Spa",
                        "feed": "/ready/the-spa-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-spa-caption.txt"),
                        "postedKey": "fph-posted-the-spa", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-spa", "The Spa"))

    # Gina approved 02/05 The Art of Touch v3 (The Five Senses Collection · Touch, 4:5) + its 1000x1500 Pinterest pin v3, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-art-of-touch", "title": "The Art of Touch",
                        "feed": "/ready/the-art-of-touch-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-art-of-touch-caption.txt"),
                        "postedKey": "fph-posted-the-art-of-touch", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-art-of-touch", "The Art of Touch"))

    # Gina approved 03/05 The Art of Scent v3 (The Five Senses Collection · Scent, 4:5) + its 1000x1500 Pinterest pin v3, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-art-of-scent", "title": "The Art of Scent",
                        "feed": "/ready/the-art-of-scent-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-art-of-scent-caption.txt"),
                        "postedKey": "fph-posted-the-art-of-scent", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-art-of-scent", "The Art of Scent"))

    # Gina approved 03/06 The Reading Corner v5 (The Pretty Little Corners Collection, 4:5) + its 1000x1500 Pinterest pin v5, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-reading-corner", "title": "The Reading Corner",
                        "feed": "/ready/the-reading-corner-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-reading-corner-caption.txt"),
                        "postedKey": "fph-posted-the-reading-corner", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-reading-corner", "The Reading Corner"))

    # Gina approved 04/06 The Entryway Corner v6 (The Pretty Little Corners Collection, 4:5) + its 1000x1500 Pinterest pin v6, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-entryway-corner", "title": "The Entryway Corner",
                        "feed": "/ready/the-entryway-corner-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-entryway-corner-caption.txt"),
                        "postedKey": "fph-posted-the-entryway-corner", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-entryway-corner", "The Entryway Corner"))

    # Gina approved 05/06 The Cocktail Corner v6 (The Pretty Little Corners Collection, 4:5) + its 1000x1500 Pinterest pin v6, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-cocktail-corner", "title": "The Cocktail Corner",
                        "feed": "/ready/the-cocktail-corner-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-cocktail-corner-caption.txt"),
                        "postedKey": "fph-posted-the-cocktail-corner", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-cocktail-corner", "The Cocktail Corner"))

    # Gina approved 04/06 The Minibar v4 (The Five-Star Collection, 4:5) + its 1000x1500 Pinterest pin v4, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-minibar", "title": "The Minibar",
                        "feed": "/ready/the-minibar-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-minibar-caption.txt"),
                        "postedKey": "fph-posted-the-minibar", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-minibar", "The Minibar"))

    # Gina approved 06/06 Turndown Service v5 (The Five-Star Collection, 4:5) + its 1000x1500 Pinterest pin v5, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "turndown-service", "title": "Turndown Service",
                        "feed": "/ready/turndown-service-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "turndown-service-caption.txt"),
                        "postedKey": "fph-posted-turndown-service", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("turndown-service", "Turndown Service"))

    # Gina approved 01/06 The Suite v4 (The Five-Star Collection, 4:5) + its 1000x1500 Pinterest pin v4, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-suite", "title": "The Suite",
                        "feed": "/ready/the-suite-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-suite-caption.txt"),
                        "postedKey": "fph-posted-the-suite", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-suite", "The Suite"))

    # Gina approved 01/05 The Art of Seeing v5 (The Five Senses Collection, 4:5) + its 1000x1500 Pinterest pin v5, Dec 26, 2026.
    unscheduled.append({"n": None, "slug": "the-art-of-seeing", "title": "The Art of Seeing",
                        "feed": "/ready/the-art-of-seeing-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-art-of-seeing-caption.txt"),
                        "postedKey": "fph-posted-the-art-of-seeing", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-art-of-seeing", "The Art of Seeing"))

    # Gina approved 04/06 Into the Woods v4 (The Material Girls, 4:5) + its 1000x1500 Pinterest pin v4, Dec 26, 2026.
    unscheduled.append(pinterest_pin("into-the-woods", "Into the Woods"))

    # Gina approved Rich Aunt Aesthetic v1 (batch 243, Home Meets Style Collection II; grouped with The Moody Lifestyle Edit) + its 1000x1500 Pinterest pin v1, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "rich-aunt-aesthetic", "title": "Rich Aunt Aesthetic",
                        "feed": "/ready/rich-aunt-aesthetic-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "rich-aunt-aesthetic-caption.txt"),
                        "postedKey": "fph-posted-rich-aunt-aesthetic", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("rich-aunt-aesthetic", "Rich Aunt Aesthetic"))

    # Gina approved House of Stripes v1 (The Moody Lifestyle Edit, Collection II, 05/06) + its 1000x1500 Pinterest pin v1, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "house-of-stripes", "title": "House of Stripes",
                        "feed": "/ready/house-of-stripes-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "house-of-stripes-caption.txt"),
                        "postedKey": "fph-posted-house-of-stripes", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("house-of-stripes", "House of Stripes"))

    # Gina approved Espresso Martini v2 (Moody Lifestyle Edit II, 04/06) + its 1000x1500 Pinterest pin, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "espresso-martini", "title": "Espresso Martini",
                        "feed": "/ready/espresso-martini-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "espresso-martini-caption.txt"),
                        "postedKey": "fph-posted-espresso-martini", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("espresso-martini", "Espresso Martini"))

    # Gina approved Coastal After Dark v2 (Home Meets Style, Collection III; grouped with The Moody Lifestyle Edit) + its 1000x1500 Pinterest pin, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "coastal-after-dark", "title": "Coastal After Dark",
                        "feed": "/ready/coastal-after-dark-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "coastal-after-dark-caption.txt"),
                        "postedKey": "fph-posted-coastal-after-dark", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("coastal-after-dark", "Coastal After Dark"))

    # Gina approved Smells Like Money v2 (grouped with The Moody Lifestyle Edit) + its 1000x1500 Pinterest pin, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "smells-like-money", "title": "Smells Like Money",
                        "feed": "/ready/smells-like-money-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "smells-like-money-caption.txt"),
                        "postedKey": "fph-posted-smells-like-money", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("smells-like-money", "Smells Like Money"))

    # Gina approved The Collected Living Room v1 (The Moody Home Collection 01/06) + its 1000x1500 Pinterest pin, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-collected-living-room", "title": "The Collected Living Room",
                        "feed": "/ready/the-collected-living-room-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-collected-living-room-caption.txt"),
                        "postedKey": "fph-posted-the-collected-living-room", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-collected-living-room", "The Collected Living Room"))

    # Gina approved The Jewel-Box Powder Room v2 (The Moody Home Collection 05/06, borderless) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-jewel-box-powder-room", "title": "The Jewel-Box Powder Room",
                        "feed": "/ready/the-jewel-box-powder-room-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-jewel-box-powder-room-caption.txt"),
                        "postedKey": "fph-posted-the-jewel-box-powder-room", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-jewel-box-powder-room", "The Jewel-Box Powder Room"))

    # Gina approved The Sunday Reading Room v2 (The Moody Home Collection 06/06, borderless) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-sunday-reading-room", "title": "The Sunday Reading Room",
                        "feed": "/ready/the-sunday-reading-room-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-sunday-reading-room-caption.txt"),
                        "postedKey": "fph-posted-the-sunday-reading-room", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-sunday-reading-room", "The Sunday Reading Room"))

    # Gina approved The Country Club v1 (The Good Life Collection 01/06, Batch 337) + its 1000x1500 Pinterest pin v1, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-country-club", "title": "The Country Club",
                        "feed": "/ready/the-country-club-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-country-club-caption.txt"),
                        "postedKey": "fph-posted-the-country-club", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-country-club", "The Country Club"))

    # Gina approved Houndstooth & Heels v2 (The House of Patterns 01/06, Batch 336) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "houndstooth-and-heels", "title": "Houndstooth & Heels",
                        "feed": "/ready/houndstooth-and-heels-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "houndstooth-and-heels-caption.txt"),
                        "postedKey": "fph-posted-houndstooth-and-heels", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("houndstooth-and-heels", "Houndstooth & Heels"))

    # Gina approved Toile Story v2 (The House of Patterns 02/06, Batch 343) + its 1000x1500 Pinterest pin v2, Jan 1, 2027.
    unscheduled.append({"n": None, "slug": "toile-story", "title": "Toile Story",
                        "feed": "/ready/toile-story-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "toile-story-caption.txt"),
                        "postedKey": "fph-posted-toile-story", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("toile-story", "Toile Story"))

    # Gina approved Wild Things v3 (The House of Patterns 03/06, Batch 344) + its 1000x1500 Pinterest pin v3, Jan 2, 2027.
    unscheduled.append({"n": None, "slug": "wild-things", "title": "Wild Things",
                        "feed": "/ready/wild-things-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "wild-things-caption.txt"),
                        "postedKey": "fph-posted-wild-things", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("wild-things", "Wild Things"))

    # Gina approved Check, Please v2.4 (The House of Patterns 05/06, Batch 346) + its 1000x1500 Pinterest pin v2.4, Jan 2, 2027.
    unscheduled.append({"n": None, "slug": "check-please", "title": "Check, Please",
                        "feed": "/ready/check-please-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "check-please-caption.txt"),
                        "postedKey": "fph-posted-check-please", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("check-please", "Check, Please"))

    # Gina approved Behind Closed Doors v2 (The Expensive-Looking Essentials 04/06, Batch 335) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "behind-closed-doors", "title": "Behind Closed Doors",
                        "feed": "/ready/behind-closed-doors-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "behind-closed-doors-caption.txt"),
                        "postedKey": "fph-posted-behind-closed-doors", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("behind-closed-doors", "Behind Closed Doors"))

    # Gina approved The Italian Kitchen v1 (The Moody Kitchen Club 01/06, Batch 316) + its 1000x1500 Pinterest pin v1, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-italian-kitchen", "title": "The Italian Kitchen",
                        "feed": "/ready/the-italian-kitchen-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-italian-kitchen-caption.txt"),
                        "postedKey": "fph-posted-the-italian-kitchen", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-italian-kitchen", "The Italian Kitchen"))

    # Gina approved The Effortless Girl v2 (The Signature Style Collection 06/06, Batch 327) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-effortless-girl", "title": "The Effortless Girl",
                        "feed": "/ready/the-effortless-girl-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-effortless-girl-caption.txt"),
                        "postedKey": "fph-posted-the-effortless-girl", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-effortless-girl", "The Effortless Girl"))

    # Gina approved Plum Perfect v4 (Moody Lifestyle Edit II 06/06, Batch 252) + its 1000x1500 Pinterest pin v4, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "plum-perfect", "title": "Plum Perfect",
                        "feed": "/ready/plum-perfect-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "plum-perfect-caption.txt"),
                        "postedKey": "fph-posted-plum-perfect", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("plum-perfect", "Plum Perfect"))

    # Gina approved The Classic Girl v2 (The Signature Style Collection 01/06, Batch 322) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-classic-girl", "title": "The Classic Girl",
                        "feed": "/ready/the-classic-girl-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-classic-girl-caption.txt"),
                        "postedKey": "fph-posted-the-classic-girl", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-classic-girl", "The Classic Girl"))

    # Gina approved The Heritage Girl v2 (The Signature Style Collection 02/06, Batch 323) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-heritage-girl", "title": "The Heritage Girl",
                        "feed": "/ready/the-heritage-girl-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-heritage-girl-caption.txt"),
                        "postedKey": "fph-posted-the-heritage-girl", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-heritage-girl", "The Heritage Girl"))

    # Gina approved The Pretty Pantry v2 (The Moody Kitchen Club 04/06, Batch 319) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-pretty-pantry", "title": "The Pretty Pantry",
                        "feed": "/ready/the-pretty-pantry-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-pretty-pantry-caption.txt"),
                        "postedKey": "fph-posted-the-pretty-pantry", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-pretty-pantry", "The Pretty Pantry"))

    # Gina approved The French Bistro v3 (The Moody Kitchen Club 05/06, Batch 320) + its 1000x1500 Pinterest pin v3, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-french-bistro", "title": "The French Bistro",
                        "feed": "/ready/the-french-bistro-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-french-bistro-caption.txt"),
                        "postedKey": "fph-posted-the-french-bistro", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-french-bistro", "The French Bistro"))

    # Gina approved Clean with Class v2 (The Expensive-Looking Essentials 01/06, Batch 332) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "clean-with-class", "title": "Clean with Class",
                        "feed": "/ready/clean-with-class-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "clean-with-class-caption.txt"),
                        "postedKey": "fph-posted-clean-with-class", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("clean-with-class", "Clean with Class"))

    # Gina approved The Modern Minimalist v2 (The Signature Style Collection 04/06, Batch 325) + its 1000x1500 Pinterest pin v2, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "the-modern-minimalist", "title": "The Modern Minimalist",
                        "feed": "/ready/the-modern-minimalist-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-modern-minimalist-caption.txt"),
                        "postedKey": "fph-posted-the-modern-minimalist", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-modern-minimalist", "The Modern Minimalist"))

    # Gina approved Dirty Martini v5 (Moody Lifestyle Edit 01/03, Batch 247) + its 1000x1500 Pinterest pin v5, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "dirty-martini", "title": "Dirty Martini",
                        "feed": "/ready/dirty-martini-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "dirty-martini-caption.txt"),
                        "postedKey": "fph-posted-dirty-martini", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("dirty-martini", "Dirty Martini"))

    # Gina approved Soho House Girl v4 (Batch 244, standalone Home Meets Style) + its 1000x1500 Pinterest pin v4, Dec 27, 2026.
    unscheduled.append(pinterest_pin("soho-house-girl", "Soho House Girl"))

    # Gina approved Chance of Rain v2 (The Weather Report 01/06, Batch 328) + its 1000x1500 Pinterest pin v2, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "chance-of-rain", "title": "Chance of Rain",
                        "feed": "/ready/chance-of-rain-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "chance-of-rain-caption.txt"),
                        "postedKey": "fph-posted-chance-of-rain", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("chance-of-rain", "Chance of Rain"))

    # Gina approved Snow Advisory v3 (The Weather Report 02/06, Batch 329) + its 1000x1500 Pinterest pin v3, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "snow-advisory", "title": "Snow Advisory",
                        "feed": "/ready/snow-advisory-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "snow-advisory-caption.txt"),
                        "postedKey": "fph-posted-snow-advisory", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("snow-advisory", "Snow Advisory"))

    # Gina approved Cloud Nine v3 (The Weather Report 03/06, Batch 330) + its 1000x1500 Pinterest pin v3, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "cloud-nine", "title": "Cloud Nine",
                        "feed": "/ready/cloud-nine-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "cloud-nine-caption.txt"),
                        "postedKey": "fph-posted-cloud-nine", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("cloud-nine", "Cloud Nine"))

    # Gina approved Golden Hour v2 (The Weather Report 04/06, Batch 331) + its 1000x1500 Pinterest pin v2, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "golden-hour", "title": "Golden Hour",
                        "feed": "/ready/golden-hour-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "golden-hour-caption.txt"),
                        "postedKey": "fph-posted-golden-hour", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("golden-hour", "Golden Hour"))

    # Gina approved The Sunday Supper v2 (The Moody Kitchen Club 06/06, Batch 321) + its 1000x1500 Pinterest pin v2, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "the-sunday-supper", "title": "The Sunday Supper",
                        "feed": "/ready/the-sunday-supper-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-sunday-supper-caption.txt"),
                        "postedKey": "fph-posted-the-sunday-supper", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-sunday-supper", "The Sunday Supper"))

    # Gina approved The Romantic Girl v3 (The Signature Style Collection 03/06, Batch 324) + its 1000x1500 Pinterest pin v3, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "the-romantic-girl", "title": "The Romantic Girl",
                        "feed": "/ready/the-romantic-girl-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-romantic-girl-caption.txt"),
                        "postedKey": "fph-posted-the-romantic-girl", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-romantic-girl", "The Romantic Girl"))

    # Gina approved The European Kitchen v4 (The Moody Home Collection 04/06, Batch 259) + its 1000x1500 Pinterest pin v4, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "the-european-kitchen", "title": "The European Kitchen",
                        "feed": "/ready/the-european-kitchen-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-european-kitchen-caption.txt"),
                        "postedKey": "fph-posted-the-european-kitchen", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-european-kitchen", "The European Kitchen"))

    # Gina approved Moody Mustard v4 (Moody Lifestyle Edit III 07/09, Batch 253) + its 1000x1500 Pinterest pin v4, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "moody-mustard", "title": "Moody Mustard",
                        "feed": "/ready/moody-mustard-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "moody-mustard-caption.txt"),
                        "postedKey": "fph-posted-moody-mustard", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("moody-mustard", "Moody Mustard"))

    # Gina approved The Boutique Bedroom v4 (The Moody Home Collection 02/06, Batch 257) + its 1000x1500 Pinterest pin v4, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "the-boutique-bedroom", "title": "The Boutique Bedroom",
                        "feed": "/ready/the-boutique-bedroom-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-boutique-bedroom-caption.txt"),
                        "postedKey": "fph-posted-the-boutique-bedroom", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-boutique-bedroom", "The Boutique Bedroom"))

    # Gina approved Silver Lining v4 (standalone Home Meets Style, Batch 246) + its 1000x1500 Pinterest pin v4, Dec 28, 2026.
    unscheduled.append(pinterest_pin("silver-lining", "Silver Lining"))

    # Gina approved The No-Beige Club v4 (Moody Lifestyle Edit 03/03, Batch 249) + its 1000x1500 Pinterest pin v4, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "the-no-beige-club", "title": "The No-Beige Club",
                        "feed": "/ready/the-no-beige-club-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-no-beige-club-caption.txt"),
                        "postedKey": "fph-posted-the-no-beige-club", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-no-beige-club", "The No-Beige Club"))

    # Gina approved Into the Blue v3 (Moody Lifestyle Edit III 08/09, Batch 254) + its 1000x1500 Pinterest pin v3, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "into-the-blue", "title": "Into the Blue",
                        "feed": "/ready/into-the-blue-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "into-the-blue-caption.txt"),
                        "postedKey": "fph-posted-into-the-blue", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("into-the-blue", "Into the Blue"))

    # Gina approved The Dinner Club v3 (The Moody Home Collection 03/06, Batch 258) + its 1000x1500 Pinterest pin v3, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "the-dinner-club", "title": "The Dinner Club",
                        "feed": "/ready/the-dinner-club-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-dinner-club-caption.txt"),
                        "postedKey": "fph-posted-the-dinner-club", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-dinner-club", "The Dinner Club"))

    # Gina approved The Baker's Edit v2 (The Moody Kitchen Club 02/06, Batch 317) + its 1000x1500 Pinterest pin v2, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "the-bakers-edit", "title": "The Baker's Edit",
                        "feed": "/ready/the-bakers-edit-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-bakers-edit-caption.txt"),
                        "postedKey": "fph-posted-the-bakers-edit", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-bakers-edit", "The Baker's Edit"))

    # Gina approved Counter Culture v2 (The Moody Kitchen Club 03/06, Batch 318) + its 1000x1500 Pinterest pin v2, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "counter-culture", "title": "Counter Culture",
                        "feed": "/ready/counter-culture-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "counter-culture-caption.txt"),
                        "postedKey": "fph-posted-counter-culture", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("counter-culture", "Counter Culture"))

    # Gina approved Dirty Laundry v2 (The Expensive-Looking Essentials 02/06, Batch 333) + its 1000x1500 Pinterest pin v2, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "dirty-laundry", "title": "Dirty Laundry",
                        "feed": "/ready/dirty-laundry-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "dirty-laundry-caption.txt"),
                        "postedKey": "fph-posted-dirty-laundry", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("dirty-laundry", "Dirty Laundry"))

    # Gina approved Pretty Paperwork v2 (The Expensive-Looking Essentials 03/06, Batch 334) + its 1000x1500 Pinterest pin v2, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "pretty-paperwork", "title": "Pretty Paperwork",
                        "feed": "/ready/pretty-paperwork-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "pretty-paperwork-caption.txt"),
                        "postedKey": "fph-posted-pretty-paperwork", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("pretty-paperwork", "Pretty Paperwork"))

    # Gina approved The Statement Girl v1 (The Signature Style Collection 05/06, Batch 326) + its 1000x1500 Pinterest pin v1, Dec 28, 2026.
    unscheduled.append({"n": None, "slug": "the-statement-girl", "title": "The Statement Girl",
                        "feed": "/ready/the-statement-girl-post.png", "story": None,
                        "caption": read(ROOT / "scripts" / "the-statement-girl-caption.txt"),
                        "postedKey": "fph-posted-the-statement-girl", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})
    unscheduled.append(pinterest_pin("the-statement-girl", "The Statement Girl"))

    # Gina approved The Warm Color Edit — Rust Velvet Bench Unboxing (Reel v1), Dec 23, 2026.
    unscheduled.append({"n": None, "slug": "the-warm-color-edit", "title": "The Warm Color Edit — Rust Velvet Bench Unboxing Reel",
                        "feed": "/ready/the-warm-color-edit-cover.png", "story": None,
                        "reel": "/ready/the-warm-color-edit-reel.mp4", "poster": "/ready/the-warm-color-edit-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "the-warm-color-edit-reel-caption.txt"),
                        "postedKey": "fph-posted-the-warm-color-edit-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved Pilot Reel #1 — The 5 PM Lighting Rule, Dec 27, 2026.
    unscheduled.append({"n": None, "slug": "5pm-lighting-rule", "title": "The 5 PM Lighting Rule Reel",
                        "feed": "/ready/5pm-lighting-rule-cover.png", "story": None,
                        "reel": "/ready/5pm-lighting-rule-reel.mp4", "poster": "/ready/5pm-lighting-rule-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "5pm-lighting-rule-reel-caption.txt"),
                        "postedKey": "fph-posted-5pm-lighting-rule-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved Reel #2 v2 — The Everyday Tray (Matte Black vase), Dec 27, 2026.
    # Dec 27, 2026: Reel #2 video swapped to the approved v3 reel.mp4 (16.9s). Cover, caption, links and shop page unchanged.

    # Gina approved Chance of Rain v3 Reel (The Weather Report 01/06), Dec 28, 2026. /ready-to-reel only.
    unscheduled.append({"n": None, "slug": "chance-of-rain", "title": "Chance of Rain Reel",
                        "feed": "/ready/chance-of-rain-cover.png", "story": None,
                        "reel": "/ready/chance-of-rain-reel.mp4", "poster": "/ready/chance-of-rain-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "chance-of-rain-reel-caption.txt"),
                        "postedKey": "fph-posted-chance-of-rain-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved Snow Advisory Reel (The Weather Report 02/06), Dec 28, 2026. /ready-to-reel only.
    unscheduled.append({"n": None, "slug": "snow-advisory", "title": "Snow Advisory Reel",
                        "feed": "/ready/snow-advisory-cover.png", "story": None,
                        "reel": "/ready/snow-advisory-reel.mp4", "poster": "/ready/snow-advisory-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "snow-advisory-reel-caption.txt"),
                        "postedKey": "fph-posted-snow-advisory-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved Reel 08 — The Rich Aunt Starter Pack, Dec 30, 2026. /ready-to-reel only.
    unscheduled.append({"n": None, "slug": "the-rich-aunt-starter-pack", "title": "The Rich Aunt Starter Pack Reel",
                        "feed": "/ready/the-rich-aunt-starter-pack-cover.png", "story": None,
                        "reel": "/ready/the-rich-aunt-starter-pack-reel.mp4", "poster": "/ready/the-rich-aunt-starter-pack-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "the-rich-aunt-starter-pack-reel-caption.txt"),
                        "postedKey": "fph-posted-the-rich-aunt-starter-pack-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved Reel 11 — One Room, Three Personalities, Dec 30, 2026. /ready-to-reel only.

    # Gina approved Reel 06 — Things I Make Pretty for Absolutely No Reason, Dec 30, 2026. /ready-to-reel only.

    # Gina approved Reel 01 — The Big Light Is Banned, Dec 30, 2026. /ready-to-reel only.

    # Gina approved A Very Pretty Sunday, Dec 30, 2026. /ready-to-reel only.
    unscheduled.append({"n": None, "slug": "a-very-pretty-sunday", "title": "A Very Pretty Sunday Reel",
                        "feed": "/ready/a-very-pretty-sunday-cover.png", "story": None,
                        "reel": "/ready/a-very-pretty-sunday-reel.mp4", "poster": "/ready/a-very-pretty-sunday-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "a-very-pretty-sunday-reel-caption.txt"),
                        "postedKey": "fph-posted-a-very-pretty-sunday-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved Amazon Finds That Just Make Sense, Dec 30, 2026. /ready-to-reel only.
    unscheduled.append({"n": None, "slug": "amazon-finds-that-just-make-sense", "title": "Amazon Finds That Just Make Sense Reel",
                        "feed": "/ready/amazon-finds-that-just-make-sense-cover.png", "story": None,
                        "reel": "/ready/amazon-finds-that-just-make-sense-reel.mp4", "poster": "/ready/amazon-finds-that-just-make-sense-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "amazon-finds-that-just-make-sense-reel-caption.txt"),
                        "postedKey": "fph-posted-amazon-finds-that-just-make-sense-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved Texture Secret, Jan 1, 2027. /ready-to-reel only.
    unscheduled.append({"n": None, "slug": "texture-secret", "title": "Texture Secret Reel",
                        "feed": "/ready/texture-secret-cover.png", "story": None,
                        "reel": "/ready/texture-secret-reel.mp4", "poster": "/ready/texture-secret-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "texture-secret-reel-caption.txt"),
                        "postedKey": "fph-posted-texture-secret-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved Amazon Knows My Aesthetic (restyled), Jan 2, 2027. /ready-to-reel only.
    unscheduled.append({"n": None, "slug": "amazon-knows-my-aesthetic", "title": "Amazon Knows My Aesthetic Reel",
                        "feed": "/ready/amazon-knows-my-aesthetic-cover.png", "story": None,
                        "reel": "/ready/amazon-knows-my-aesthetic-reel.mp4", "poster": "/ready/amazon-knows-my-aesthetic-cover.png", "kind": "reel",
                        "caption": read(ROOT / "scripts" / "amazon-knows-my-aesthetic-reel-caption.txt"),
                        "postedKey": "fph-posted-amazon-knows-my-aesthetic-reel", "group": "Approved, not scheduled yet",
                        "when": None, "scheduled": False, "section": "Not scheduled yet"})

    # Gina approved Happy New Year 2027 v3 (standalone greeting post, 4:5) + its 1000x1500 Pinterest pin, Dec 26, 2026.
    # No shop page, no product links, no #ad, no prices. Sits at the very top of Not scheduled yet
    # so Gina can grab it for New Year's, matching how Merry Christmas 2026 was placed.
    # hasShopPage False hides the /b/<slug> shop link and the pin Destination URL.
    ny_post = {"n": None, "slug": "happy-new-year-2027", "title": "Happy New Year 2027",
               "feed": "/ready/happy-new-year-2027-post.png", "story": None,
               "caption": read(ROOT / "scripts" / "happy-new-year-2027-caption.txt"),
               "postedKey": "fph-posted-happy-new-year-2027", "group": "Approved, not scheduled yet",
               "notice": "New Year greeting — Instagram feed (no shop page)",
               "hasShopPage": False,
               "when": None, "scheduled": False, "section": "Not scheduled yet"}
    ny_pin = pinterest_pin("happy-new-year-2027", "Happy New Year 2027", has_shop_page=False)
    ny_pin["notice"] = "New Year greeting — Pinterest pin (no shop page)"
    unscheduled.insert(0, ny_pin)
    unscheduled.insert(0, ny_post)

    # Gina's standing rule (Dec 26, 2026): series/collections on /ready stay grouped together and in
    # sequential order (01/N -> N/N), each board's IG post immediately followed by its Pinterest pin.
    # Happy New Year 2027 (IG + pin) stays at the very top. Standalone boards keep their places.
    # The Expensive Details Series 01/06 Hardware Edit and 02/06 Soft Glow Edit are in scheduled slots.
    SERIES_ORDER = [
        "happy-new-year-2027",
        "fall-neutral-decor", "sunday-reset",
        # Standalone Home Meets Style
        "soho-house-girl", "silver-lining",
        "last-minute-small-gifts-reel-01", "little-things-that-make-sense-reel", "the-kitchen-little-luxuries-reel",
        # The Expensive Details Series: 03/06, 04/06, 05/06, 06/06
        "art-of-the-frame", "the-texture-edit", "the-beautifully-set-table", "the-finishing-touch",
        # The Designer Home Edit: 01/06 -> 06/06
        "the-arhaus-edit", "the-rh-edit", "the-cb2-edit", "the-anthropologie-edit", "the-soho-home-edit", "the-ralph-lauren-edit",
        # The Little Upgrades Edit: 01/04 -> 04/04
        "pretty-little-vanity-upgrades", "the-car-essentials-edit", "the-little-goodnight-things", "the-just-in-case-bag",
        # The Moody Lifestyle Edit: Rich Aunt Aesthetic (batch 243), Espresso Martini (Collection II, 04/06) and House of Stripes (Collection II, 05/06),
        # then Coastal After Dark (Home Meets Style, Collection III) and Smells Like Money, then Glossed Over (Collection V) Pinterest pin
        "rich-aunt-aesthetic", "espresso-martini", "house-of-stripes",
        # Moody Lifestyle Edit II: 06/06
        "plum-perfect",
        "coastal-after-dark",
        # Moody Lifestyle Edit: Dirty Martini 01/03, Smells Like Money 02/03, The No-Beige Club 03/03
        "dirty-martini", "smells-like-money", "the-no-beige-club",
        "glossed-over",
        # Moody Lifestyle Edit III: 07/09, 08/09, 09/09
        "moody-mustard", "into-the-blue", "not-your-mothers-floral",
        # The Moody Home Collection: 01/06 -> 06/06
        "the-collected-living-room",
        "the-boutique-bedroom", "the-dinner-club",
        "the-european-kitchen",
        "the-jewel-box-powder-room",
        "the-sunday-reading-room",
        # The Good Life Collection: 01/06
        "the-country-club",
        # The House of Patterns: 01/06 -> 03/06 -> 05/06
        "houndstooth-and-heels",
        "toile-story",
        "wild-things",
        "check-please",
        # The Expensive-Looking Essentials: 01/06 -> 04/06
        "clean-with-class", "dirty-laundry", "pretty-paperwork",
        "behind-closed-doors",
        # The Moody Kitchen Club: 01/06 -> 06/06
        "the-italian-kitchen", "the-bakers-edit", "counter-culture",
        "the-pretty-pantry",
        "the-french-bistro",
        "the-sunday-supper",
        # The Signature Style Collection: 01/06 -> 06/06
        "the-classic-girl",
        "the-heritage-girl",
        "the-romantic-girl",
        "the-modern-minimalist", "the-statement-girl",
        "the-effortless-girl",
        # The Weather Report: 01/06 -> 04/06
        "chance-of-rain", "snow-advisory", "cloud-nine", "golden-hour",
        # The Pretty Passport Collection: 01/03
        "first-class-energy",
        # Pattern Play — The Collection: 01/04 -> 04/04
        "simply-solid", "between-the-lines", "spot-on", "shape-of-things",
        # The Five Senses Collection: 01/05 -> 05/05
        "the-art-of-seeing", "the-art-of-touch", "the-art-of-scent", "the-art-of-sound", "the-art-of-taste",
        # The Pretty Little Corners Collection: 01/06 -> 06/06
        "the-coffee-corner", "the-vanity-corner", "the-reading-corner", "the-entryway-corner", "the-cocktail-corner", "the-bedside-corner",
        # The Five-Star Collection: 01/06 -> 06/06
        "the-suite", "the-lobby", "the-spa", "the-minibar", "the-dressing-room", "turndown-service",
        # The Material Girls: 04/06 (Glossed Over is The Moody Lifestyle Edit, not part of this collection)
        "into-the-woods",
        "the-warm-color-edit",
        "5pm-lighting-rule",
        "the-everyday-tray",
        "the-rich-aunt-starter-pack",
        "one-room-three-personalities",
        "things-i-make-pretty",
        "the-big-light-is-banned",
        "a-very-pretty-sunday",
        "amazon-finds-that-just-make-sense",
        "texture-secret",
        "amazon-knows-my-aesthetic",
    ]
    rank = {slug: i for i, slug in enumerate(SERIES_ORDER)}
    unknown = sorted({c["slug"] for c in unscheduled} - set(rank))
    if unknown:
        problems.append(f"Not scheduled yet cards missing from SERIES_ORDER: {unknown}")
    unscheduled = sorted(unscheduled, key=lambda c: rank.get(c["slug"], len(rank)))

    # Dec 29, 2026 (Gina): every Pinterest pin in The Five Senses Collection and The Five-Star
    # Collection is pinned. Their Pinterest pin cards come off /ready; the Instagram cards, /b/ shop
    # pages and image files stay.
    pinned_pinterest = {
        "the-art-of-seeing", "the-art-of-touch", "the-art-of-scent", "the-art-of-sound", "the-art-of-taste",
        "the-suite", "the-lobby", "the-spa", "the-minibar", "the-dressing-room", "turndown-service",
    }
    unscheduled = [c for c in unscheduled if not (c.get("kind") == "pinterest" and c["slug"] in pinned_pinterest)]

    data = {"sections": out_sections, "posted": posted, "unscheduled": unscheduled}
    type_src = (
        "export type ReadyCard={slug:string;title:string;feed:string|null;story:string|null;"
        "caption:string|null;postedKey?:string;group?:string;notice?:string|null;n?:number|null;when?:string|null;scheduled?:boolean;reel?:string|null;kind?:string|null;poster?:string|null;postCaption?:string|null;formats?:string[]|null;section?:string;day?:string;time?:string;label?:string|null;hasShopPage?:boolean;pin?:{image:string;title:string;description:string;destination:string}|null};\n"
        "export type ReadyDay={day:string;note:string|null;items:ReadyCard[]};\n"
        "export type ReadySection={section:string;days:ReadyDay[]};\n"
        "export type PostedItem={slug:string;title:string;feed:string|null;url:string};\n"
    )
    OUT.write_text(
        "// Generated by scripts/build-ready-schedule.py for the phone Ready to Post page (Gina's schedule, Dec 15, 2026 7:46 PM CT).\n"
        "// Posted checkboxes use postedKey (stable fph-posted-<slug>, plus a suffix for a reel of the same slug).\n"
        + type_src
        + "export const readySchedule:{sections:ReadySection[];posted:PostedItem[];unscheduled:ReadyCard[]}="
        + json.dumps(data, indent=1, ensure_ascii=False)
        + ";\n",
        encoding="utf-8",
    )
    n_conf = sum(len(d["items"]) for d in out_sections[0]["days"])
    n_wait = sum(len(d["items"]) for d in out_sections[1]["days"])
    print(f"confirmed {n_conf}, waiting {n_wait}, posted {len(posted)}, unscheduled {len(unscheduled)}")
    print("unscheduled:", [r["title"] for r in unscheduled])
    print("problems:", problems or "none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
