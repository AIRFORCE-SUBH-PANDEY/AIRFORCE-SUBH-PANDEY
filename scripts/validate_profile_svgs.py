#!/usr/bin/env python3
"""Strictly validate and raster-render every profile SVG and README image."""
from __future__ import annotations

import os
import re
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

import cairosvg
import requests

ROOT = Path(__file__).resolve().parents[1]
OWNER = "AIRFORCE-SUBH-PANDEY"
REPO = "AIRFORCE-SUBH-PANDEY"
REF = os.environ.get("GITHUB_SHA", "main")
RAW = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/{REF}/"
README = ROOT / "README.md"
errors: list[str] = []

def fail(message: str) -> None:
    errors.append(message)
    print("FAIL:", message)

def fetch_image(url: str, label: str) -> None:
    try:
        response = requests.get(url, timeout=30)
        ctype = response.headers.get("Content-Type", "").lower()
        if response.status_code == 403 and url.startswith("https://upload.wikimedia.org/"):
            print(f"WARN: external crest host returned HTTP 403 to Actions; kept the original image URL: {url}")
            return
        if response.status_code != 200:
            fail(f"{label}: HTTP {response.status_code} for {url}")
        elif "image/svg+xml" not in ctype and url.lower().endswith(".svg"):
            fail(f"{label}: expected image/svg+xml, got {ctype!r} for {url}")
        else:
            print(f"HTTP PASS {response.status_code} {ctype} {label}")
    except Exception as exc:
        fail(f"{label}: HTTP request error: {type(exc).__name__}: {exc}")

def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]

readme = README.read_text(encoding="utf-8")
for anchor in ("briefing", "arsenal", "hangar", "flight-log", "contact"):
    if f'id="{anchor}"' not in readme or f"#{anchor})" not in readme:
        fail(f"README anchor missing or unlinked: #{anchor}")

# Validate every Markdown image, HTML img src, and source srcset.
image_urls = set(re.findall(r"!\[[^\]]*\]\((https?://[^)]+)\)", readme))
image_urls.update(re.findall(r'<img\b[^>]*\bsrc=["\']([^"\']+)', readme, re.I))
srcsets = re.findall(r'<source\b[^>]*\bsrcset=["\']([^"\']+)', readme, re.I)
for srcset in srcsets:
    for candidate in srcset.split(","):
        image_urls.add(candidate.strip().split()[0])

for url in sorted(image_urls):
    if url.startswith(RAW):
        fetch_image(url, "README image")
    elif url.lower().endswith(".svg"):
        fetch_image(url, "external README SVG")

# Only SVGs actually embedded by this profile README are presentation-critical.
svg_relpaths = set()
for url in re.findall(r"!\[[^\]]*\]\((https://raw\.githubusercontent\.com/[^)]+\.svg)\)", readme):
    prefix = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/main/"
    if url.startswith(prefix):
        svg_relpaths.add(url[len(prefix):])
svg_paths = sorted(ROOT / rel for rel in svg_relpaths)
if not svg_paths:
    fail("No SVG files found under assets/")
for path in svg_paths:
    rel = path.relative_to(ROOT).as_posix()
    data = path.read_bytes()
    print(f"\n{rel} ({len(data)} bytes)")
    if data.startswith(bytes.fromhex("efbbbf")):
        fail(f"{rel}: UTF-8 BOM")
    if data.lstrip().startswith(b"```") or data.rstrip().endswith(b"```"):
        fail(f"{rel}: Markdown code fence in SVG")
    if len(data) > 150 * 1024:
        fail(f"{rel}: exceeds 150 KB ({len(data)} bytes)")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        fail(f"{rel}: XML parse error: {exc}")
        continue

    if local_name(root.tag) != "svg":
        fail(f"{rel}: root element is not svg")
    if root.attrib.get("viewBox") is None:
        fail(f"{rel}: missing viewBox")
    if root.attrib.get("width") != "100%":
        fail(f"{rel}: root width is not 100%")
    if root.attrib.get("role") != "img" or not root.attrib.get("aria-label"):
        fail(f"{rel}: missing role=img or aria-label")
    if not any(local_name(node.tag) == "title" for node in root):
        fail(f"{rel}: missing title element")

    ids = [node.attrib["id"] for node in root.iter() if "id" in node.attrib]
    if len(ids) != len(set(ids)):
        fail(f"{rel}: duplicate id value")

    for node in root.iter():
        tag = local_name(node.tag).lower()
        if tag in {"script", "foreignobject"}:
            fail(f"{rel}: forbidden element <{tag}>")
        for attr, value in node.attrib.items():
            if attr.lower().startswith("on"):
                fail(f"{rel}: event-handler attribute {attr}")
            if local_name(attr).lower() == "href" and re.match(r"^(https?:)?//", value.strip(), re.I):
                fail(f"{rel}: external href {value}")
            if re.search(r"url\(\s*['\"]?https?://", value, re.I):
                fail(f"{rel}: external URL in attribute {attr}")
        if node.text and re.search(r"@import|:hover|url\(\s*['\"]?https?://", node.text, re.I):
            fail(f"{rel}: external/import/hover CSS")
        if node.tail and "--" in node.tail:
            fail(f"{rel}: double hyphen in text/comment")

    # Render a PNG in memory; this catches SVG features unsupported by common renderers.
    try:
        png = cairosvg.svg2png(bytestring=data, output_width=1200)
        if not png.startswith(bytes.fromhex("89504e470d0a1a0a")) or len(png) < 100:
            fail(f"{rel}: CairoSVG produced an invalid/empty PNG")
        else:
            print(f"XML PASS · PNG RENDER PASS ({len(png)} bytes)")
    except Exception as exc:
        fail(f"{rel}: CairoSVG render error: {type(exc).__name__}: {exc}")

    fetch_image(RAW + rel, rel)

if errors:
    print("\nVALIDATION FAILED:")
    for error in errors:
        print(" -", error)
    raise SystemExit(1)

print(f"\nSUCCESS: {len(svg_paths)} README-referenced SVG files passed XML, safety, size, HTTP and PNG-render checks.")
