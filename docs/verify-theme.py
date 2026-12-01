#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Structural gate for the Miku Pixel Edition of Art Book Next.  Usage:

    python docs/verify-theme.py

Checks, without any third-party package:
  1. every *.xml under the theme parses (strict XML; theme.xml needs the
     lenient fallback because upstream ships a bare "&&" on line 49),
  2. every relative path / font path referenced by an XML file exists,
  3. all <variables> blocks in colors.xml define the identical variable set,
  4. every ifSubset="subset:value" reference is declared in theme.xml,
  5. fonts.xml exposes the same four font variables in every font set.
Exits non-zero on any failure.  Run from the repository root or anywhere else.
"""
import io
import json
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOLLAR, LBRACE = chr(36), chr(123)
VAR_RE = re.compile(re.escape(DOLLAR + LBRACE) + r"[^}]+" + re.escape("}"))
AMP_RE = re.compile(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)")
EXPECTED_FONT_VARS = ["fontBold", "fontLight", "fontLogo", "fontRegular"]


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def load(p):
    raw = io.open(p, encoding="utf-8").read()
    try:
        return ET.fromstring(raw)
    except ET.ParseError:
        return ET.fromstring(AMP_RE.sub("&amp;", raw))


def png_size(p):
    with open(p, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def main():
    failures = []
    xmls = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", ".agent-teams")]
        for name in filenames:
            if name.lower().endswith(".xml"):
                xmls.append(os.path.join(dirpath, name))
    xmls.sort()

    strict_failed, lenient_failed = [], []
    for p in xmls:
        try:
            ET.parse(p)
        except ET.ParseError as exc:
            strict_failed.append((rel(p), str(exc)))
            try:
                load(p)
            except ET.ParseError as exc2:
                lenient_failed.append((rel(p), str(exc2)))
    if lenient_failed:
        failures.append("unparseable XML: %s" % lenient_failed)

    refs = 0
    missing = []
    for p in xmls:
        try:
            root = load(p)
        except ET.ParseError:
            continue
        base = os.path.dirname(p)
        for el in root.iter():
            vals = []
            if el.text and el.text.strip():
                vals.append(("text", el.text.strip()))
            vals.extend((k, v.strip()) for k, v in el.attrib.items())
            for kind, value in vals:
                if not value or VAR_RE.search(value) or " " in value or "://" in value:
                    continue
                if value.startswith(("~", "/userdata", "/roms", "{", "<")):
                    continue
                low = value.lower()
                if not (value.startswith(("./", "../")) or low.endswith(
                        (".png", ".jpg", ".jpeg", ".svg", ".ttf", ".otf", ".wav", ".ogg", ".xml"))):
                    continue
                refs += 1
                target = os.path.normpath(os.path.join(base, value))
                if not os.path.exists(target):
                    missing.append((rel(p), el.tag, kind, value))
    if missing:
        failures.append("missing referenced files: %s" % missing)

    color_root = load(os.path.join(ROOT, "colors.xml"))
    sets = {}
    for block in color_root.findall("variables"):
        names = tuple(sorted(child.tag for child in block))
        sets.setdefault(names, []).append(block.attrib.get("ifSubset", "(default)"))
    if len(sets) != 1:
        failures.append("colors.xml variable sets diverge: %s" %
                        [{"n": len(k), "ifSubset": v} for k, v in sets.items()])

    theme_root = load(os.path.join(ROOT, "theme.xml"))
    declared = {}
    for subset in theme_root.findall("subset"):
        declared[subset.attrib.get("name")] = [
            inc.attrib.get("name") for inc in subset.findall("include")]
    used = set()
    for p in xmls:
        try:
            root = load(p)
        except ET.ParseError:
            continue
        for el in root.iter():
            value = el.attrib.get("ifSubset")
            if not value:
                continue
            for part in re.split(r"[|,]", value):
                part = part.strip()
                if ":" in part:
                    used.add(tuple(part.split(":", 1)))
    bad = sorted(a + ":" + b for a, b in used if a in declared and b not in declared[a])
    unknown = sorted({a for a, b in used if a not in declared})
    if bad or unknown:
        failures.append("ifSubset references not declared: %s %s" % (bad, unknown))

    fonts_root = load(os.path.join(ROOT, "fonts.xml"))
    font_sets = []
    for block in fonts_root.findall("variables"):
        tags = sorted(child.tag for child in block)
        font_sets.append((block.attrib.get("ifSubset"), tags))
        if tags != EXPECTED_FONT_VARS:
            failures.append("font set %s has %s" % (block.attrib.get("ifSubset"), tags))

    images = {}
    for name in ("_inc/images/space.png", "_inc/images/pixel/miku-splash.png"):
        size = png_size(os.path.join(ROOT, name))
        images[name] = size
        if size is None:
            failures.append("%s is not a PNG" % name)

    summary = {
        "xmlFiles": len(xmls),
        "strictParseFailures": strict_failed,
        "pathRefsChecked": refs,
        "colorVariableSets": [{"variables": len(k), "ifSubset": v} for k, v in sets.items()],
        "fontSets": [{"ifSubset": s, "variables": t} for s, t in font_sets],
        "imageSizes": images,
    }
    summary["colorBlocks"] = sum(len(v) for v in sets.values())
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if failures:
        print("FAILURES:")
        for item in failures:
            print(" -", item)
        return 1
    print("OK: theme structure is consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main())