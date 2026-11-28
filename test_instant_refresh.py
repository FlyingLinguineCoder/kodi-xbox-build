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
                component["watch_action"]()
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
    print("Packaged shortcut, movie/TV add and remove, isolated cache and reload, and cancel passed")


if __name__ == "__main__":
    check()
