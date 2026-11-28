"""Verify the shipped fullscreen X mapping and exercise repair on an isolated profile."""
import importlib.util
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from test_dependencies import ROOT, WIZARD


def check():
    version = ET.parse(ROOT / "addons.xml").find(f"addon[@id='{WIZARD}']").get("version")
    with TemporaryDirectory() as directory, ZipFile(ROOT / WIZARD / f"{WIZARD}-{version}.zip") as archive:
        profile = Path(directory)
        archive.extractall(profile)
        wizard_dir = profile / WIZARD
        payload = archive.read(f"{WIZARD}/resources/video_stats.xml")
        keymap = ET.fromstring(payload)
        window, = keymap
        controller, = window
        assert keymap.tag == "keymap" and (window.tag, window.attrib) == ("FullscreenVideo", {})
        assert (controller.tag, controller.attrib) == ("joystick", {"profile": "game.controller.default"})
        assert [(b.tag, b.attrib, b.text) for b in controller] == [
            ("x", {}, "OSD"), ("x", {"holdtime": "700"}, "PlayerProcessInfo")]
        kodi, addon, gui, vfs = Mock(), Mock(), Mock(), Mock()
        kodi.getSkinDir.return_value = "skin.nimbus"
        kodi.getCondVisibility.return_value = False
        addon.Addon.return_value.getAddonInfo.side_effect = {"path": str(wizard_dir), "profile": str(profile / "setup")}.get
        vfs.translatePath.side_effect = lambda p: str(p).replace("special://profile/", str(profile) + "/").replace("special://skin/", str(profile / "skin") + "/")
        modules = dict(xbmc=kodi, xbmcaddon=addon, xbmcgui=gui, xbmcvfs=vfs)
        with patch.dict(sys.modules, modules), patch.object(sys, "path", [str(wizard_dir), *sys.path]):
            sys.modules.pop("profile_store", None)
            spec = importlib.util.spec_from_file_location("test_wizard", wizard_dir / "default.py")
            wizard = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(wizard)
            paths = wizard.files()
            target = profile / "keymaps/video_stats.xml"
            assert paths["video_stats"] == target
            target.parent.mkdir()
            # Keep the shipping Home mapping, plus a user's keyboard and context bindings.
            home = ET.fromstring(wizard.KEYMAP)
            assert home.findtext("./Home/joystick/y[@holdtime='500']") == "RunScript(script.kodixbox.instantrefresh,watchlist)"
            owned = {paths["keymap"]: wizard.KEYMAP,
                     target.parent / "nimbus_home_context.xml": b'<keymap><Home><keyboard><y mod="ctrl">ContextMenu</y></keyboard></Home></keymap>',
                     target.parent / "custom.xml": b"<keymap><global><joystick><b>Back</b></joystick></global></keymap>"}
            for path, data in owned.items():
                path.write_bytes(data)
            assert wizard.install_video_stats(paths) and target.read_bytes() == payload
            assert not wizard.install_video_stats(paths)
            assert not wizard.install_keymap(paths["keymap"], b"other")
            target.unlink()
            database = wizard.NimbusDB(profile / "addon_data/script.nimbus.helper/cpath_cache.db")
            database.write({"rows": {"tvshow.widget.2": ["custom", "title", "type", "label"]}, "order": "custom"})
            database.db.close()
            wizard.D.select.side_effect = lambda title, options: options.index("Repair Hold X for video statistics")
            wizard.configure()
            assert target.read_bytes() == payload
            stamp = target.stat().st_mtime_ns
            wizard.configure()
            assert target.read_bytes() == payload and target.stat().st_mtime_ns == stamp
            target.write_bytes(owned[paths["keymap"]])
            wizard.configure()
            assert target.read_bytes() == owned[paths["keymap"]]
            assert set(target.parent.iterdir()) == {*owned, target}
            assert all(p.read_bytes() == data for p, data in owned.items())
            kodi.executebuiltin.assert_called_with("Action(reloadkeymaps)", True)
    print("Fullscreen tap/hold X, Home hold Y, Ctrl+Y preservation and repeat repair passed")


if __name__ == "__main__":
    check()
