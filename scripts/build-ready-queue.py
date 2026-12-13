#!/usr/bin/env python3
"""Build data/ready.ts for the phone posting page.

This is the source of truth for /ready now. Do not run scripts/build-ready.py;
that older script listed every shop board and padded fake stories.

Queue 01-08 is FPH - TO SCHEDULE after Gina's December 6, 2026, 8:07 PM CT
Muse scheduling screenshots (card t204ua0), plus One More Chapter, which
Gina approved at 11:26 PM CT Dec 6, plus The Monday Reset (Intake 193, v7),
which Gina approved with "V7 approved" at 5:28 AM CT Dec 8. 01-02 remain the Entry Bench and
Christmas Mantel reels. 03-06 are CB2, Ralph Lauren, Zara Home, and Soho
Home Vibes. 07 is One More Chapter (Snowed In 01/04, v1). Cozy Reading
Nook, Winter Entryway, West Elm Vibes, and Pottery Barn Vibes stay off
/ready; their /b/ pages stay live. CB2 stays on /ready until confirmed.
Coming soon is unchanged (including sunday-reset, the laundry/pantry
board, which is not the-sunday-reset scheduled Dec 12).
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path("/workspace/fph-shop-next")
OUT_READY = ROOT / "public" / "ready"
GINA = Path("/workspace/gina-plans")
WORKOUT = Path("/workspace/out")
SITE = "https://fph-shop-next.vercel.app"

# Last known TO SCHEDULE stems after Dec 5-8 screenshot 2 cleanup (Nov 24).
QUEUE = [
]

NEW = [
    # n, stem, slug, post png, caption txt, story png or None
]


REELS = [
]

STILL_TO_POST = [
    # 01 Entry Bench and 02 Christmas Mantel reels removed from /ready per Gina, Dec 13, 2026 2:07 PM CT ("Remove the reels on the /ready page.").
    (3, "CB2 Vibes, Amazon Prices", "cb2-after-dark", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/03 - CB2 Vibes, Amazon Prices.txt")),
    (4, "Ralph Lauren Vibes, Amazon Prices", "ralph-lauren-library", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/04 - Ralph Lauren Vibes, Amazon Prices.txt")),
    (5, "Zara Home Vibes, Amazon Prices", "zara-home-kitchen", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/05 - Zara Home Vibes, Amazon Prices.txt")),
    (6, "Soho Home Vibes, Amazon Prices", "soho-home-at-home", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/06 - Soho Home Vibes, Amazon Prices.txt")),
    (7, "One More Chapter", "one-more-chapter", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/07 - One More Chapter.txt")),
    (8, "The Monday Reset", "the-monday-reset", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/08 - The Monday Reset.txt")),
    (9, "A Little Me Time", "a-little-me-time", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/09 - A Little Me Time.txt")),
    (10, "Midweek Mood", "midweek-mood", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/10 - Midweek Mood.txt")),
    (11, "Almost the Weekend", "almost-the-weekend", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/11 - Almost the Weekend.txt")),
    (12, "Friday, Clocked Out", "friday-clocked-out", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/12 - Friday, Clocked Out.txt")),
    (13, "The Long Soak", "the-long-soak", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/13 - The Long Soak.txt")),
    (14, "For Him: The Good Stuff", "for-him-the-good-stuff", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/14 - For Him - The Good Stuff.txt")),
    (15, "Anthropologie But Moody", "anthropologie-but-moody", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/15 - Anthropologie But Moody.txt")),
    (16, "College Age: The Campus Upgrade", "college-age-the-campus-upgrade", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/16 - College Age - The Campus Upgrade.txt")),
    (17, "Teen Boy: The Desk-to-Gym Edit", "teen-boy-the-desk-to-gym-edit", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/17 - Teen Boy - The Desk-to-Gym Edit.txt")),
    (19, "Dressed to Prowl", "dressed-to-prowl", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/19 - Dressed to Prowl.txt")),
    (20, "McGee & Co. Vibes, Amazon Prices", "mcgee-and-co-vibes", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/20 - McGee & Co. Vibes, Amazon Prices.txt")),
    (21, "Wildest Wishes", "wildest-wishes", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/21 - Wildest Wishes.txt")),
    (22, "Naturally Wild", "naturally-wild", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/22 - Naturally Wild.txt")),
    (24, "The Collected Home", "the-collected-home", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/24 - The Collected Home.txt")),
    (25, "The Candle Glow Edit", "candle-glow-edit", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/25 - The Candle Glow Edit.txt")),
    (26, "Gift Guide for the Decor Lover", "gift-guide-decor-lover", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/26 - Gift Guide for the Decor Lover.txt")),
    (27, "The Aritzia Look", "the-aritzia-look", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/27 - The Aritzia Look.txt")),
    (28, "Kitchen Glow-Up", "kitchen-glow-up", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/28 - Kitchen Glow-Up.txt")),
    (29, "Meet Me at the Bar", "meet-me-at-the-bar", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/29 - Meet Me at the Bar.txt")),
    (30, "Chocolate & Cherry", "chocolate-cherry", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/30 - Chocolate & Cherry.txt")),
    (31, "The Dark Feminine Life", "dark-feminine-life", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/31 - The Dark Feminine Life.txt")),
    (32, "The Varley Look for Less", "the-varley-look-for-less", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/32 - The Varley Look for Less.txt")),
    (33, "Ralph Lauren Vibes, Amazon Prices (batch 239)", "ralph-lauren-vibes-239", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/33 - Ralph Lauren Vibes, Amazon Prices (batch 239).txt")),
    (34, "The Lodge Life", "the-lodge-life", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/34 - The Lodge Life.txt")),
    (35, "It's in the Bag", "its-in-the-bag", "post",
     Path("/workspace/fph-desktop-queue/still-to-post-captions/35 - It's in the Bag.txt")),
]

COMING_SOON = [
    "bathroom-counter",
    "coffee-bar-edit",
    "elevated-kitchen-edit",
    "fall-neutral-decor",
    "housewarming-gifts-that-look-expensive",
    "light-oak-and-ivory-edit",
    "luxury-guest-room",
    "matte-black-kitchen-edit",
    "mug-shelf-edit",
    "neutral-hosting",
    "organic-office",
    "sunday-reset",  # pantry/laundry; not the-sunday-reset
]

# Chronological Dec 6–14 scheduled posts (plus already-logged slots).
# One card per board; both classic/arch were removed from the queue where they existed.
SCHEDULED = [
    # Intentionally empty: Gina's Nov 30 full schedule is not listed on /ready.
    # /ready shows only boards still to post.
]

# Manual stem-base -> slug when title doesn't match boards.ts exactly
SLUG_OVERRIDES = {
    "Gifts She'll Actually Love": "gifts-shell-actually-love",
    "The Cozy & Moody Brrr Basket": "cozy-and-moody-brrr-basket",
    "The Espresso & Evergreen Brrr Basket": "espresso-and-evergreen-brrr-basket",
    "The Midnight In Brrr Basket": "midnight-in-brrr-basket",
}


def load_boards():
    t = (ROOT / "data" / "boards.ts").read_text()
    boards = json.loads(re.search(r"export const boards:Board\[\]=(\[.*\]);\s*$", t, re.S).group(1))
    return {b["slug"]: b for b in boards}, {b["title"].lower(): b["slug"] for b in boards}


def stem_base(stem: str) -> str:
    return re.sub(r" \((classic|arch)\)$", "", stem, flags=re.I)


def version_of(stem: str) -> str | None:
    m = re.search(r" \((classic|arch)\)$", stem, flags=re.I)
    return m.group(1).lower() if m else None


def slug_for(stem: str, by_title: dict[str, str]) -> str:
    base = stem_base(stem)
    if base in SLUG_OVERRIDES:
        return SLUG_OVERRIDES[base]
    sl = by_title.get(base.lower())
    if sl:
        return sl
    raise SystemExit(f"no slug for stem {stem!r} (base {base!r})")


def load_old_ready():
    t = (ROOT / "data" / "ready.ts").read_text()
    m = re.search(r"export const ready:ReadyCard\[\]\s*=\s*(\[.*\]);?\s*$", t, re.S)
    if not m:
        return {}
    try:
        rows = json.loads(m.group(1))
    except json.JSONDecodeError:
        return {}
    return {r["slug"]: r for r in rows}


def read_caption(path: Path) -> str | None:
    if path and path.exists():
        return path.read_text(encoding="utf-8").replace("\r\n", "\n").strip() + "\n"
    return None


def harvest_captions() -> dict[str, str]:
    """Best available posting captions for older queue boards, keyed by stem then slug."""
    caps: dict[str, str] = {}
    # intake desktop txts named after stems
    for folder in [
        WORKOUT / "intake50-desktop",
        WORKOUT / "intake48-49-desktop",
        WORKOUT / "intake4647-desktop",
        WORKOUT / "intake45-desktop",
        WORKOUT / "to-schedule-nov17",
        WORKOUT / "to-schedule-nov16",
    ]:
        if not folder.exists():
            continue
        for p in list(folder.rglob("*.txt")):
            if p.name.startswith("ALL-") or "bak" in p.name.lower():
                continue
            stem = p.stem
            caps.setdefault(stem, p.read_text(encoding="utf-8").replace("\r\n", "\n").strip() + "\n")
    return caps


def factual_caption(board: dict) -> str:
    lines = [
        board["title"],
        f"Shop this board: {SITE}/b/{board['slug']}",
        "",
    ]
    for i, it in enumerate(board["items"], 1):
        lines.append(f"{i}. {it['name']}")
    amazon = any("amazon.com" in it["url"] for it in board["items"])
    lines.append("")
    if amazon:
        lines.append("#ad | As an Amazon Associate I earn from qualifying purchases.")
    return "\n".join(lines).rstrip() + "\n"


def copy_asset(src: Path, dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return "/" + str(dest.relative_to(ROOT / "public"))


def public_exists(rel: str) -> bool:
    return (ROOT / "public" / rel.lstrip("/")).exists()


def main() -> int:
    boards, by_title = load_boards()
    old_ready = load_old_ready()
    harvested = harvest_captions()
    OUT_READY.mkdir(parents=True, exist_ok=True)

    rows = []
    seen_slug_count: dict[str, int] = {}
    flags = []

    def posted_key(slug: str, ver: str | None) -> str:
        n = seen_slug_count.get(slug, 0)
        seen_slug_count[slug] = n + 1
        if n == 0:
            return f"fph-posted-{slug}"
        suffix = ver or f"v{n+1}"
        return f"fph-posted-{slug}-{suffix}"

    # --- 01-58 ---
    assert len(QUEUE) == 0
    for i, stem in enumerate(QUEUE, 1):
        slug = slug_for(stem, by_title)
        if slug not in boards:
            raise SystemExit(f"queue slug missing from boards.ts: {slug}")
        ver = version_of(stem)
        feed = f"/boards/{slug}.png"
        if not public_exists(feed):
            feed = None
            flags.append(f"{i:02d} {stem}: missing post image")
        story = f"/stories/{slug}.png" if public_exists(f"/stories/{slug}.png") else None
        cap = harvested.get(stem) or harvested.get(stem_base(stem))
        if not cap and slug in old_ready and old_ready[slug].get("caption"):
            cap = old_ready[slug]["caption"]
            if not cap.endswith("\n"):
                cap += "\n"
        notice = None
        if not cap:
            cap = factual_caption(boards[slug])
            notice = "No saved posting caption was on the box; this is the shop product list only."
            flags.append(f"{i:02d} {stem}: caption fallback (shop product list)")
        rows.append({
            "n": i,
            "slug": slug,
            "title": f"{i:02d} - {stem}",
            "feed": feed,
            "story": story,
            "caption": cap,
            "postedKey": posted_key(slug, ver),
            "group": "Still to post",
            "when": None,
            "scheduled": False,
            "notice": notice,
        })

    # --- 59-66 ---
    for n, stem, slug, png, txt, story_src in NEW:
        if slug not in boards:
            raise SystemExit(f"new board missing from boards.ts: {slug}")
        if not png.exists():
            raise SystemExit(f"missing post image {png}")
        dest = OUT_READY / f"{slug}-post.png"
        feed = copy_asset(png, dest)
        story = None
        if story_src:
            if not story_src.exists():
                raise SystemExit(f"missing story {story_src}")
            story = copy_asset(story_src, OUT_READY / f"{slug}-story.png")
        cap = read_caption(txt)
        if not cap:
            raise SystemExit(f"missing caption {txt}")
        rows.append({
            "n": n,
            "slug": slug,
            "title": f"{n:02d} - {stem}",
            "feed": feed,
            "story": story,
            "caption": cap,
            "postedKey": posted_key(slug, None),
            "group": "Still to post",
            "when": None,
            "scheduled": False,
            "notice": None,
        })


    # --- Reels (none currently; scheduled reels were removed from /ready) ---
    for n, stem, slug, cap_path in REELS:
        if slug not in boards:
            raise SystemExit(f"reel slug missing from boards.ts: {slug}")
        cover_pub = f"/ready/{slug}-cover.png"
        reel_pub = f"/ready/{slug}-reel.mp4"
        feed = cover_pub if public_exists(cover_pub) else (boards[slug]["image"] if public_exists(boards[slug]["image"]) else None)
        reel = reel_pub if public_exists(reel_pub) else None
        cap = read_caption(cap_path)
        if not cap:
            raise SystemExit(f"missing reel caption {cap_path}")
        rows.append({
            "n": n,
            "slug": slug,
            "title": f"{n:02d} - {stem} (REEL)",
            "feed": feed,
            "story": None,
            "reel": reel,
            "kind": "reel",
            "caption": cap,
            "postedKey": posted_key(slug, None),
            "group": "Still to post",
            "when": None,
            "scheduled": False,
            "notice": None,
        })

    # --- Still to post (20-26 reels and sports) ---
    for n, stem, slug, kind, cap_path in STILL_TO_POST:
        if slug not in boards:
            raise SystemExit(f"still-to-post slug missing from boards.ts: {slug}")
        cap = read_caption(cap_path)
        if not cap:
            raise SystemExit(f"missing still-to-post caption {cap_path}")
        if kind == "reel":
            cover_pub = f"/ready/{slug}-cover.png"
            reel_pub = f"/ready/{slug}-reel.mp4"
            feed = cover_pub if public_exists(cover_pub) else (boards[slug]["image"] if public_exists(boards[slug]["image"]) else None)
            reel = reel_pub if public_exists(reel_pub) else None
            title = f"{n:02d} - {stem} (REEL)"
        else:
            post_pub = f"/ready/{slug}-post.png"
            feed = post_pub if public_exists(post_pub) else (boards[slug]["image"] if public_exists(boards[slug]["image"]) else None)
            reel = None
            title = f"{n:02d} - {stem} (POST)"
        rows.append({
            "n": n,
            "slug": slug,
            "title": title,
            "feed": feed,
            "story": None,
            "reel": reel,
            "kind": kind,
            "caption": cap,
            "postedKey": posted_key(slug, None),
            "group": "Still to post",
            "when": None,
            "scheduled": False,
            "notice": None,
        })

    # --- Coming soon ---

    for slug in COMING_SOON:
        if slug not in boards:
            raise SystemExit(f"coming soon missing from boards.ts: {slug}")
        b = boards[slug]
        feed = b["image"] if public_exists(b["image"]) else None
        if not feed:
            flags.append(f"Coming soon {slug}: missing image")
        cap = factual_caption(b)
        rows.append({
            "n": None,
            "slug": slug,
            "title": b["title"],
            "feed": feed,
            "story": None,
            "caption": cap,
            "postedKey": posted_key(slug, None),
            "group": "Approved on the older site as Coming soon (not in TO SCHEDULE yet)",
            "notice": "No original posting caption was on file. This is the shop title, link, and product list only — add Gina’s intro and hashtags before posting if she wants them.",
            "when": None,
            "scheduled": False,
        })
        flags.append(f"Coming soon {slug}: caption is shop product list only (no Gina intro/hashtags on file)")

    # --- Scheduled (omitted from /ready; only still-to-post boards are listed) ---
    for when, title, slug, note in SCHEDULED:
        if slug not in boards:
            raise SystemExit(f"scheduled slug missing from boards.ts: {slug}")
        b = boards[slug]
        feed = b["image"] if public_exists(b["image"]) else (f"/boards/{slug}.png" if public_exists(f"/boards/{slug}.png") else None)
        cap = harvested.get(title) or (old_ready[slug]["caption"] if slug in old_ready and old_ready[slug].get("caption") else factual_caption(b))
        if cap and not cap.endswith("\n"):
            cap += "\n"
        notice = note
        rows.append({
            "n": None,
            "slug": slug,
            "title": title,
            "feed": feed,
            "story": None,
            "caption": cap,
            "postedKey": f"fph-scheduled-{slug}",
            "group": "Scheduled (Dec 6–14, all times America/Chicago)",
            "notice": notice,
            "when": when,
            "scheduled": True,
        })

    # --- Reels removed from /ready per Gina, Dec 13, 2026 2:07 PM CT ---
    # #11 Almost the Weekend stays as its static post card only (no reel video, cover or reel caption).
    # Any reel that slips in from another section is dropped, or reduced to its static post if it has one.
    kept = []
    for r in rows:
        if r.get("reel") or r.get("kind") == "reel" or "(REEL" in (r.get("title") or ""):
            if r.get("postCaption"):
                r["caption"] = r.pop("postCaption")
                r["reel"] = None
                r["kind"] = "post"
                r.pop("poster", None)
                r.pop("formats", None)
                r["title"] = (r.get("title") or "").replace("(POST + REEL)", "(POST)")
                kept.append(r)
            continue
        kept.append(r)
    rows[:] = kept

    # --- Week of reels, Days 1 to 7 (approved by Gina Dec 13, 2026: "Approved" 2:10 PM CT, then 2:12 PM CT
    # "as long as it's all good and it doesn't break any rules let's send it to Bob and have him put it on the ready to post page") ---
    # Added after the reel-removal filter above so the older removed reels stay off /ready.
    WEEK_REELS = [
        (1, "The Candle Glow Edit", "candle-glow-edit-234", "candle-glow-edit"),
        (2, "The Collected Home", "the-collected-home-177", "the-collected-home"),
        (3, "Wild at Home", "wild-at-home-222", "wild-at-home"),
        (4, "Wildest Wishes", "wildest-wishes-225", "wildest-wishes"),
        (5, "Dressed to Prowl", "dressed-to-prowl-224", "dressed-to-prowl"),
        (6, "McGee & Co. Vibes, Amazon Prices", "mcgee-vibes-console-183", "mcgee-and-co-vibes"),
        (7, "The Latte Girl Wishlist", "latte-girl-wishlist-212", "latte-girl-wishlist"),
    ]
    WEEK_DIR = Path("/workspace/fph-desktop-queue/reels-week-dec14")
    reel_rows = []
    for day, stem, src, slug in WEEK_REELS:
        if slug not in boards:
            raise SystemExit(f"week reel slug missing from boards.ts: {slug}")
        cover = copy_asset(WEEK_DIR / f"Day {day} - {stem}" / f"Day {day} - {stem} - cover.png", OUT_READY / f"{src}-week-reel-cover.png")
        video = copy_asset(WEEK_DIR / f"Day {day} - {stem}" / f"Day {day} - {stem} - reel.mp4", OUT_READY / f"{src}-week-reel.mp4")
        cap = read_caption(WEEK_DIR / f"Day {day} - {stem}" / f"Day {day} - {stem} - caption.txt")
        if not cap:
            raise SystemExit(f"missing week reel caption for day {day}")
        if f"{SITE}/b/{slug}" not in cap:
            raise SystemExit(f"week reel caption day {day} lacks /b/{slug}")
        reel_rows.append({
            "n": day,
            "slug": slug,
            "title": f"Day {day} - {stem} (REEL)",
            "feed": cover,
            "story": None,
            "reel": video,
            "kind": "reel",
            "caption": cap,
            "postedKey": f"fph-posted-{slug}-week-reel-day{day}",
            "group": "Week of reels, Days 1 to 7",
            "when": None,
            "scheduled": False,
            "notice": "Recheck prices before posting (boards post in January; prices are from Dec 12).",
            "poster": cover,
        })
    idx = next((i for i, r in enumerate(rows) if r.get("group") != "Still to post"), len(rows))
    rows[idx:idx] = reel_rows

    # Type + write
    type_src = (
        "export type ReadyCard={"
        "slug:string;title:string;feed:string|null;story:string|null;"
        "caption:string|null;postedKey?:string;group?:string;"
        "notice?:string|null;n?:number|null;when?:string|null;scheduled?:boolean;reel?:string|null;kind?:string|null;poster?:string|null;postCaption?:string|null;formats?:string[]|null};\n"
    )
    # drop Nones that we want as null in JSON; keep fields
    (ROOT / "data" / "ready.ts").write_text(
        "// Generated by scripts/build-ready-queue.py for the phone Ready to Post page.\n"
        "// Posted checkboxes use postedKey (stable fph-posted-<slug>, plus a suffix for a second version of the same slug).\n"
        + type_src
        + "export const ready:ReadyCard[]="
        + json.dumps(rows, indent=1, ensure_ascii=False)
        + ";\n",
        encoding="utf-8",
    )
    print(f"wrote {len(rows)} ready cards")
    print("by group:")
    from collections import Counter
    print(Counter(r["group"] for r in rows))
    print("flags:")
    for f in flags:
        print(" -", f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
