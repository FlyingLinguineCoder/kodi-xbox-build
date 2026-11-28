"""Validate release metadata, wizard choices and their complete Kodi dependency graph."""
import ast
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import gzip
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
from urllib.parse import urljoin
from urllib.error import URLError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/FlyingLinguineCoder/kodi-xbox-build/main/"
WIZARD = "script.kodixbox.setup"
HELPER = "plugin.video.themoviedb.helper"
TAGGER = "script.module.infotagger"


def version(text):
    # Kodi compares epoch, upstream and revision. A tilde precedes end-of-string,
    # numbers compare numerically, and other characters compare case-insensitively.
    def component(value):
        parts = []
        for token in re.findall(r"[0-9]+|.", value.lower()):
            if token == "~":
                parts.append((-1, 0))
            elif token.isdigit():
                parts.append((1, int(token)))
            else:
                parts.append((2, ord(token)))
        return parts + [(0, 0)]
    epoch, sep, value = (text or "0.0.0").partition(":")
    upstream, _, revision = (value if sep else epoch).partition("-")
    return (int(epoch) if sep else 0, component(upstream), component(revision))


@lru_cache(maxsize=None)
def read(url):
    if url.startswith(RAW):
        path = (ROOT / url[len(RAW):]).resolve()
        path.relative_to(ROOT)
        return path.read_bytes()
    if not url.startswith("https://"):
        raise ValueError(f"Expected HTTPS package source: {url}")
    try:
        with urlopen(Request(url, headers={"User-Agent": "Kodi-release-test"}), timeout=45) as response:
            return response.read()
    except (URLError, TimeoutError) as exc:
        raise OSError(f"Cannot retrieve {url}: {exc}") from exc


def check_hash(data, expected, label):
    if hashlib.sha256(data).hexdigest() != expected.decode("ascii").strip().split()[0].lower():
        raise ValueError(f"SHA-256 mismatch: {label}")


def load_catalog(source):
    data = read(source["info"])
    check_hash(data, read(source["checksum"]), source["info"])
    if source["info"].endswith(".gz"):
        data = gzip.decompress(data)
    entries = ET.fromstring(data).findall("addon")
    if not entries:
        raise ValueError(f"Empty catalog: {source['info']}")
    return [(node, source["datadir"]) for node in entries]


def package_url(node, datadir):
    ident = node.attrib["id"]
    relative = node.findtext("extension/path") or f"{ident}/{ident}-{node.attrib['version']}.zip"
    return urljoin(datadir.rstrip("/") + "/", relative)


def imports(node):
    return sorted(tuple(sorted(imp.attrib.items())) for imp in node.findall("requires/import"))


@lru_cache(maxsize=None)
def package_manifest(url, ident):
    try:
        data = read(url)
    except OSError:
        if not url.startswith("https://mirrors.kodi.tv/"):
            raise
        # Ask Kodi's own redirector for another HTTPS mirror of the same package.
        listing = read(url + "?mirrorlist").decode("utf-8")
        mirrors = re.findall(r'''href=["'](https://[^"']+)["']''', listing, re.I)
        for mirror in dict.fromkeys(mirrors):
            if mirror != url and mirror.endswith("/" + url.rsplit("/", 1)[-1]):
                try:
                    data = read(mirror)
                    break
                except OSError:
                    continue
        else:
            raise
    if url.startswith("https://mirrors.kodi.tv/"):
        check_hash(data, read(url + "?sha256"), url)
    with ZipFile(BytesIO(data)) as archive:
        return ET.fromstring(archive.read(f"{ident}/addon.xml"))


def verify_package(entry):
    node, datadir = entry
    url = package_url(node, datadir)
    actual = package_manifest(url, node.attrib["id"])
    if (actual.get("id"), actual.get("version"), imports(actual)) != (
            node.get("id"), node.get("version"), imports(node)):
        raise ValueError(f"Package identity or imports differ from index: {url}")


def wizard_groups(entry):
    with ZipFile(BytesIO(read(package_url(*entry)))) as archive:
        tree = ast.parse(archive.read(f"{WIZARD}/default.py"))
    constants = {}
    for statement in tree.body:
        if isinstance(statement, ast.Assign) and len(statement.targets) == 1:
            target = statement.targets[0]
            if isinstance(target, ast.Name):
                if isinstance(statement.value, ast.Constant):
                    constants[target.id] = statement.value.value
                elif target.id in ("CORE", "EXTRAS"):
                    constants[target.id] = [
                        constants[item.id] if isinstance(item, ast.Name) else ast.literal_eval(item)
                        for item in statement.value.elts]
    return constants["CORE"], constants["EXTRAS"]


