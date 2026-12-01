#!/usr/bin/env python3
"""Build data/ready.ts for the phone posting page.

This is the source of truth for /ready now. Do not run scripts/build-ready.py;
that older script listed every shop board and padded fake stories.

Queue 01-19 is FPH - TO SCHEDULE after the Dec 12-14, Nov 29, 2026 (11:34 PM CT) cleanup;
20-28 are the approved color-edit boards that were 37-45; reels 29-33 were 46-50;
still-to-post 34-39 were 51-56 (those 29-39 files may still need to be copied to the Desktop).
boards prepared under /workspace/out/*-desktop/. Coming soon boards were on
Gina's older site and still need posting.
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
    "Thank You for Hosting Gifts (classic)",
    "The High School Guy Edit",
    "The High School Girl Edit (classic)",
    "Movie Night After Dark (arch)",
    "The Off-Duty College Edit (classic)",
    "The Midnight In Brrr Basket (arch)",
    "After Dark Entertaining (arch)",
    "After-Dinner Cozy (arch)",
    "Black Friday Preview (classic)",
    "After-Dinner Cozy (classic)",
    "Black Friday Preview (arch)",
    "The Moody Thanksgiving Table (classic)",
    "The Pie & Dessert Bar (arch)",
    "Friendsgiving Edit (classic)",
    "Hostess Serveware (classic)",
    "The Moody Thanksgiving Table (arch)",
    "The Pie & Dessert Bar (classic)",
    "Friendsgiving Edit (arch)",
    "Hostess Serveware (arch)",
]

NEW = [
    # n, stem, slug, post png, caption txt, story png or None
    (20, "The Cozy Gathering Edit", "cozy-gathering-edit",
     WORKOUT / "cozy-gathering-desktop" / "The Cozy Gathering Edit.png",
     WORKOUT / "cozy-gathering-desktop" / "The Cozy Gathering Edit.txt",
     WORKOUT / "cozy-gathering-desktop" / "the-cozy-gathering-edit-story.png"),
    (21, "The Pink Edit", "the-pink-edit",
     WORKOUT / "pink-edit-desktop" / "60 - The Pink Edit.png",
     WORKOUT / "pink-edit-desktop" / "60 - The Pink Edit.txt",
     WORKOUT / "pink-edit-desktop" / "the-pink-edit-story.png"),
    (22, "The Burgundy Edit", "the-burgundy-edit-gifts",
     WORKOUT / "burgundy-edit-desktop" / "61 - The Burgundy Edit.png",
     WORKOUT / "burgundy-edit-desktop" / "61 - The Burgundy Edit.txt",
     None),
    (23, "The Black Edit", "the-black-edit-gifts",
     WORKOUT / "black-edit-desktop" / "62 - The Black Edit.png",
     WORKOUT / "black-edit-desktop" / "62 - The Black Edit.txt",
     None),
    (24, "The Camel Edit", "the-camel-edit-gifts",
     WORKOUT / "camel-edit-desktop" / "63 - The Camel Edit.png",
     WORKOUT / "camel-edit-desktop" / "63 - The Camel Edit.txt",
     None),
    (25, "The Olive Edit", "the-olive-edit",
     WORKOUT / "olive-edit-desktop" / "64 - The Olive Edit.png",
     WORKOUT / "olive-edit-desktop" / "64 - The Olive Edit.txt",
     None),
    (26, "The Espresso Edit", "the-espresso-edit-gifts",
     WORKOUT / "espresso-edit-desktop" / "65 - The Espresso Edit.png",
     WORKOUT / "espresso-edit-desktop" / "65 - The Espresso Edit.txt",
     None),
    (27, "The Navy Edit", "the-navy-edit",
     WORKOUT / "navy-edit-desktop" / "66 - The Navy Edit.png",
     WORKOUT / "navy-edit-desktop" / "66 - The Navy Edit.txt",
     None),
    (28, "The Plum Edit", "the-plum-edit",
     WORKOUT / "plum-edit-desktop" / "67 - The Plum Edit.png",
     WORKOUT / "plum-edit-desktop" / "67 - The Plum Edit.txt",
     None),
]


REELS = [
    (29, "The Expensive-Looking Bathroom", "the-expensive-looking-bathroom",
     Path("/workspace/out/reels-46-50-desktop/the-expensive-looking-bathroom/caption.txt")),
    (30, "The Off-Duty It Girl", "the-off-duty-it-girl",
     Path("/workspace/out/reels-46-50-desktop/the-off-duty-it-girl/caption.txt")),
    (31, "The Expensive-Looking Kitchen", "the-expensive-looking-kitchen",
     Path("/workspace/out/reels-46-50-desktop/the-expensive-looking-kitchen/caption.txt")),
    (32, "The Cool Mom Starter Pack", "the-cool-mom-starter-pack",
     Path("/workspace/out/reels-46-50-desktop/the-cool-mom-starter-pack/caption.txt")),
    (33, "The Moody Coffee Bar", "the-moody-coffee-bar",
     Path("/workspace/out/reels-46-50-desktop/the-moody-coffee-bar/caption.txt")),
]

STILL_TO_POST = [
    (34, "The Girl Who Loves Her Bed", "the-girl-who-loves-her-bed", "reel",
     Path("/workspace/fph-desktop-queue/boards-51-56/51 The Girl Who Loves Her Bed - caption.txt")),
    (35, "The Soccer Mom Edit", "the-soccer-mom-edit", "post",
     Path("/workspace/fph-desktop-queue/boards-51-56/52 - The Soccer Mom Edit.txt")),
    (36, "The Football Dad Edit", "the-football-dad-edit", "post",
     Path("/workspace/fph-desktop-queue/boards-51-56/53 - The Football Dad Edit.txt")),
    (37, "The Volleyball Mom Edit", "the-volleyball-mom-edit", "post",
     Path("/workspace/fph-desktop-queue/boards-51-56/54 - The Volleyball Mom Edit.txt")),
    (38, "The Soccer Dad Edit", "the-soccer-dad-edit", "post",
     Path("/workspace/fph-desktop-queue/boards-51-56/55 - The Soccer Dad Edit.txt")),
    (39, "The Volleyball Dad Edit", "the-volleyball-dad-edit", "post",
     Path("/workspace/fph-desktop-queue/boards-51-56/56 - The Volleyball Dad Edit.txt")),
    (40, "The Bookish Girl", "the-bookish-girl", "reel",
     Path("/workspace/fph-desktop-queue/bookish-40/40 The Bookish Girl - caption.txt")),
]

COMING_SOON = [
    "bathroom-counter",
    "coffee-bar-edit",
    "cozy-throw-edit",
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
    ("Sun Dec 6, 8:47 AM CT", "Best Sellers, But Make It Moody", "best-sellers-but-make-it-moody",
     "Already on the Nov 24 Dec 6–8 screenshot at this same slot."),
    ("Sun Dec 6, 11:49 AM CT", "The Toasted Marshmallow Edit", "the-toasted-marshmallow-edit",
     "Already on the Nov 24 Dec 6–8 screenshot at this same slot."),
    ("Sun Dec 6, 5:00 PM CT", "The Espresso & Evergreen Brrr Basket", "espresso-and-evergreen-brrr-basket",
     "Classic was already scheduled as Sun Dec 6, third post (Nov 24 screenshot). This is treated as the same booking now showing 5:00 PM, not a second post. The remaining arch was also removed from TO SCHEDULE."),
    ("Mon Dec 7, 8:34 AM CT", "The Teen Car Edit", "the-teen-car-edit",
     "Already logged (Nov 23 as Sun Dec 6 8:34 AM, then Nov 24 as Mon Dec 7 8:34 AM — a move, not a current double-book). Still Mon Dec 7 8:34 AM on this week’s screenshot."),
    ("Mon Dec 7, 11:50 AM CT", "The Citrus & Bergamot Edit", "the-citrus-bergamot-edit",
     "Already on the Nov 24 Dec 6–8 screenshot as Mon Dec 7 11:51 AM. One-minute difference; same slot."),
    ("Mon Dec 7, 6:00 PM CT", "The Cozy Self-Care Gift Guide", "the-cozy-self-care-gift-guide",
     "Already on the Nov 24 Dec 5–8 screenshot 2 as Mon Dec 7, third post. This screenshot gives the clock time as 6:00 PM."),
    ("Tue Dec 8, 8:00 AM CT", "The After Dark Living Room", "the-after-dark-living-room",
     "Already on the Nov 24 Dec 6–8 screenshot at this same slot. Earlier Tue Dec 1 / Sun Dec 6 appearances were treated as moves."),
    ("Tue Dec 8, 11:51 AM CT", "The Dark Bloom Edit", "the-dark-bloom-edit",
     "Already on the Nov 24 Dec 6–8 screenshot at this same slot."),
    ("Tue Dec 8, 6:00 PM CT", "The Gift Closet", "the-gift-closet",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Wed Dec 9, 8:00 AM CT", "Gifts She'll Actually Love", "gifts-shell-actually-love", None),
    ("Wed Dec 9, 11:30 AM CT", "The Winter Room Reset", "the-winter-room-reset", None),
    ("Wed Dec 9, 3:00 PM CT", "The 20-Something Edit", "the-20-something-edit", None),
    ("Wed Dec 9, 7:00 PM CT", "The Top Hits Beauty Edit", "the-top-hits-beauty-edit", None),
    ("Thu Dec 10, 8:00 AM CT", "Gifts for the Girl Who Has Everything", "gifts-for-the-girl-who-has-everything", None),
    ("Thu Dec 10, 11:00 AM CT", "The Ultimate Cozy Girl Christmas", "the-ultimate-cozy-girl-christmas", None),
    ("Thu Dec 10, 3:00 PM CT", "The Room Upgrade Edit", "the-room-upgrade-edit",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Thu Dec 10, 7:00 PM CT", "The Holiday Baking Edit", "the-holiday-baking-edit", None),
    ("Fri Dec 11, 8:00 AM CT", "The Hot Cocoa Night Edit", "the-hot-cocoa-night-edit", None),
    ("Fri Dec 11, 11:00 AM CT", "Shelf After Dark", "shelf-after-dark",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Fri Dec 11, 3:00 PM CT", "The First Apartment Edit", "the-first-apartment-edit",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Sat Dec 12, 8:00 AM CT", "The Sunday Reset", "the-sunday-reset",
     "Classic and arch were both removed from TO SCHEDULE. This is the-sunday-reset, not the older coming-soon sunday-reset board."),
    ("Sat Dec 12, 11:00 AM CT", "The Smells Like Him Edit", "the-smells-like-him-edit", None),
    ("Sat Dec 12, 3:00 PM CT", "The Vanilla Obsession", "the-vanilla-obsession",
     "Only one version was in the TO SCHEDULE queue (no classic/arch in the filename). If a classic or arch variant is found on the Desktop, move it too. Gina noted Dec 12 is now full."),
    ("Sat Dec 12, 7:00 PM CT", "The Game Day Edit", "the-game-day-edit",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Sun Dec 13, 7:00 AM CT", "Moody Just to Be Moody", "moody-just-to-be-moody",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Sun Dec 13, 11:00 AM CT", "Desk After Dark", "desk-after-dark",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Sun Dec 13, 3:00 PM CT", "Bedroom After Dark", "bedroom-after-dark",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Sun Dec 13, 7:00 PM CT", "The Moody Organized Home", "the-moody-organized-home",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Mon Dec 14, 7:00 AM CT", "The Cozy & Moody Brrr Basket", "cozy-and-moody-brrr-basket",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Mon Dec 14, 11:00 AM CT", "The Midnight Self-Care Edit", "the-midnight-self-care-edit",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Mon Dec 14, 3:00 PM CT", "The Dark & Dreamy Library Edit", "the-dark-and-dreamy-library-edit",
     "Classic and arch were both removed from TO SCHEDULE."),
    ("Mon Dec 14, 7:00 PM CT", "Wake Up Moody and Refreshed", "wake-up-moody-and-refreshed",
     "Classic and arch were both removed from TO SCHEDULE."),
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
    assert len(QUEUE) == 19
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
            "group": "TO SCHEDULE (after the Dec 12–14 cleanup)",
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
            "group": "TO SCHEDULE (after the Dec 12–14 cleanup)",
            "when": None,
            "scheduled": False,
            "notice": None,
        })


    # --- Reels still to post (46-50) ---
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
            "group": "Reels still to post (29–33)",
            "when": None,
            "scheduled": False,
            "notice": None,
        })

    # --- Still to post (51-56) ---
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
            "group": "Still to post (34–40)",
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

    # --- Scheduled (Dec 6-14 and already-logged slots) ---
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

    # Type + write
    type_src = (
        "export type ReadyCard={"
        "slug:string;title:string;feed:string|null;story:string|null;"
        "caption:string|null;postedKey?:string;group?:string;"
        "notice?:string|null;n?:number|null;when?:string|null;scheduled?:boolean;reel?:string|null;kind?:string|null};\n"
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
