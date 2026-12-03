---
name: read-references
description: Read every reference the user hands over, closely and completely, before any opinion, plan or design. Every file is fingerprinted, every example inside a file (each tile in a grid screenshot, each mockup on a slide) is cut out and looked at at full size one at a time, and each gets written notes in a ledger. No design work starts while any reference is unread, and a changed file counts as unread again. Use whenever the user sends, attaches, drops or points at references, examples, inspiration, mood boards, "look at these", "make it like this", "here are some I like", and before judging any design against their references.
---

# Read references, closely and completely

**The failure this stops:** someone hands over a batch of examples, only some get opened, only as small previews, and
the work is built from a general impression. They can tell right away, and the work starts over. When someone hands
you references, read every one of them closely.

`<skill>` below means this skill's folder (normally `~/.claude/skills/read-references`).

## The steps (all of them, every time)

1. **Gather every file in one folder.** Attached or pasted images: save them to a references folder in the project
   (for example `references/<topic>/`), and keep it out of git if they're other people's work. A folder the user
   names is read where it is.
2. **Count.** `python3 <skill>/refs.py status <folder>` lists every file and whether it's read. That's N files. None
   may be skipped, and a file that "looks like the others" still gets read.
3. **Open each file whole** and count the separate references inside it. A screenshot of a YouTube grid, a Dribbble
   page or a slide can hold several. Write the count down.
4. **Cut out each reference** when a file holds more than one, at full resolution, into `<folder>/_crops/`. Check the
   file's real pixel size first (`sips -g pixelWidth -g pixelHeight <file>` on macOS, `identify` with ImageMagick):
   the preview you see may be scaled, so convert your boxes to real pixels. Crop with whatever is available
   (`sips -c` on macOS, ImageMagick's `convert -crop`, or Python's Pillow).
5. **Look at every crop at its own size, one at a time.** Not the grid, not a contact sheet: the crop. Zoom in
   further (crop again) on anything you're about to borrow, such as an edge, a glow, a type weight or a texture.
6. **Write the notes** into `<folder>/.refs-ledger.json`, one item per reference, every field at least four words,
   describing what is THERE (colors, sizes as a share of the frame, positions, what touches what), not how it feels.
   `refs.py fields <folder>` prints the fields. The defaults:
   - **Images:** `what` (what it is), `layout` (where things sit, sizes as a share of the frame), `color` (palette,
     brightness, contrast), `light` (direction, glow, shadow), `type` (words, weight, size, color, emphasis),
     `detail` (textures, edges, small touches worth borrowing), `idea` (the one thing it says at a glance).
   - **Other files** (documents, pages, code samples): `what`, `structure`, `voice`, `detail`, `idea`.
   - To use your own fields for a folder, put `"fields": [...]` at the top of its ledger.
   Ledger shape, keyed by each file's MD5 (`refs.py status` prints it next to each unread file):
   ```json
   {"files": {"<md5>": {"name": "grid.png", "read": "2026-01-31", "count": 2,
     "items": [{"label": "left", "box": [0, 0, 640, 360], "what": "...", "layout": "...", "...": "..."}]}}}
   ```
7. **Check:** `python3 <skill>/refs.py check <folder>` must exit cleanly before any design work. Then, when you show
   the user your work, put each piece beside the reference it learned from, so they can judge the match.

## Honest limits

- The check proves every file and every reference has notes in every field. It can't prove the notes are true.
  Step 5 is the real work: a note written from a scaled-down preview is exactly the failure this skill exists to stop.
- References are usually other people's work. Learn from them; don't copy them outright, and keep them out of
  anything you publish.
