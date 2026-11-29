# Kodi Xbox Build

Install the Nimbus Plus Xbox layout with three blades, 27 widget slots, and separate movie and TV watchlists.

## Install on Xbox Series X/S or Windows

Enter this address in Kodi File manager. The first character is `h`. Include the final slash.

```text
https://flyinglinguinecoder.github.io/kodi-xbox-build/
```

1. On Xbox, use the D-pad to move, **A** to select, and **B** to go back. From Kodi Home, select the **Settings** gear, then **File manager → Add source → <None>**. Clear the entire path field, enter the address above, and select **OK**. In the name field enter **Xbox Build**, then select **OK** to save.
2. Open **Xbox Build** in File manager. You should see **repository.kodixbox-0.2.3.zip**. Go to **Settings → System → Add-ons** and enable **Unknown sources**. In the same section choose **Update official add-ons from → Any repositories**. If the option is hidden, select the settings level at the bottom left until it reads **Standard** or higher. This setting applies to all installed repositories. The tested installation uses the built-in Kodi repository and Kodi Xbox Build.
3. Go to **Settings → Add-ons → Install from zip file → Xbox Build**. Select **repository.kodixbox-0.2.3.zip** and wait for the **Kodi Xbox Build** installation notification.
4. Select **Install from repository → Kodi Xbox Build → Program add-ons → Kodi Xbox Setup → Install**.
5. Open **Kodi Xbox Setup → Install components**. Install **MDBList Instant Refresh**, Nimbus Plus, Nimbus Plus Helper, TMDb Helper, MDBList Sync and Red Light. Confirm Kodi’s dependency prompts. In **Settings → Add-ons → My add-ons → Video add-ons → TMDb Helper**, verify the installed version is **6.22.7** for this release. Select Nimbus Plus in **Settings → Interface → Skin**.
6. Reopen the wizard and choose **Apply layout / Repair / reconfigure**. Select or create your own watchlists, or defer linking. Review the changes before applying them. The wizard saves a local restore point.

