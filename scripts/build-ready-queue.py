#!/usr/bin/env python3
"""Build data/ready.ts for the phone posting page.

This is the source of truth for /ready now. Do not run scripts/build-ready.py;
that older script listed every shop board and padded fake stories.

Queue 01-58 is the last known FPH - TO SCHEDULE order after the Nov 24, 2026
(America/Chicago) screenshot cleanups (58 boards). 59-67 are the new approved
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
QUEUE_58 = [
    "The Gift Closet (arch)",
    "Gifts She'll Actually Love",
    "The Winter Room Reset",
    "The Gift Closet (classic)",
    "The 20-Something Edit",
    "The Top Hits Beauty Edit",
    "Gifts for the Girl Who Has Everything",
    "Thank You for Hosting Gifts (classic)",
    "The Ultimate Cozy Girl Christmas",
    "The Room Upgrade Edit (classic)",
    "The Holiday Baking Edit",
    "The Hot Cocoa Night Edit",
    "Shelf After Dark (arch)",
    "The First Apartment Edit (classic)",
    "The High School Guy Edit",
    "The Game Day Edit (classic)",
    "The High School Girl Edit (classic)",
    "The Espresso & Evergreen Brrr Basket (arch)",
    "The Sunday Reset (classic)",
    "Movie Night After Dark (arch)",
    "The Room Upgrade Edit (arch)",
    "The Off-Duty College Edit (classic)",
    "Shelf After Dark (classic)",
    "The First Apartment Edit (arch)",
    "The Midnight In Brrr Basket (arch)",
    "The Game Day Edit (arch)",
    "The Smells Like Him Edit",
    "The Vanilla Obsession",
    "The Sunday Reset (arch)",
    "Moody Just to Be Moody (arch)",
    "Desk After Dark (classic)",
    "After Dark Entertaining (arch)",
    "Bedroom After Dark (arch)",
    "The Moody Organized Home (classic)",
    "The Cozy & Moody Brrr Basket (arch)",
    "The Midnight Self-Care Edit (arch)",
    "The Dark & Dreamy Library Edit (arch)",
    "Wake Up Moody and Refreshed (classic)",
    "After-Dinner Cozy (arch)",
    "Moody Just to Be Moody (classic)",
    "Desk After Dark (arch)",
    "Black Friday Preview (classic)",
    "Bedroom After Dark (classic)",
    "The Moody Organized Home (arch)",
    "The Cozy & Moody Brrr Basket (classic)",
    "The Midnight Self-Care Edit (classic)",
    "The Dark & Dreamy Library Edit (classic)",
    "After-Dinner Cozy (classic)",
    "Wake Up Moody and Refreshed (arch)",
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

NEW_66 = [
    # n, stem, slug, post png, caption txt, story png or None
    (59, "The Cozy Gathering Edit", "cozy-gathering-edit",
     WORKOUT / "cozy-gathering-desktop" / "The Cozy Gathering Edit.png",
     WORKOUT / "cozy-gathering-desktop" / "The Cozy Gathering Edit.txt",
     WORKOUT / "cozy-gathering-desktop" / "the-cozy-gathering-edit-story.png"),
    (60, "The Pink Edit", "the-pink-edit",
     WORKOUT / "pink-edit-desktop" / "60 - The Pink Edit.png",
     WORKOUT / "pink-edit-desktop" / "60 - The Pink Edit.txt",
     WORKOUT / "pink-edit-desktop" / "the-pink-edit-story.png"),
    (61, "The Burgundy Edit", "the-burgundy-edit-gifts",
     WORKOUT / "burgundy-edit-desktop" / "61 - The Burgundy Edit.png",
     WORKOUT / "burgundy-edit-desktop" / "61 - The Burgundy Edit.txt",
     None),
    (62, "The Black Edit", "the-black-edit-gifts",
     WORKOUT / "black-edit-desktop" / "62 - The Black Edit.png",
     WORKOUT / "black-edit-desktop" / "62 - The Black Edit.txt",
     None),
    (63, "The Camel Edit", "the-camel-edit-gifts",
     WORKOUT / "camel-edit-desktop" / "63 - The Camel Edit.png",
     WORKOUT / "camel-edit-desktop" / "63 - The Camel Edit.txt",
     None),
    (64, "The Olive Edit", "the-olive-edit",
     WORKOUT / "olive-edit-desktop" / "64 - The Olive Edit.png",
     WORKOUT / "olive-edit-desktop" / "64 - The Olive Edit.txt",
     None),
    (65, "The Espresso Edit", "the-espresso-edit-gifts",
     WORKOUT / "espresso-edit-desktop" / "65 - The Espresso Edit.png",
     WORKOUT / "espresso-edit-desktop" / "65 - The Espresso Edit.txt",
     None),
    (66, "The Navy Edit", "the-navy-edit",
     WORKOUT / "navy-edit-desktop" / "66 - The Navy Edit.png",
     WORKOUT / "navy-edit-desktop" / "66 - The Navy Edit.txt",
     None),
    (67, "The Plum Edit", "the-plum-edit",
     WORKOUT / "plum-edit-desktop" / "67 - The Plum Edit.png",
     WORKOUT / "plum-edit-desktop" / "67 - The Plum Edit.txt",
     None),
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
    assert len(QUEUE_58) == 58
    for i, stem in enumerate(QUEUE_58, 1):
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
            "group": "TO SCHEDULE (last known folder after the Nov 24, 2026 screenshots)",
            "notice": notice,
        })

    # --- 59-66 ---
    for n, stem, slug, png, txt, story_src in NEW_66:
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
            "group": "New approved boards (59–67)",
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
        })
        flags.append(f"Coming soon {slug}: caption is shop product list only (no Gina intro/hashtags on file)")

    # Type + write
    type_src = (
        "export type ReadyCard={"
        "slug:string;title:string;feed:string|null;story:string|null;"
        "caption:string|null;postedKey?:string;group?:string;"
        "notice?:string|null;n?:number|null};\n"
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
