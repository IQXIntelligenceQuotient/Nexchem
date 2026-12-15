"""Verify the static NexChem rebrand without sending enquiries or changing files.

Run from any directory: python scripts/verify-rebranding.py
Optionally check the local HTTP preview with --http-base http://127.0.0.1:4173.
Git HEAD supplies the pre-rebrand route, contact, form and product baseline.
The product-image manifest narrowly authorizes branded artwork replacements.
Only Python's standard library is required; installed Node also checks JS syntax.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
from urllib.parse import parse_qsl, unquote, urlsplit
from urllib.request import urlopen
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent.parent
ORIGIN = "https://nexchem.pk"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMAGE_NS = "http://www.google.com/schemas/sitemap-image/1.1"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
LEGACY = re.compile(r"\bISL(?:[\s_-]*Chemicals)?\b|\bIndustrial\s+(?:Solutions?\s+Leaders?|Leaders?\s+Solutions?)\b|islchemicals\.com", re.I)
BRAND = re.compile(r"\bNex\s*Chem\b", re.I)
CSS_URL = re.compile(r"url\(\s*[\"']?([^\)\"']+)", re.I)
SOCIAL_HOSTS = {"facebook.com", "www.facebook.com", "instagram.com", "www.instagram.com", "twitter.com", "www.twitter.com"}


@dataclass
class Element:
    tag: str
    attrs: dict[str, str | None] = field(default_factory=dict)
    children: list = field(default_factory=list)

    def text(self, visible: bool = True) -> str:
        if visible and self.tag in {"style", "script"}:
            return ""
        return " ".join(child.text(visible) if isinstance(child, Element) else child for child in self.children)

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Element):
                yield from child.walk()


class Document(HTMLParser):
    def __init__(self, source: str):
        super().__init__(convert_charrefs=True)
        self.root = Element("document")
        self.stack = [self.root]
        self.feed(source)
        self.nodes = list(self.root.walk())[1:]

    def handle_starttag(self, tag, attrs):
        node = Element(tag, dict(attrs))
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)

    def elements(self, tag):
        return [node for node in self.nodes if node.tag == tag]


def normalized(value):
    return " ".join(BRAND.sub("NexChem", value).split())


def contact_url(value):
    url = urlsplit(value)
    return (url.scheme, url.netloc, url.path, tuple(sorted((key, normalized(val)) for key, val in parse_qsl(url.query))), url.fragment)


def webp_dimensions(data):
    """Read WebP canvas dimensions without an optional image-library dependency."""
    if len(data) < 20 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("not a RIFF WebP image")
    offset = 12
    while offset + 8 <= len(data):
        kind = data[offset:offset + 4]
        size = int.from_bytes(data[offset + 4:offset + 8], "little")
        payload = data[offset + 8:offset + 8 + size]
        if len(payload) != size:
            raise ValueError("truncated WebP chunk")
        if kind == b"VP8X" and len(payload) >= 10:
            return (int.from_bytes(payload[4:7], "little") + 1, int.from_bytes(payload[7:10], "little") + 1)
        if kind == b"VP8 " and len(payload) >= 10 and payload[3:6] == b"\x9d\x01\x2a":
            return (int.from_bytes(payload[6:8], "little") & 0x3FFF, int.from_bytes(payload[8:10], "little") & 0x3FFF)
        if kind == b"VP8L" and len(payload) >= 5 and payload[0] == 0x2F:
            bits = int.from_bytes(payload[1:5], "little")
            return ((bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1)
        offset += 8 + size + size % 2
    raise ValueError("WebP canvas header missing")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-ref", default="HEAD", help="Git revision before the rebranding changes (default: HEAD)")
    parser.add_argument("--http-base", help="Optional running local preview URL")
    args = parser.parse_args()
    errors, warnings = [], []
    counts = Counter()

    def require(condition, message):
        counts["assertions"] += 1
        if not condition:
            errors.append(message)

    try:
        archived = subprocess.check_output(["git", "archive", args.baseline_ref], cwd=ROOT)
        with tarfile.open(fileobj=BytesIO(archived)) as archive:
            baseline = {item.name: archive.extractfile(item).read() for item in archive.getmembers() if item.isfile()}
    except (subprocess.CalledProcessError, tarfile.TarError) as exc:
        print(f"FAIL: Cannot read Git baseline {args.baseline_ref}: {exc}")
        return 1

    page_names = sorted(name for name in baseline if name.endswith(".html") and "/" not in name)
    require(len(page_names) == 10, "Expected the ten established public HTML routes in the Git baseline")
    require(sorted(p.name for p in ROOT.glob("*.html")) == page_names, "Established public HTML routes changed")
    current = {name: Document((ROOT / name).read_text(encoding="utf-8-sig")) for name in page_names if (ROOT / name).is_file()}
    previous = {name: Document(baseline[name].decode("utf-8-sig")) for name in page_names}
    ids = {name: {node.attrs["id"] for node in doc.nodes if "id" in node.attrs} for name, doc in current.items()}
    image_records, image_aliases, new_images, responsive_images = [], {}, {}, {}
    try:
        image_manifest = json.loads((ROOT / "scripts/product-image-generation.json").read_text(encoding="utf-8-sig"))
        image_records = image_manifest["assets"]
        require(image_manifest.get("brand") == "NexChem", "Product image manifest brand must be NexChem")
        require(image_manifest.get("logoReference") == "assets/img/logo-dark.png", "Product images must reference the approved existing logo")
        require((ROOT / "assets/img/logo-dark.png").read_bytes() == baseline["assets/img/logo-dark.png"], "Approved logo source was changed")
        expected_sources = {
            "assets/img/hero-industrial-lubricant-drums.webp",
            *[f"assets/img/page-heroes/{name}.webp" for name in ("industrial-solvent-drums", "industrial-lubricant-workshop", "industrial-adhesive-workstation")],
            *[f"assets/img/lubricants/{name}.webp" for name in ("industrial-white-oil", "pharma-white-oil", "spindle-oil", "rubber-processing-oil", "silicone-oil", "solvent-oil")],
            *[f"assets/img/adhesives/{name}.webp" for name in ("white-paste", "yellow-paste", "tpr-adhesive", "premium-uv-adhesive")],
            *[f"assets/img/solvents/solvent-{name}.webp" for name in ("drums", "bottle", "methyl-bottle", "beaker", "vial", "cylinder")],
        }
        require({record.get("source") for record in image_records} == expected_sources and len(image_records) == len(expected_sources), "Product image manifest must cover exactly the twenty authorized original assets")
        for record in image_records:
            old, new = record["source"], record["new"]
            target = (ROOT / new).resolve()
            require(old in baseline, f"Product image source is outside the committed baseline: {old}")
            require(target.is_relative_to(ROOT / "assets/img/branded-products") and target.suffix == ".webp", f"Product image destination is outside the branded WebP directory: {new}")
            require(new not in new_images, f"Duplicate product image destination: {new}")
            require(target.is_file(), f"Generated product image is missing: {new}")
            new_images[new] = record
            for alias in [old, *record.get("alternatives", [])]:
                require(alias in baseline, f"Product image alternative is outside the committed baseline: {alias}")
                require(alias not in image_aliases or image_aliases[alias]["new"] == new, f"Conflicting product image alternative: {alias}")
                image_aliases[alias] = record
            if target.is_file():
                data = target.read_bytes()
                digest = sha256(data).hexdigest()
                require(digest == record.get("sha256"), f"Generated image hash mismatch: {new}")
                require(digest[:10] in target.stem, f"Generated image filename is not content-versioned: {new}")
                require(len(data) == record.get("bytes"), f"Generated image byte count mismatch: {new}")
                require(webp_dimensions(data) == tuple(record["dimensions"]), f"Generated image dimensions mismatch: {new}")
                counts["branded_product_images"] += 1
        for variant in image_manifest.get("responsiveVariants", []):
            path = variant["path"]
            masters = [record for new, record in new_images.items() if path.startswith("assets/img/optimized/") and re.fullmatch(re.escape(Path(new).stem) + r"-w\d+-[0-9a-f]{10}\.webp", Path(path).name)]
            require(len(masters) == 1, f"Responsive artwork is not derived from one authorized master: {path}")
            require(path not in responsive_images, f"Duplicate responsive artwork record: {path}")
            if len(masters) == 1:
                responsive_images[path] = (masters[0], variant)
        require(len(responsive_images) == 7, "Product image manifest must declare the seven active responsive variants")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        require(False, f"Invalid product image manifest or asset: {exc}")

    def approved_image(path):
        path = unquote(urlsplit(path).path).lstrip("/")
        if path in new_images:
            return new_images[path]
        if path in responsive_images:
            return responsive_images[path][0]
        return None

    active_branded_images = set()

    def brand_text(value, where):
        require(not LEGACY.search(value), f"Legacy branding in {where}")
        # Domain names, email addresses and existing account URLs are technical
        # identifiers; their casing does not define the visible brand spelling.
        # Check legacy names before excluding them so old domains still fail.
        prose = re.sub(r"\b(?:https?://|mailto:)[^\s<>\"']+", "", value, flags=re.I)
        prose = re.sub(r"\b[\w.+%\-]+@(?:[a-z0-9\-]+\.)+[a-z]{2,}\b", "", prose, flags=re.I)
        prose = re.sub(r"\b(?:www\.)?nexchem\.pk(?:\.com)?\b", "", prose, flags=re.I)
        require(not any(match.group() != "NexChem" for match in BRAND.finditer(prose)), f"Incorrect NexChem spelling in {where}")

    def local_target(url, source):
        parsed = urlsplit(url)
        if parsed.scheme and parsed.scheme not in {"http", "https"}:
            return None
        if parsed.netloc and parsed.netloc != "nexchem.pk":
            return None
        if parsed.netloc:
            return (ROOT / unquote(parsed.path).lstrip("/")).resolve() if parsed.path not in {"", "/"} else ROOT / "index.html"
        path = unquote(parsed.path)
        if not path:
            return source
        return ((ROOT if path.startswith("/") else source.parent) / path.lstrip("/")).resolve()

    def check_reference(url, source, attribute="URL"):
        target = local_target(url, source)
        if target is None:
            return
        counts["local_references"] += 1
        require(target.is_relative_to(ROOT), f"{source.name}: {attribute} escapes the website root: {url}")
        require(target.is_file(), f"{source.name}: missing {attribute} target {url}")
        fragment = unquote(urlsplit(url).fragment)
        if fragment and target.name in ids and target.parent == ROOT:
            require(fragment in ids[target.name], f"{source.name}: missing fragment target {url}")

    def structural_fields(doc):
        return [(node.tag, node.attrs) for node in doc.nodes if node.tag in {"form", "input", "select", "textarea", "option"}]

    def contacts(doc):
        return sorted(contact_url(node.attrs["href"]) for node in doc.elements("a") if (node.attrs.get("href") or "").startswith(("tel:", "mailto:", "https://wa.me/", "https://api.whatsapp.com/")))

    def product_image(img):
        src = img.attrs.get("src", "")
        path = unquote(urlsplit(src).path).lstrip("/")
        record = image_aliases.get(path) or approved_image(path)
        srcset = img.attrs.get("srcset", "")
        if record:
            for candidate in srcset.split(","):
                if candidate.strip():
                    candidate_path = candidate.strip().split()[0]
                    candidate_record = approved_image(candidate_path) or image_aliases.get(candidate_path)
                    require(candidate_record is record, f"Product srcset uses artwork from another or unapproved product: {candidate_path}")
            # Only artwork URLs and their newly descriptive alt text are exempt.
            # Product prose, IDs, display dimensions and field values remain exact.
            return (record["source"], "authorized branded artwork", img.attrs.get("width"), img.attrs.get("height"))
        return (src, normalized(img.attrs.get("alt", "")), img.attrs.get("width"), img.attrs.get("height"), srcset)

    def products(doc):
        return [(node.attrs.get("id"), normalized(node.text()), [product_image(img) for img in node.walk() if img.tag == "img"]) for node in doc.nodes if {"industrial-card", "solvent-entry"}.intersection((node.attrs.get("class") or "").split())]

    def external_urls(doc):
        values = set()
        for node in doc.nodes:
            for key in ("href", "src"):
                value = node.attrs.get(key) or ""
                url = urlsplit(value)
                if url.scheme in {"http", "https"} and url.netloc not in SOCIAL_HOSTS and url.netloc not in {"nexchem.pk", "wa.me", "api.whatsapp.com"}:
                    values.add(value)
        return values

    for name, doc in current.items():
        counts["html_pages"] += 1
        source = ROOT / name
        metas = {node.attrs.get("name", node.attrs.get("property")): node.attrs.get("content", "") for node in doc.elements("meta")}
        titles = doc.elements("title")
        canonical = [node.attrs.get("href") for node in doc.elements("link") if node.attrs.get("rel") == "canonical"]
        expected_url = ORIGIN + ("/" if name == "index.html" else "/" + name)
        require(len(titles) == 1 and "NexChem" in titles[0].text(), f"{name}: one NexChem page title required")
        require(bool(metas.get("description")), f"{name}: missing meta description")
        require(canonical == [expected_url], f"{name}: canonical route/domain changed")
        require(metas.get("og:url") == expected_url, f"{name}: Open Graph URL must match canonical")
        require(metas.get("og:site_name") == "NexChem", f"{name}: Open Graph site name must be NexChem")
        for key in ("og:title", "og:description", "og:image"):
            require(bool(metas.get(key)), f"{name}: missing {key}")
        if metas.get("og:image"):
            check_reference(metas["og:image"], source, "Open Graph image")
        for key, value in metas.items():
            if key not in {"og:url", "og:image", "twitter:image"}:
                brand_text(value, f"{name} metadata {key}")
        require(len(doc.elements("h1")) == 1, f"{name}: exactly one source-readable H1 required")
        require(bool(doc.elements("h2")) and bool(doc.elements("p")), f"{name}: readable headings/paragraphs required")
        require(len(normalized(doc.root.text())) > 200, f"{name}: source content is empty or too short")
        brand_text(doc.root.text(), f"{name} source-readable copy")
        all_ids = [node.attrs["id"] for node in doc.nodes if "id" in node.attrs]
        require(len(set(all_ids)) == len(all_ids), f"{name}: duplicate HTML IDs")
        years = [node for node in doc.nodes if node.attrs.get("id") == "currentYear"]
        require(len(years) == 1 and years[0].tag == "span", f"{name}: exactly one copyright #currentYear span required")
        if len(years) == 1:
            require(bool(re.fullmatch(r"\d{4}", years[0].text().strip())), f"{name}: copyright fallback must contain one four-digit year")
        copyright_lines = [normalized(node.text()) for node in doc.elements("p") if "©" in node.text()]
        require(len(copyright_lines) == 1 and bool(re.fullmatch(r"© \d{4} NexChem\. All Rights Reserved\.", copyright_lines[0])), f"{name}: copyright must contain one year and the correct NexChem brand")
        shared_scripts = [node for node in doc.elements("script") if urlsplit(node.attrs.get("src", "") or "").path == "assets/js/site.min.js"]
        require(len(shared_scripts) == 1, f"{name}: shared script/copyright writer must load once")
        for node in doc.nodes:
            for key in ("alt", "title", "aria-label", "placeholder"):
                if node.attrs.get(key):
                    brand_text(node.attrs[key], f"{name} {node.tag}[{key}]")
            for key in ("href", "src", "action", "poster"):
                if node.attrs.get(key):
                    check_reference(node.attrs[key], source, key)
            if node.attrs.get("srcset"):
                for candidate in node.attrs["srcset"].split(","):
                    check_reference(candidate.strip().split()[0], source, "srcset")
            if node.tag in {"img", "source", "link"}:
                candidates = [node.attrs.get("src", ""), node.attrs.get("href", "")]
                candidates += [candidate.strip().split()[0] for candidate in (node.attrs.get("srcset") or "").split(",") if candidate.strip()]
                candidates += [candidate.strip().split()[0] for candidate in (node.attrs.get("data-srcset") or "").split(",") if candidate.strip()]
                candidates += [node.attrs.get("data-lazy", ""), node.attrs.get("data-mobile-src", "")]
                for value in candidates:
                    if not value:
                        continue
                    path = unquote(urlsplit(value).path).lstrip("/")
                    if path in image_aliases:
                        require(False, f"{name}: active product reference still uses unbranded original {path}")
                    if approved_image(path):
                        active_branded_images.add(path)
                    elif path.startswith("assets/img/branded-products/"):
                        require(False, f"{name}: product artwork is not authorized by the image manifest: {path}")
            if node.tag == "img":
                counts["images"] += 1
                require("alt" in node.attrs, f"{name}: image missing alt {node.attrs.get('src')}")
                require(all((node.attrs.get(key) or "").isdigit() and int(node.attrs[key]) > 0 for key in ("width", "height")), f"{name}: image missing positive dimensions {node.attrs.get('src')}")
            if node.tag == "script" and node.attrs.get("type") == "application/ld+json":
                counts["jsonld_blocks"] += 1
                try:
                    data = json.loads(node.text(False))
                    require(data.get("@context") == "https://schema.org", f"{name}: unexpected JSON-LD context")
                    def inspect_schema(value, key=""):
                        if isinstance(value, dict):
                            for prop, item in value.items():
                                inspect_schema(item, prop)
                        elif isinstance(value, list):
                            for item in value:
                                inspect_schema(item, key)
                        elif isinstance(value, str) and not value.startswith(("https://", "http://")):
                            brand_text(value, f"{name} JSON-LD {key}")
                    inspect_schema(data)
                except (ValueError, AttributeError) as exc:
                    require(False, f"{name}: invalid JSON-LD {exc}")
            if node.tag == "script" and not node.attrs.get("src") and node.attrs.get("type") != "application/ld+json":
                require("currentYear" not in node.text(False), f"{name}: duplicate inline copyright writer must be removed")
            value = node.attrs.get("src", node.attrs.get("href", "")) or ""
            if urlsplit(value).path.endswith((".js", ".css")):
                target = local_target(value, source)
                if target is not None and target.is_file():
                    version = dict(parse_qsl(urlsplit(value).query)).get("v")
                    require(bool(version) and sha256(target.read_bytes()).hexdigest()[:len(version)] == version, f"{name}: stale or missing CSS/JS hash version {value}")
        require(structural_fields(doc) == structural_fields(previous[name]), f"{name}: form attributes, input validation or product options changed")
        require(contacts(doc) == contacts(previous[name]), f"{name}: phone, email or WhatsApp destination/message changed beyond brand spelling")
        require(products(doc) == products(previous[name]), f"{name}: product entries, specifications, IDs or artwork changed beyond brand spelling/authorized image replacements")
        require(external_urls(doc) == external_urls(previous[name]), f"{name}: unrelated external references changed")

    for name in ("index.html", "about.html"):
        require("Lahore Chemical House" in current[name].root.text(), f"{name}: separate Lahore Chemical House entity was removed")
    require("panel-isl" in ids.get("about.html", set()), "About: historical #panel-isl inbound anchor must remain functional")

    for name in ("assets/js/main.js", "assets/js/site.min.js"):
        shared = (ROOT / name).read_text(encoding="utf-8-sig")
        writers = re.findall(r"\(\s*['\"]#currentYear['\"]\s*\)\s*\.text\(", shared)
        require(len(writers) == 1, f"{name}: copyright must have one replacing .text writer")
        require(not re.search(r"#currentYear['\"]\s*\)\s*\.(?:append|prepend|after|before)\(", shared), f"{name}: copyright writer must not append another year")
    solvent_script = (ROOT / "assets/js/solvents.js").read_text(encoding="utf-8-sig")
    solvent_keys = ("solvent-drums", "solvent-bottle", "solvent-methyl-bottle", "solvent-beaker", "solvent-vial", "solvent-cylinder")
    for key in solvent_keys:
        record = image_aliases.get(f"assets/img/solvents/{key}.webp")
        require(record is not None, f"Missing authorized solvent preview image: {key}")
        if record:
            matches = re.findall(r"['\"]" + re.escape(key) + r"['\"]\s*:\s*['\"]([^'\"]+)['\"]", solvent_script)
            require(matches == [record["new"]], f"Solvent JS key {key} must resolve to its authorized branded image")
            active_branded_images.add(record["new"])
    for path in sorted(active_branded_images):
        target = ROOT / path
        require(target.is_file(), f"Active branded artwork is missing: {path}")
        if target.is_file():
            data = target.read_bytes()
            require(sha256(data).hexdigest()[:10] in target.stem, f"Active branded artwork has a stale content filename: {path}")
            try:
                dimensions = webp_dimensions(data)
                require(all(value > 0 for value in dimensions), f"Invalid active branded image dimensions: {path}")
                responsive_width = re.search(r"-w(\d+)-[0-9a-f]{10}\.webp$", path)
                if responsive_width:
                    require(dimensions[0] == int(responsive_width[1]), f"Responsive image width does not match its filename: {path}")
                    variant = responsive_images[path][1]
                    require(dimensions == tuple(variant["dimensions"]), f"Responsive image dimensions do not match the manifest: {path}")
                    require(len(data) == variant["bytes"], f"Responsive image byte count does not match the manifest: {path}")
            except ValueError as exc:
                require(False, f"Invalid active branded WebP {path}: {exc}")
            counts["active_branded_images"] += 1
    require(set(new_images) <= active_branded_images, "Some generated product image masters have no HTML or solvent-preview consumer")
    require(set(responsive_images) <= active_branded_images, "Some declared responsive product images have no HTML consumer")

    css_sources = [(p, p.read_text(encoding="utf-8-sig")) for p in (ROOT / "assets/css").glob("*.css")]
    css_sources += [(ROOT / name, node.text(False)) for name, doc in current.items() for node in doc.elements("style")]
    known_missing_css = set()
    for name, data in baseline.items():
        if name.endswith((".html", ".css")):
            for value in CSS_URL.findall(data.decode("utf-8-sig")):
                target = local_target(value, ROOT / name)
                if target is not None and target.is_relative_to(ROOT) and target.relative_to(ROOT).as_posix() not in baseline:
                    known_missing_css.add(target)
    warned_css = set()
    for source, text in css_sources:
        for value in CSS_URL.findall(text):
            target = local_target(value, source)
            if target is None:
                continue
            counts["css_references"] += 1
            if not target.is_file() and target in known_missing_css:
                warned_css.add(target.relative_to(ROOT).as_posix())
            else:
                require(target.is_file(), f"{source.relative_to(ROOT)}: missing CSS asset {value}")
    for value in sorted(warned_css):
        warnings.append(f"Pre-existing unused CSS image target is missing: {value}")

    sitemap_pages, sitemap_images = set(), set()
    for name, expected_root in (("sitemap.xml", "urlset"), ("image-sitemap.xml", "urlset"), ("sitemap-index.xml", "sitemapindex")):
        try:
            tree = ET.parse(ROOT / name).getroot()
            require(tree.tag == f"{{{SITEMAP_NS}}}{expected_root}", f"{name}: incorrect sitemap namespace/root")
            for loc in tree.iter(f"{{{SITEMAP_NS}}}loc"):
                require(bool(loc.text) and loc.text.startswith(ORIGIN + "/"), f"{name}: nonproduction URL {loc.text}")
                if loc.text:
                    check_reference(loc.text, ROOT / name, "sitemap URL")
                    if name == "sitemap.xml":
                        sitemap_pages.add(loc.text)
            if name == "image-sitemap.xml":
                images = list(tree.iter(f"{{{IMAGE_NS}}}image"))
                require(bool(images), "image-sitemap.xml: image namespace/entries missing")
                for image in images:
                    loc = image.find(f"{{{IMAGE_NS}}}loc")
                    require(loc is not None and bool(loc.text), "image-sitemap.xml: image location missing")
                    if loc is not None and loc.text:
                        require(loc.text.startswith(ORIGIN + "/"), f"image-sitemap.xml: nonproduction image URL {loc.text}")
                        check_reference(loc.text, ROOT / name, "sitemap image")
                        sitemap_images.add(unquote(urlsplit(loc.text).path).lstrip("/"))
            if name == "sitemap-index.xml":
                locations = {loc.text for loc in tree.iter(f"{{{SITEMAP_NS}}}loc")}
                require({ORIGIN + "/sitemap.xml", ORIGIN + "/image-sitemap.xml"} <= locations, "sitemap-index.xml: required sitemap entries missing")
        except (OSError, ET.ParseError) as exc:
            require(False, f"{name}: invalid/missing XML {exc}")
    require(sitemap_pages == {ORIGIN + ("/" if name == "index.html" else "/" + name) for name in page_names}, "Sitemap route inventory does not match established public pages")
    require(set(new_images) <= sitemap_images, "Image sitemap must include all branded product image masters, including all six solvent previews")
    for name in ("llms.txt", "humans.txt", "site.webmanifest"):
        source = ROOT / name
        require(source.is_file(), f"Missing public file {name}")
        if source.is_file():
            brand_text(source.read_text(encoding="utf-8-sig"), name)
    try:
        manifest = json.loads((ROOT / "site.webmanifest").read_text(encoding="utf-8-sig"))
        require(manifest.get("name") == "NexChem" and manifest.get("short_name") == "NexChem", "Manifest brand must be NexChem")
        for icon in manifest.get("icons", []):
            check_reference(icon["src"], ROOT / "site.webmanifest", "manifest icon")
    except (OSError, ValueError, KeyError) as exc:
        require(False, f"Invalid manifest {exc}")
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8-sig")
    require(not re.search(r"^Disallow:\s*/\s*$", robots, re.M | re.I), "robots.txt blocks the whole public site")
    for name in ("sitemap-index.xml", "sitemap.xml", "image-sitemap.xml"):
        require(f"Sitemap: {ORIGIN}/{name}" in robots, f"robots.txt missing {name}")

    node = shutil.which("node")
    if node:
        scripts = [(str(p.relative_to(ROOT)), p.read_text(encoding="utf-8-sig")) for p in (ROOT / "assets/js").rglob("*.js")]
        scripts += [(f"{name} inline script {i}", script.text(False)) for name, doc in current.items() for i, script in enumerate(doc.elements("script"), 1) if not script.attrs.get("src") and script.attrs.get("type") != "application/ld+json"]
        for name, source in scripts:
            checked = subprocess.run([node, "--check"], input=source, text=True, capture_output=True)
            require(checked.returncode == 0, f"JavaScript syntax error in {name}: {checked.stderr.strip()}")
            counts["javascript_sources"] += 1
    else:
        warnings.append("Node is unavailable; JavaScript syntax was not checked")

    if args.http_base:
        base = args.http_base.rstrip("/")
        require(urlsplit(base).hostname in {"localhost", "127.0.0.1", "::1"}, "HTTP checks are restricted to a local preview")
        if urlsplit(base).hostname in {"localhost", "127.0.0.1", "::1"}:
            for name in page_names + ["robots.txt", "sitemap.xml", "sitemap-index.xml", "image-sitemap.xml", "llms.txt", "humans.txt", "site.webmanifest"]:
                try:
                    with urlopen(base + ("/" if name == "index.html" else "/" + name), timeout=10) as response:
                        require(response.status == 200 and bool(response.read()), f"HTTP preview failed for {name}")
                        counts["http_routes"] += 1
                except OSError as exc:
                    require(False, f"HTTP preview request failed for {name}: {exc}")

    for warning in warnings:
        print("WARNING:", warning)
    for error in errors:
        print("FAIL:", error)
    print(json.dumps({"result": "PASS" if not errors else "FAIL", "baseline": args.baseline_ref, "checks": dict(counts), "errors": len(errors), "warnings": len(warnings)}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
