# Installation test handoff

## Version 0.2.3 · Red Light player acceptance

For an existing installation, update the repository and wizard to 0.2.3, enable TMDb Helper and Red Light, and choose **Kodi Xbox Setup → Repair Red Light players**. Fresh installations receive both defaults with the first layout.

For each release, run `python test_install_source.py` before publication and repeat with `--live` afterward. In a disposable Windows Kodi profile, apply the layout with both defaults empty. Verify Red Light - Source Select separately for a movie and an episode. Confirm both request source selection and the episode carries its season and episode numbers. Repeat layout and repair, exercise an existing custom default and reconfigured copy, edit a preference after repair, then roll back. Verify other widgets, keymaps and accounts remain intact. Both staged tests and a fresh public Windows install passed. Kodi dispatched movie and episode playback to Red Light immediately after layout setup. Results are recorded in [STATUS.md](STATUS.md).

On a separate Xbox Series X/S and an authorized playback account, select a source for one movie and one episode, start each stream, then verify the controller shortcuts during playback.

## Version 0.2.2 · Hold X for video statistics

The 0.2.2 live Windows installation and Red Light playback checks passed, including repair of a missing mapping. Existing users can install the mapping through **Apply layout / Repair / reconfigure → Repair Hold X for video statistics**. The full layout also installs it when watchlist setup is deferred. Repeat release checks cover the fullscreen X actions, the existing Home Hold Y binding, custom keymaps, missing-file repair and repeat repair. Check the controller from fullscreen playback on the next available Series X/S test installation. [Windows results and hardware coverage](STATUS.md)

## Version 0.2.1 · November 28, 2026

The public source serves `repository.kodixbox-0.2.1.zip`. Windows x64 Kodi 22.0 RC2 completed a clean install, opened optional EZ Maintenance+ with startup and scheduled cleaning disabled, and returned 18 titled entries from the repaired Trending Movies route after a cold restart. A separate Series X/S test remains pending. [Windows test results](STATUS.md)

For each release, install EZ Maintenance+ by name from the wizard in an isolated profile. Open its main menu and check the effective defaults for `startup.cache` and `autoCleanDays`. For Trending Movies, apply the fresh preset, reinstate the legacy route in the test copy, run **Repair Trending Movies only**, compare the other Nimbus files and database rows, and restart Kodi. Check the weekly movie directory and its startup log.

The November 28, 2026 repair added InfoTagger 0.1.0 to the existing TMDb catalog. Its SHA-256 is `92041a6a064e294801181b0c98148ab98bc2b6ecd1a9bce51e500b963c84dc1b`. Kodi reads the new catalog on repository refresh. The bootstrap and wizard remain at 0.1.0.

Clean Windows Kodi 21.3 and 22.0 RC2 each installed the public ZIP, setup wizard and all nine choices. Both installed TMDb Helper 6.22.7, InfoTagger 0.1.0, Jurialmunkey Common 0.2.39, QRCode 6.1.0+matrix.3 and Addon Signals 0.0.6+matrix.1. Xbox Series X/S hardware testing is pending. [Full results](STATUS.md)

## Repeat for each release

1. Run `python test_install_source.py` from the public checkout. The test follows the directories in the actual bootstrap and reads the component choices in the actual wizard ZIP. Keep the Windows platform manifest data in `kodi-platforms.json` aligned with the official releases under test.
2. After publishing, run `python test_install_source.py --live` against the main revision. Check that the live directory, bootstrap, indexes and digest files all agree.
3. On a fresh Windows installation and a separate Xbox test installation, follow the README using only Kodi's stock repository and Kodi Xbox Build. Select **Any repositories**. Install the wizard, TMDb Helper, the other core components and all optional components. Check the installed versions and origins. A listed or downloadable ZIP is only the first step.
4. Record the platform, Kodi version, actual package versions, any failures and untested platforms in the release status, README and shared handoff. Keep logs, account data and user profiles local.
