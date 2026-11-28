# Installation status

## Version 0.2.3 · Red Light player integration

Windows x64 Kodi 22.0 RC2 loaded the packaged wizard with TMDb Helper 6.22.7 and Red Light 3.2.2 in an isolated portable profile. Applying the layout with watchlists deferred installed OldManJax’s Source Select definition. TMDb Helper’s own discovery and default-selection queue returned exactly one matching movie action and one episode action. Both requested manual source selection. Red Light’s shipped router and source-preparation code accept both URLs.

Two successive layout applications and rollbacks passed. The dedicated repair filled an empty episode default while retaining a custom movie default. Repeating repair preserved the file timestamp and checkpoint count. A later preference change and edited player file survived rollback. A separate reconfigured player retained precedence over a restored base definition.

The live HTTPS installation passed on a second, fresh Windows x64 Kodi 22.0 RC2 profile. Kodi browsed the public File manager source, installed repository.kodixbox 0.2.3 through the ZIP picker, installed Kodi Xbox Setup 0.2.3, and enabled all eleven components. After the initial layout, Kodi opened one movie and one episode through TMDb Helper. Its native script runner invoked Red Light’s `playback.media` with `autoplay=false` in both cases. The movie carried its TMDb ID and the episode carried its series TMDb ID, season and episode. The dedicated repair had never run on this profile. The published bootstrap, wizard ZIP, five catalogs and SHA-256 checks passed. [Release workflow](https://github.com/FlyingLinguineCoder/kodi-xbox-build/actions/runs/46195641048)

The prepublication HTTP loopback test stopped at its catalog checksum fetch. The production HTTPS source completed the same installation workflow. Authenticated source listing, sustained provider playback and Xbox Series X/S installation and playback remain unverified.

## Version 0.2.2 · Hold X for video statistics

On Windows x64 Kodi 22.0 RC2 with Nimbus Plus, the staged wizard installed the fullscreen X mapping with watchlists deferred. The targeted repair restored the missing file. Repeating repair preserved its modification time and the other keymaps. Red Light 3.2.2 played a generated local video through its playback plugin. Kodi’s OSD opened, and invoking Player Process Info twice opened and closed the overlay. These Windows checks invoked Kodi actions programmatically.

The publisher retired its Red Light 3.2.0 ZIP. The catalog now points to the publisher’s 3.2.2 at the same official source. All three imports and the 549 existing setting definitions kept their IDs, types and defaults. A nondefault setting survived the Windows upgrade test. The 27-widget layout and Instant Refresh package match 0.2.1.

A fresh Windows Kodi 22.0 RC2 profile also browsed the live GitHub Pages source, installed the 0.2.2 ZIP and wizard, and enabled all eleven components. The optional MDBList Scrobbler install prompt timed out once and succeeded after restarting the same profile. The downloaded wizard applied the mapping, restored a missing file, and repeated repair without rewriting it. During playback through Red Light 3.2.2, Kodi opened the OSD and opened and closed Player Process Info.

The owner confirmed the Hold X shortcut on a real Xbox Series X running Nimbus Plus. The 0.2.2 installer and repair still await physical Xbox Series X/S testing. The Windows playback test used local media without a provider account.

## Version 0.2.1 · November 28, 2026

A clean Windows x64 installation of Kodi 22.0 RC2 (21.90.902) browsed the public HTTPS source in File manager, installed the 0.2.1 repository ZIP through **Install from zip file**, installed Kodi Xbox Setup 0.2.1, and enabled all eleven offered components.

| Check | Observed result |
| --- | --- |
| Trending Movies on a fresh layout | Nimbus Plus 0.2.11 and its 0.1.01 helper rendered the weekly TMDb movie route in Movies slot 2, container 22012. |
| Repair on an existing layout | The test put the 0.2.0 route back into the test profile and ran the shipped **Repair Trending Movies only** action. A comparison of every managed file and Nimbus widget row found only the selected path changed. Repeating the repair was also tested. |
| Restart | The repaired row and XML survived a full Kodi restart. TMDb Helper 6.22.7 returned 18 titled entries. The startup log contained zero occurrences of the reported `get_response` exception. |
| Optional EZ Maintenance+ | Selected by name in the wizard. Kodi enabled 2026.04.05.0+kxb.1 with Requests 2.31.0 installed. The utility opened its eight-entry main menu. Fresh settings were `startup.cache=false` and `autoCleanDays=0`. The test opened no cleaning commands. |
| Packaging | The Omega and Piers checks each resolved 27 add-ons and platform components. The release check compared 34 package manifests and their imports. The public bootstrap and five live catalog checks passed. |
| Xbox Series X/S | Pending. No separate test console was available. |

The clean install resolved InfoTagger 0.1.0, QRCode 6.1.0+matrix.3, Addon Signals 0.0.6+matrix.1 and Jurialmunkey Common 0.2.39. Public MDBList Instant Refresh installed as 0.4.0. The runtime test used a portable Kodi profile with no linked watchlists. The Nimbus layout test supplied the wizard dialog choices automatically.

November 28, 2026 · repository 0.1.0 · TMDb Helper 6.22.7

| Check | Result |
| --- | --- |
| Clean Windows x64, Kodi 21.3 Omega | Passed the File manager browse, Install from zip file, wizard installation, and installation of all five core and four optional components. |
| Clean Windows x64, Kodi 22.0 RC2 Piers | Passed the same sequence from an empty portable profile. |
| Windows 21.3 control with default repository preference | The wizard installed stock TMDb Helper 5.4.16 and InfoTagger 0.0.8. The documented **Any repositories** setting selected the build's versions. |
| Xbox Series X/S | Pending. A separate physical test console was unavailable. |

On both successful runs Kodi's database showed only the stock repository and Kodi Xbox Build enabled. It recorded TMDb Helper 6.22.7, InfoTagger 0.1.0 and Jurialmunkey Common 0.2.39 from Kodi Xbox Build, and QRCode 6.1.0+matrix.3 and Addon Signals 0.0.6+matrix.1 from the stock repository.

Both installs enabled Kodi Xbox Setup 0.1.0, Nimbus Plus 0.2.11, Nimbus Plus Helper 0.1.01, TMDb Helper 6.22.7, MDBList Sync 1.1.4, Red Light 3.2.0, CocoScrapers 1.0.45, WeTrakr 1.3.10, OpenSubtitles.com 1.0.90 and MDBList Scrobbler 1.3.17. Playback, account sign-in and controller behavior were outside this installation test.

The dependency check resolved 25 add-ons and platform components for each Kodi version and compared 32 distinct downloadable package manifests against their indexes. All eight published SHA-256 files matched. The InfoTagger catalog entry retains the upstream provider, license and source, and Kodi downloads its ZIP from the publisher.