You can also download the [repository ZIP](https://raw.githubusercontent.com/FlyingLinguineCoder/kodi-xbox-build/main/repository.kodixbox-0.2.3.zip) and select it from storage using **Install from zip file**. GitHub's green **Code > Download ZIP** downloads the source tree; Kodi expects the repository ZIP linked above.

### Red Light movie and episode players

A fresh layout selects **Red Light - Source Select** for movies and episodes. The wizard installs the player locally, including when you defer watchlist setup. Red Light receives the movie or series TMDb ID and, for an episode, the season and episode numbers. Source Select requests manual source selection.

**Already installed or seeing only “Play with UPnP”?** Update **Kodi Xbox Build** and **Kodi Xbox Setup** to **0.2.3**. Enable TMDb Helper and Red Light under **Install components**, then open **Kodi Xbox Setup → Repair Red Light players**. Choose **Yes** to fill empty defaults, or **No** to restore only the missing file. You can inspect or change each choice under **TMDb Helper → Settings → Players**.

Setup keeps existing nonempty preferences, same-name custom files and reconfigured overrides. Reapplying a previously configured layout respects cleared defaults. **Kodi Xbox Setup → Roll back** undoes the latest repair or layout, preserving later player edits. The bundled definition comes from OldManJax’s Apache-2.0 collection. [Upstream definition](https://github.com/OldManJax/helperplayers/blob/d47894656471ee977c60b09627e76e65c28261a8/redlight.select.json)

### Hold X for video statistics

Applying the public Nimbus Plus layout installs `special://profile/keymaps/video_stats.xml` even if you defer watchlist setup. During fullscreen video playback, including Red Light playback, tap **X** for the playback OSD. Hold **X** for 700 milliseconds to open Player Process Info. Hold **X** again to close it.

On an existing installation, update **Kodi Xbox Build** and **Kodi Xbox Setup** to **0.2.3** through **Settings → Add-ons → Check for updates** in the left sidebar. Open **Kodi Xbox Setup → Apply layout / Repair / reconfigure → Repair Hold X for video statistics** to install or restore the file without reapplying widgets or linking accounts. Repair keeps an existing `video_stats.xml` and reloads Kodi’s keymaps. Home Hold Y and existing Ctrl+Y bindings stay in their own files.

An Xbox Series X tester confirmed the shortcut during playback with Nimbus Plus. The 0.2.2 installer still awaits Series X/S hardware testing. On Windows Kodi 22.0 RC2, Red Light 3.2.2 played a local video while the OSD and statistics actions were exercised. This release uses the publisher’s 3.2.2 package because its 3.2.0 ZIP was retired.

### Update from 0.2.0 and repair Trending Movies

In **Settings → Add-ons**, open the left sidebar and select **Check for updates**. Apply the updates to **Kodi Xbox Build** and **Kodi Xbox Setup**. Both should show **0.2.3**. In Nimbus Plus open **Kodi Xbox Setup → Apply layout / Repair / reconfigure → Repair Trending Movies only**. This switches the original Movies slot 2 to TMDb Helper’s weekly movie feed with unreleased titles hidden. It preserves other widgets, watchlist bindings, and custom routes. Fresh installs receive this route automatically.

**EZ Maintenance+** is optional. To install it, open **Kodi Xbox Setup → Install components → EZ Maintenance+ (optional)**. It appears under Program add-ons. The build packages peno64’s 2026.04.05.0 release with startup cleaning disabled. Scheduled cleaning defaults to zero days. The upstream utility can prompt when cache thresholds are exceeded. Cleaning requires your choice. Existing explicit settings are preserved. [Publisher source](https://github.com/peno64/script.ezmaintenanceplus)

### Enable or repair MDBList Instant Refresh

**Already using Instant Refresh 0.4.0?** Open **Settings → Add-ons → left sidebar → Check for updates**. If Kodi asks you to approve updates, open **Available updates → MDBList Instant Refresh → Update**. Verify **0.4.1** under **My add-ons → Program add-ons → MDBList Instant Refresh**. The existing Kodi Xbox Build repository supplies this update. Your current watchlist selections still apply.

Instant Refresh installs its Home shortcut when Kodi enables, updates or starts the add-on. It repairs the exact old public keymap in place and reloads Kodi’s keymaps immediately. On Home, highlight a movie or series and hold **Y** for **500 ms** to add or remove it from its watchlist. A short Y press keeps **FullScreen**. Existing Windows **Ctrl+Y** bindings and fullscreen **Hold X** keep their functions. An existing custom Home Y hold takes precedence. To retry shortcut installation, disable and re-enable Instant Refresh.

**First-time setup:** Install **MDBList Instant Refresh** under **Kodi Xbox Setup → Install components**. Open **Apply layout / Repair / reconfigure → Select or create my two lists** and enter your own MDBList API key when prompted. Once you confirm the layout, setup discovers the two widget containers. A watchlist change refreshes the matching movie or TV widget.

Windows x64 Kodi 22.0 RC2 loaded the repaired mapping during a running 0.4.0-to-0.4.1 upgrade. Physical Hold Y on Xbox Series X/S awaits device testing. Kodi 21.3 and 22 ignore joystick blocks with an empty controller profile. [Kodi controller mapper](https://github.com/xbmc/xbmc/blob/d686683a55d/xbmc/input/keymaps/joysticks/JoystickMapper.cpp)

### If Kodi says it couldn't retrieve directory information

Highlight **Xbox Build** in File manager and open its context menu (Menu button on Xbox or **C** on a Windows keyboard). Choose **Edit source**. Select the path, clear it completely, and re-enter the address above. A space before `https` causes Kodi to reject the protocol before it contacts the server. Selecting **Add anyway** saves the invalid path. After saving the correction, reopen the source and check for the ZIP. If the clean address still fails, check whether Kodi can reach another HTTPS source from the same device.

Use your own accounts for MDBList, subtitles and playback services. On a configured movie or TV series, hold **Y** on Home to change watchlist membership. Rerun the wizard to repair the bindings or roll back the last layout change. Kodi profiles can share installed skin files; use a separate installation when preserving an existing setup.

### If TMDb Helper reports a dependency error or shows version 5.4.16

Choose **Any repositories** as described in step 2. Open **Settings → Add-ons**, press left to open the sidebar, then select **Check for updates**. After the refresh, retry TMDb Helper in the wizard. If 5.4.16 is already installed, open **Install from repository → Kodi Xbox Build → Video add-ons → TMDb Helper → Versions** and select **6.22.7** from **Kodi Xbox Build**. InfoTagger **0.1.0** installs as a dependency. You can use the repository ZIP you already installed.

## Version 0.1.0

The repository fetches third-party components from their publishers. The installer has passed a clean local installation rehearsal using the Nimbus Plus renderer, including list migration and rollback. Physical Xbox controller behavior and live account authorization await on-device verification.

## Installation checks for releases

Run `python test_install_source.py` on each proposed change. It checks the listing, bootstrap, all repository SHA-256 files, every advertised add-on and the component choices read directly from the packaged wizard. It follows required imports through the build and official Omega/Piers catalogs, checks minimum versions against the bundled Kodi APIs, and compares the downloadable ZIP manifests with their indexes. Use `--listing-only` for the offline listing check. After deployment, `python test_install_source.py --live` checks the public address, ZIP, and all five live catalogs and digests. GitHub Actions runs the proposed-release checks on pull requests and main, and the live check on main.

For every release, follow the install steps on a fresh Windows installation and a separate Xbox Series X/S. Install the wizard, TMDb Helper and every offered component. Record the installed versions of TMDb Helper and its dependencies in STATUS.md and the handoff. Mark unavailable hardware as pending.

| Repository version | Platform | Result |
| --- | --- | --- |
| 0.2.3 | Windows x64, Kodi 22.0 RC2 | A fresh public installation enabled all eleven components. After applying the layout, TMDb Helper 6.22.7 launched Red Light 3.2.2 in Source Select mode for a movie and an episode. Repeat setup, custom overrides, repair and rollback also passed. |
| 0.2.3 | Xbox Series X/S and playback services | Console validation and playback from an authenticated source remain pending. |
| 0.2.2 | Windows x64, Kodi 22.0 RC2 | Installed all eleven components from a fresh profile, restored the missing keymap, and opened and closed Player Process Info during Red Light 3.2.2 playback of a local test video. |
| 0.2.2 | Xbox Series X/S | The owner verified the shortcut on Series X. Installer hardware testing is pending. |
| 0.2.1 | Windows x64, Kodi 22.0 RC2 | Clean public install of all eleven components. EZ Maintenance+ opened with both automatic cleaning settings off. The targeted repair preserved the other Nimbus widgets. After a cold restart, the weekly route returned 18 titled entries with no reported `get_response` exception. |
| 0.2.1 | Xbox Series X/S | Pending. A separate test console was unavailable. |
| 0.1.0, November 28, 2026 catalog | Windows x64, Kodi 21.3 and 22.0 RC2 | Each fresh install browsed the public source, installed the ZIP and wizard, and enabled all nine components. Both installed TMDb Helper 6.22.7, InfoTagger 0.1.0, Jurialmunkey Common 0.2.39, QRCode 6.1.0+matrix.3 and Addon Signals 0.0.6+matrix.1. |
| 0.1.0 | Xbox Series X/S | Pending. A separate test console was unavailable. |

The Windows 21.3 control run with the default repository preference installed TMDb Helper 5.4.16 and InfoTagger 0.0.8. See the [release status](STATUS.md) and [test handoff](HANDOFF.md).
