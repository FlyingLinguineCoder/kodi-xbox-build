"""Check the Kodi installation instructions, HTTP listing and repository bootstrap."""
import argparse
import hashlib
import io
from pathlib import Path
import re
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
SOURCE = "https://flyinglinguinecoder.github.io/kodi-xbox-build/"
REPO = "repository.kodixbox"
USER_AGENT = "Kodi/21.3 (Windows NT 10.0; Win64; x64)"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def documented_source():
    guide = (ROOT / "README.md").read_text(encoding="utf-8")
    blocks = re.findall(r"^```text\n(.*?)\n```$", guide, re.M | re.S)
    require(blocks == [SOURCE], "The installation address must be the exact URL, including the final slash and no whitespace.")
    return blocks[0]


def read_http(url, method="GET"):
    req = Request(url, method=method, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=25) as res:
        require(res.status == 200 and res.geturl() == url, f"{method} {url} must return 200 directly")
        return res.headers.get_content_type(), res.read()


def listed_package(html, name, size):
    # Kodi's CHTTPDirectory requires a relative href matching the displayed filename.
    # The closing table row also gives its directory-entry parser a metadata boundary.
    entries = re.findall(r'<a href="([^"]*)"[^>]*>\s*(.*?)\s*</a>(.+?)(?=<a|</tr|$)', html, re.I)
    require(len(entries) == 1, "Expected one browsable file in the Kodi listing")
    href, label, metadata = entries[0]
    require(href == name == label and f">{size} B</td>" in metadata,
            "The link, visible filename or advertised byte size is incorrect")
    return href


def check(live):
    url = documented_source()
    catalog = ET.parse(ROOT / "addons.xml").getroot()
    repo = catalog.find(f"addon[@id='{REPO}']")
    require(repo is not None, "Repository missing from addons.xml")
    name = f"{REPO}-{repo.attrib['version']}.zip"
    local_zip = (ROOT / name).read_bytes()
    local_html = (ROOT / "index.html").read_text(encoding="utf-8")
    if live:
        head_type, _ = read_http(url, "HEAD")
        get_type, body = read_http(url)
        require(head_type == get_type == "text/html", "Kodi needs an HTML directory response")
        html = body.decode("utf-8").replace("\r\n", "\n")
        require(html == local_html, "The live directory listing differs from this revision")
    else:
        html = local_html
    href = listed_package(html, name, len(local_zip))
    if live:
        _, data = read_http(url + href)
        _, sidecar = read_http(url + href + ".sha256")
    else:
        data = local_zip
        sidecar = (ROOT / (href + ".sha256")).read_bytes()
    require(data == local_zip == (ROOT / REPO / name).read_bytes(), "The installation and update ZIPs must match")
    require(hashlib.sha256(data).hexdigest() == sidecar.decode("ascii").strip(), "Invalid repository ZIP checksum")
    with ZipFile(io.BytesIO(data)) as archive:
        require(archive.testzip() is None, "Corrupt ZIP entry")
        manifest = ET.fromstring(archive.read(f"{REPO}/addon.xml"))
    require(manifest.attrib == repo.attrib, "Manifest doesn't match the published repository add-on")
    extension = "extension[@point='xbmc.addon.repository']"
    require(manifest.find(extension) is not None and
            ET.tostring(manifest.find(extension)) == ET.tostring(repo.find(extension)),
            "Bootstrap repository configuration differs from addons.xml")
    if live:
        for directory in manifest.findall(extension + "/dir"):
            info = directory.findtext("info")
            _, index = read_http(info)
            _, checksum = read_http(directory.findtext("checksum"))
            require(hashlib.sha256(index).hexdigest() == checksum.decode("ascii").strip(),
                    f"Live catalog checksum mismatch: {info}")
            relative = info.removeprefix(repo.findtext(extension + "/dir/datadir"))
            require(index == (ROOT / relative).read_bytes(), f"Public catalog differs from this revision: {info}")
        base = repo.findtext(extension + "/dir/datadir")
        for ident in ("script.kodixbox.setup", "script.kodixbox.instantrefresh"):
            addon = catalog.find(f"addon[@id='{ident}']")
            package = f"{ident}/{ident}-{addon.attrib['version']}.zip"
            _, zip_bytes = read_http(base + package)
            _, digest = read_http(base + package + ".sha256")
            require(zip_bytes == (ROOT / package).read_bytes() and hashlib.sha256(zip_bytes).hexdigest() == digest.decode().strip(),
                    f"The live package or checksum differs from the tested release: {ident}")
    print(f"{'Live' if live else 'Local'} installation source passed: {url} -> {name} ({len(data)} bytes)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="also fetch the public GitHub Pages URL")
    parser.add_argument("--listing-only", action="store_true", help="skip dependency downloads for an offline listing check")
    args = parser.parse_args()
    check(args.live)
    if not args.live and not args.listing_only:
        from test_dependencies import check as check_dependencies
        from test_instant_refresh import check as check_refresh
        from test_maintenance import check as check_maintenance
        from test_video_stats import check as check_video_stats
        from test_redlight_players import check as check_players
        check_players()
        check_video_stats()
        check_maintenance()
        check_refresh()
        check_dependencies()
