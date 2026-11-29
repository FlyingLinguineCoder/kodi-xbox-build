"""Exercise the shipped Home shortcut against isolated movie and TV bindings."""
from contextlib import ExitStack
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from test_dependencies import ROOT, WIZARD, wizard_choices, RAW

COMPONENT = "script.kodixbox.instantrefresh"


def check_service(directory, component_dir, manifest, kodi, vfs, legacy):
    """Run the packaged service through its real entry point with Kodi API doubles."""
    point = manifest.find("extension[@point='xbmc.service']")
    service = (component_dir / point.attrib["library"]).read_bytes()
    keys = directory / "keymaps"
    master = directory / "master/keymaps"
    keys.mkdir()
    vfs.translatePath.side_effect = {"special://profile/keymaps/": str(keys),
                                     "special://masterprofile/keymaps/": str(master)}.__getitem__
    kodi.getCondVisibility.return_value = False
    run = lambda: exec(service, {"__name__": "__main__"})
    target = keys / "zz_kodixbox_setup.xml"
    ctrl = keys / "keyboard.xml"
    action = f"RunScript({COMPONENT},watchlist)"
    ctrl.write_bytes(f'<keymap><Home><keyboard><y mod="ctrl">{action}</y></keyboard></Home></keymap>'.encode())
    others = {ctrl: ctrl.read_bytes(), keys / "video_stats.xml": b"<keymap><FullscreenVideo/></keymap>",
              keys / "nimbus_home_context.xml": b'<keymap><Home><remote><menu>ContextMenu</menu></remote></Home></keymap>'}
    for p,data in others.items():
        p.write_bytes(data)
    run()
    xml = ET.parse(target).getroot()
    home, = xml
    joystick, = home
    assert xml.tag == "keymap" and home.tag == "Home" and joystick.tag == "joystick"
    assert joystick.attrib == {"profile": "game.controller.default"}
    assert [(b.tag,b.attrib,b.text) for b in joystick] == [
        ("y", {}, "FullScreen"), ("y", {"holdtime":"500"}, action)]
    full = target.read_bytes()
    kodi.executebuiltin.assert_called_once_with("Action(reloadkeymaps)", True)
    target.write_bytes(legacy)
    kodi.reset_mock()
    run()
    stamp = target.stat().st_mtime_ns
    run()
    assert target.read_bytes() == full and target.stat().st_mtime_ns == stamp
    kodi.executebuiltin.assert_called_once_with("Action(reloadkeymaps)", True)
    assert set(keys.glob("*.xml")) == set(others) | {target}
    assert all(p.read_bytes() == data for p,data in others.items())
    assert ET.parse(ctrl).findtext("./Home/keyboard/y[@mod='ctrl']") == action

    # Preserve a customized wizard file, including a user's short press.
    def custom(button):
        return ('<keymap><Home><joystick profile="game.controller.default">'+button+'</joystick></Home></keymap>').encode()
    tap = custom("<y>Info</y>")
    target.write_bytes(tap)
    run()
    alternate = keys / "script.kodixbox.instantrefresh.xml"
    buttons = ET.parse(alternate).findall("Home/joystick/y")
    assert len(buttons) == 1 and buttons[0].attrib == {"holdtime":"500"} and buttons[0].text == action
    assert target.read_bytes() == tap
    # A user-provided hold wins, even if it was added later or lives in the master profile.
    master.mkdir(parents=True)
    existing = master / "custom.xml"
    held = custom('<Y holdtime="500">ContextMenu</Y>')
    existing.write_bytes(held)
    run()
    assert target.read_bytes() == tap and existing.read_bytes() == held and not alternate.exists()
    existing.unlink()
    target.write_bytes(legacy)
    kodi.getCondVisibility.return_value = True
    kodi.reset_mock()
    run()
    assert target.read_bytes() == legacy
    kodi.executebuiltin.assert_not_called()
    kodi.getCondVisibility.return_value = False
    return action


