#!/usr/bin/env python3
"""Remove Bifrost WebUI sales surfaces.

Four edits. Each anchor must resolve exactly once. Any other result exits
non-zero, which stops the build.
"""

import io
import os
import sys

UI = os.environ.get("BIFROST_UI_DIR", "ui")
CONTACT = os.path.join(UI, "app", "_fallbacks", "enterprise", "components", "views", "contactUsView.tsx")
SIDEBAR = os.path.join(UI, "components", "sidebar.tsx")

problems = []


def load(path):
    raw = io.open(path, "rb").read().decode("utf-8")
    crlf = "\r\n" in raw
    lines = raw.replace("\r\n", "\n").split("\n")
    return lines, crlf


def save(path, lines, crlf):
    text = "\n".join(lines)
    if crlf:
        text = text.replace("\n", "\r\n")
    io.open(path, "wb").write(text.encode("utf-8"))


def find_unique(lines, needle, label):
    hits = [i for i, line in enumerate(lines) if needle in line]
    if len(hits) != 1:
        problems.append("%s: %r matched %d lines, expected 1" % (label, needle, len(hits)))
        return None
    return hits[0]

def brace_end(lines, start):
    """Return index of the line that closes the block opened on line start."""
    depth = 0
    opened = False
    for i in range(start, len(lines)):
        for ch in lines[i]:
            if ch == "{":
                depth += 1
                opened = True
            elif ch == "}":
                depth -= 1
                if opened and depth == 0:
                    return i
    return None

# Edit 1: drop the book-a-demo button in contactUsView.tsx
lines, crlf = load(CONTACT)
hit = find_unique(lines, "bfd_ent", "edit1")
if hit is not None:
    start = None
    for i in range(hit, -1, -1):
        if "<Button" in lines[i]:
            start = i
            break
    end = None
    if start is not None:
        for i in range(hit, len(lines)):
            if "</Button>" in lines[i]:
                end = i
                break
    if start is None or end is None:
        problems.append("edit1: could not bound the Button block")
    else:
        del lines[start:end + 1]
        save(CONTACT, lines, crlf)
        print("edit1: removed book-a-demo button (lines %d-%d)" % (start + 1, end + 1))

# Edit 2: drop the production-setup promo card in sidebar.tsx
lines, crlf = load(SIDEBAR)
hit = find_unique(lines, "if (!IS_ENTERPRISE && mounted && !isProductionSetupDismissed)", "edit2")
if hit is not None:
    end = brace_end(lines, hit)
    if end is None:
        problems.append("edit2: could not find the closing brace of the promo card")
    else:
        del lines[hit:end + 1]
        save(SIDEBAR, lines, crlf)
        print("edit2: removed promo card (lines %d-%d)" % (hit + 1, end + 1))

# Edit 3: hide enterprise-only top-level nav items
lines, crlf = load(SIDEBAR)
hit = find_unique(lines, "const hadSubItems = !!item.subItems?.length;", "edit3")
if hit is not None:
    map_line = hit - 1
    if ".map((item) => {" not in lines[map_line]:
        problems.append("edit3: line before hadSubItems is not the nav map opener")
    else:
        indent = lines[hit][:len(lines[hit]) - len(lines[hit].lstrip(" \t"))]
        guard = indent + "if (!IS_ENTERPRISE && item.enterpriseOnly) return null;"
        lines.insert(hit, guard)
        save(SIDEBAR, lines, crlf)
        print("edit3: inserted enterpriseOnly guard at line %d" % (hit + 1))

# Edit 4: hide enterprise-only subitems
lines, crlf = load(SIDEBAR)
hit = find_unique(lines, "sub.hasAccess !== false", "edit4")
if hit is not None:
    lines[hit] = lines[hit].replace("filter((sub) => ", "filter((sub) => (IS_ENTERPRISE || !sub.enterpriseOnly) && ", 1)
    save(SIDEBAR, lines, crlf)
    print("edit4: gated subitems on enterpriseOnly at line %d" % (hit + 1))

if problems:
    for item in problems:
        print("ANCHOR MISMATCH: " + item, file=sys.stderr)
    raise SystemExit(1)

print("all four edits applied")
