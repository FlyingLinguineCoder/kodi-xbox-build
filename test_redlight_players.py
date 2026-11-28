"""Exercise the player shipped in the advertised wizard using an isolated profile."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from urllib.parse import parse_qsl, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from test_dependencies import ROOT, WIZARD


def check():
    version = ET.parse(ROOT / "addons.xml").find(f"addon[@id='{WIZARD}']").get("version")
    with TemporaryDirectory() as tmp, ZipFile(ROOT / WIZARD / f"{WIZARD}-{version}.zip") as archive:
        root = Path(tmp)
        archive.extractall(root)
        resources = root / WIZARD / "resources"
        payload = (resources / "redlight.select.json").read_bytes()
        assert hashlib.sha256(payload).hexdigest() == "295c756396c9677d4a90bc96c50b9c092e34b29819f43e197d5869c2e85f5fde"
        assert "Apache License" in (resources / "helperplayers-LICENSE.txt").read_text()
        assert "OldManJax/helperplayers" in (resources / "helperplayers-NOTICE.txt").read_text()
        player = json.loads(payload)
        for kind in ("movie", "episode"):
            route = urlsplit(player["play_" + kind].format(tmdb=123, season=2, episode=3))
            assert (route.scheme, route.netloc) == ("plugin", "plugin.video.redlight")
            query = dict(parse_qsl(route.query))
            expected = dict(mode="playback.media", media_type=kind, tmdb_id="123", autoplay="false")
            if kind == "episode":
                expected.update(season="2", episode="3", playcount="0")
            assert query == expected
        with patch.object(sys, "path", [str(root / WIZARD), *sys.path]), patch.dict(sys.modules):
            for name in ("redlight_players", "profile_store"):
                sys.modules.pop(name, None)
            from redlight_players import DEFAULTS, RedLightPlayers
            from profile_store import Install
            values = {"other": "keep"}
            addon = Mock()
            addon.getSetting.side_effect = lambda k: values.get(k, "")
            addon.setSetting.side_effect = values.__setitem__
            p = RedLightPlayers(root / "helper", addon, payload)
            inst = Install(None, {}, root / "steps", None, lambda: p)
            def repair():
                return inst.repair_players(p, p.plan(True, repair=True))
            assert repair() and p.target.read_bytes() == payload and values == {"other": "keep", **DEFAULTS}
            stamp = p.target.stat().st_mtime_ns
            assert not repair() and p.target.stat().st_mtime_ns == stamp and len(inst.checkpoints()) == 1
            values["default_player_movies"] = "custom.json play_movie"
            p.target.write_bytes(b"user edited definition")
            inst.undo()
            assert p.target.read_bytes() == b"user edited definition" and not repair()
            assert values == {"other": "keep", "default_player_movies": "custom.json play_movie", "default_player_episodes": ""}
            p.target.unlink()
            p.override.parent.mkdir()
            p.override.write_bytes(b"user override")
            assert repair() and p.target.read_bytes() == payload and not values["default_player_episodes"]
            inst.undo()
            assert not p.target.exists() and p.override.read_bytes() == b"user override"
            p.override.unlink()
            (p.directory / "settings.xml").write_text('<settings><setting id="default_player_episodes"></setting></settings>')
            assert p.plan(True)["fields"] == []
            def fail_once(key, value):
                if key == "default_player_episodes" and value:
                    raise ValueError("simulated preference write failure")
                values[key] = value
            addon.setSetting.side_effect = fail_once
            try:
                repair()
            except ValueError:
                pass
            else:
                raise AssertionError("Expected the simulated failure")
            assert not p.target.exists() and not inst.checkpoints() and values["other"] == "keep"
    print("Red Light definition, two Source Select routes, preservation, repair and rollback passed")


if __name__ == "__main__":
    check()