def check():
    catalog = ET.parse(ROOT / "addons.xml")
    def package(ident):
        addon = catalog.find(f"addon[@id='{ident}']")
        return ZipFile(ROOT / ident / (ident + "-" + addon.attrib["version"] + ".zip"))

    wizard = catalog.find(f"addon[@id='{WIZARD}']")
    assert COMPONENT in wizard_choices((wizard, RAW))
    with package(WIZARD) as archive:
        profile_store = {}
        exec(archive.read(WIZARD + "/profile_store.py"), profile_store)
        keymap = ET.fromstring(profile_store["KEYMAP"])
        assert keymap.findtext("Home/joystick/y[@holdtime='500']") == f"RunScript({COMPONENT},watchlist)"
    with TemporaryDirectory() as tmp, package(COMPONENT) as archive, ExitStack() as stack:
        directory = Path(tmp)
        archive.extractall(directory)
        stack.enter_context(patch.object(sys, "path", [str(directory / COMPONENT), *sys.path]))
        kodi, gui = Mock(), Mock()
        stack.enter_context(patch.dict(sys.modules, xbmc=kodi, xbmcgui=gui, xbmcaddon=Mock(), xbmcvfs=Mock()))
        component = {"__name__": "test_component"}
        exec(archive.read(COMPONENT + "/default.py"), component)
        action = check_service(directory, directory / COMPONENT, ET.parse(directory / COMPONENT / "addon.xml"),
                               kodi, sys.modules["xbmcvfs"], profile_store["KEYMAP"])
        # Both controller and keyboard invoke this same public script entry point.
        script, argument = action.removeprefix("RunScript(").removesuffix(")").split(",")
        assert script == COMPONENT
        stack.enter_context(patch.object(sys, "argv", [script, argument]))
        kodi.reset_mock()
        client = Mock()
        cache = directory / "database_07"
        cache.mkdir()
        database = cache / "ItemContainer.db"
        db = sqlite3.connect(database)
        stack.callback(db.close)
        db.execute("CREATE TABLE simplecache(id TEXT PRIMARY KEY)")
        widget = directory / "widgets.xml"
        widget.write_text('<root>' + ''.join(
            f'<include content="widget"><param name="list_id" value="{control}"/>'
            f'<param name="content_path" value="plugin://plugin.video.themoviedb.helper/?info=mdblist_userlist'
            f'&amp;list_id={ident}&amp;tmdb_type={media}$INFO[Window(Home).Property(nimbus.widget_reload.{control})]"/></include>'
            for ident, media, control in ((11, "movie", 401), (22, "tv", 402))) + '</root>')
        (directory / "watchlists.json").write_text(json.dumps({"movie": 11, "tv": 22}))
        component.update(config_dir=lambda: directory, watch_files=lambda: [widget],
                         Client=lambda key: client, path=lambda location: directory)
        keys = ["ListMDbListCustom_11_movie_limit_20", "ListMDbListCustom_22_tv_limit_20"]
        for index, (media, kind, ident) in enumerate((("movie","movie",11), ("tvshow","show",22))):
            kodi.getInfoLabel.side_effect = {"ListItem.DBType":media,"ListItem.UniqueID(tmdb)":"71"}.get
            for present in (True, False):
                db.executemany("INSERT OR IGNORE INTO simplecache VALUES (?)", [(key,) for key in keys])
                db.commit()
                gui.reset_mock()
                gui.Dialog.return_value.select.return_value = 0
                client.member.return_value = present
                component["main"]()
                client.change.assert_called_with(ident, kind, 71, present)
                label = gui.Dialog.return_value.select.call_args.args[1][0]
                assert label == ("Remove from watchlist" if present else "Add to watchlist")
                signal, = gui.Window.return_value.setProperty.call_args_list
                assert signal.args[0] == f"nimbus.widget_reload.{401 + index}"
                assert db.execute("SELECT id FROM simplecache").fetchall() == [(keys[1-index],)]
        client.reset_mock()
        gui.reset_mock()
        gui.Dialog.return_value.select.return_value = 1
        component["watch_action"]()
        client.change.assert_not_called()
        gui.Window.return_value.setProperty.assert_not_called()
        kodi.executebuiltin.assert_not_called()
    print("Automatic Home Y install, migration, idempotence, custom maps, Ctrl+Y, movie/TV actions and targeted refresh passed")


if __name__ == "__main__":
    check()