def wizard_choices(entry):
    core, optional = wizard_groups(entry)
    return core + optional


def bundled(source):
    # These four API/library manifests are taken from the named Windows distributions.
    for ident, spec in source["bundled"].items():
        node = ET.Element("addon", id=ident, version=spec["version"])
        if spec["abi"]:
            ET.SubElement(node, "backwards-compatibility", abi=spec["abi"])
        requires = ET.SubElement(node, "requires")
        for imp in spec["imports"]:
            ET.SubElement(requires, "import", imp)
        yield node, None


def closure(published, stock, platform, choices):
    available = defaultdict(list)
    for node, source in [*published, *stock, *platform]:
        platforms = (node.findtext("extension/platform") or "all").split()
        if set(platforms).intersection(("all", "windows", "windx", "windows-x86_64")):
            available[node.attrib["id"]].append((node, source))
    visited = set()
    packages = []

    def select(ident, minimum, requested, chain, optional=False):
        candidates = available[ident]
        if not candidates and optional:
            return
        for entry in sorted(candidates, key=lambda pair: version(pair[0].attrib["version"]), reverse=True):
            node, _ = entry
            abi = node.find("backwards-compatibility")
            if version(node.attrib["version"]) >= version(minimum) and (
                    abi is None or version(abi.attrib["abi"]) <= version(requested)):
                visit(entry, chain)
                return
        if not optional:
            found = ", ".join(item.get("version") for item, _ in candidates) or "missing"
            raise ValueError(f"{' -> '.join([*chain, ident])} requires {minimum}, available: {found}")

    def visit(entry, chain):
        node, source = entry
        ident = node.attrib["id"]
        key = (ident, node.attrib["version"], source)
        if key in visited:
            return
        visited.add(key)
        if source:
            packages.append(entry)
        for imp in node.findall("requires/import"):
            requested = imp.get("version", "0.0.0")
            select(imp.attrib["addon"], imp.get("minversion", requested), requested,
                   [*chain, ident], imp.get("optional", "false").lower() == "true")

    for entry in published:
        if entry not in available[entry[0].attrib["id"]]:
            raise ValueError(f"Published add-on incompatible with Windows: {entry[0].attrib['id']}")
        visit(entry, [])
    for ident in choices:
        select(ident, "0.0.0", "0.0.0", [WIZARD])
    return visited, packages


def check():
    for path in ROOT.rglob("*.sha256"):
        check_hash(path.with_suffix("").read_bytes(), path.read_bytes(), path.name)
    repo = ET.parse(ROOT / "addons.xml").find("addon[@id='repository.kodixbox']")
    bootstrap = ROOT / f"repository.kodixbox-{repo.attrib['version']}.zip"
    with ZipFile(bootstrap) as archive:
        manifest = ET.fromstring(archive.read("repository.kodixbox/addon.xml"))
    published = []
    for directory in manifest.findall("extension[@point='xbmc.addon.repository']/dir"):
        checksum = directory.find("checksum")
        if checksum is None or checksum.get("verify") != "sha256":
            raise ValueError("Missing SHA-256 index configuration")
        published.extend(load_catalog({k: directory.findtext(k) for k in ("info", "checksum", "datadir")}))
    entries = {node.attrib["id"]: (node, source) for node, source in published}
    imported = entries[HELPER][0].find(f"requires/import[@addon='{TAGGER}']")
    if imported is None or version(imported.get("minversion", imported.get("version"))) < version("0.1.0"):
        raise ValueError("TMDb Helper must require InfoTagger 0.1.0 or later")
    choices = wizard_choices(entries[WIZARD])
    package_checks = {}
    for branch, source in json.loads((ROOT / "kodi-platforms.json").read_bytes()).items():
        stock = load_catalog(source)
        platform = list(bundled(source))
        # Reproduce the packaging failure even if a future official repo adds 0.1.0.
        without_tagger = [entry for entry in [*stock, *published] if entry[0].get("id") != TAGGER]
        old_tagger = ET.Element("addon", id=TAGGER, version="0.0.8")
        try:
            closure([entries[HELPER]], [*without_tagger, (old_tagger, "stock")], platform, [])
        except ValueError as exc:
            if TAGGER not in str(exc) or "0.0.8" not in str(exc):
                raise
        else:
            raise AssertionError("Missing InfoTagger 0.1.0 escaped validation")
        visited, packages = closure(published, stock, platform, choices)
        print(f"{branch}: {len(visited)} resolved add-ons and platform components, {len(choices)} wizard choices")
        for entry in packages:
            package_checks[package_url(*entry)] = entry
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(verify_package, package_checks.values()))
    print(f"Verified {len(package_checks)} package manifests and their advertised imports")


if __name__ == "__main__":
    check()
