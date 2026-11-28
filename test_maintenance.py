"""Check the shipped maintenance defaults, weekly widget and surgical upgrade."""
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZipFile

from test_dependencies import RAW, ROOT, WIZARD, wizard_groups

ROUTE = "plugin://plugin.video.themoviedb.helper/?info=trending_week&tmdb_type=movie&hide_unaired=true"
EZ = "script.ezmaintenanceplus"


def check():
    catalog = ET.parse(ROOT / "addons.xml")
    def package(ident):
        version = catalog.find(f"addon[@id='{ident}']").attrib["version"]
        return ZipFile(ROOT / ident / f"{ident}-{version}.zip")
    core, optional = wizard_groups((catalog.find(f"addon[@id='{WIZARD}']"), RAW))
    assert EZ in optional and EZ not in core, "EZ Maintenance+ must be an optional wizard choice"
    with package(EZ) as archive:
        settings = ET.fromstring(archive.read(EZ + "/resources/settings.xml"))
        for key, value in (("startup.cache", "false"), ("autoCleanDays", "0")):
            assert settings.find(f".//setting[@id='{key}']").attrib["default"] == value
    with TemporaryDirectory() as directory, package(WIZARD) as archive:
        root = Path(directory)
        archive.extractall(root)
        layout_path = WIZARD + "/resources/layout.json"
        current = json.loads(archive.read(layout_path))
        with ZipFile(ROOT / WIZARD / f"{WIZARD}-0.2.0.zip") as old:
            previous = json.loads(old.read(layout_path))
        target, = [w for b in previous["blades"] for w in b["widgets"] if w["container"] == 22012]
        legacy = target["route"]
        assert "most-watched-week" in legacy
        target["route"] = ROUTE
        assert current == previous
        sys.path.insert(0, str(root / WIZARD))
        try:
            from profile_store import NimbusDB
            repair = importlib.import_module("trending_repair").repair
            db = NimbusDB(root / "nimbus.db")
            key = target["setting"]
            other = ["custom", "custom header", "type", "label"]
            db.write({"rows": {key: [legacy, *other[1:]], "other": other}, "order": "custom"})
            xml = root / "widgets.xml"
            body = ('<includes><!-- keep --><include content="row"><param name="list_id" value="22012"/>'
                    '<param name="content_path" value="$VAR[bridge]' + escape(legacy) +
                    '$INFO[reload]"/></include><include content="other"/></includes>')
            xml.write_bytes(body.encode())
            assert repair(db, xml, current)
            assert not repair(db, xml, current)
            assert db.snapshot([key, "other"]) == {
                "rows": {key: [ROUTE, *other[1:]], "other": other}, "order": "custom"}
            assert xml.read_bytes() == body.replace(escape(legacy), escape(ROUTE)).encode()
            db.write({"rows": {key: other}, "order": "custom"})
            assert not repair(db, xml, current)
            assert db.snapshot([key])["rows"][key] == other
            db.db.close()
        finally:
            sys.path.pop(0)
    print("Weekly movie route, other 26 widgets, targeted repair and EZ defaults passed")


if __name__ == "__main__":
    check()
