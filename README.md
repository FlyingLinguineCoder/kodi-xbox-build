# Kodi Xbox Build

Install the Nimbus Plus Xbox layout with three blades, 27 widget slots, and separate movie and TV watchlists.

## Install on Xbox Series X/S or Windows

Enter this address in Kodi File manager. The first character is `h`. Include the final slash.

```text
https://flyinglinguinecoder.github.io/kodi-xbox-build/
```

1. On Xbox, use the D-pad to move, **A** to select, and **B** to go back. From Kodi Home, select the **Settings** gear, then **File manager → Add source → <None>**. Clear the entire path field, enter the address above, and select **OK**. In the name field enter **Xbox Build**, then select **OK** to save.
2. Open **Xbox Build** in File manager. You should see **repository.kodixbox-0.1.0.zip**. Return to **Settings → System → Add-ons** and enable **Unknown sources** if prompted.
3. Go to **Settings → Add-ons → Install from zip file → Xbox Build**. Select **repository.kodixbox-0.1.0.zip** and wait for the **Kodi Xbox Build** installation notification.
4. Select **Install from repository → Kodi Xbox Build → Program add-ons → Kodi Xbox Setup → Install**.
5. Open **Kodi Xbox Setup > Install components**. Install Nimbus Plus, Nimbus Plus Helper, TMDb Helper, MDBList Sync and Red Light. Select Nimbus Plus in **Settings > Interface > Skin**.
6. Reopen the wizard and choose **Apply layout / Repair / reconfigure**. Select or create your own watchlists, or defer linking. Review the changes before applying them. The wizard saves a local restore point.

You can also download the [repository ZIP](https://raw.githubusercontent.com/FlyingLinguineCoder/kodi-xbox-build/main/repository.kodixbox-0.1.0.zip) and select it from storage using **Install from zip file**. GitHub's green **Code > Download ZIP** downloads the source tree; Kodi expects the repository ZIP linked above.

### If Kodi says it couldn't retrieve directory information

Highlight **Xbox Build** in File manager and open its context menu (Menu button on Xbox or **C** on a Windows keyboard). Choose **Edit source**. Select the path, clear it completely, and re-enter the address above. A space before `https` causes Kodi to reject the protocol before it contacts the server. Selecting **Add anyway** saves the invalid path. After saving the correction, reopen the source and check for the ZIP. If the clean address still fails, check whether Kodi can reach another HTTPS source from the same device.

Use your own accounts for MDBList, subtitles and playback services. On a configured movie or TV series, hold **Y** on Home to change watchlist membership. Rerun the wizard to repair the bindings or roll back the last layout change. Kodi profiles can share installed skin files; use a separate installation when preserving an existing setup.

## Version 0.1.0

The repository fetches third-party components from their publishers. The installer has passed a clean local installation rehearsal using the Nimbus Plus renderer, including list migration and rollback. Physical Xbox controller behavior and live account authorization await on-device verification.

## Installation checks for releases

Run `python test_install_source.py` on a proposed change and `python test_install_source.py --live` after GitHub Pages deploys. The checks read the installation address from this guide, verify the ZIP that Kodi's directory parser can see, and validate the repository manifest and checksum. GitHub Actions runs these checks on pull requests and updates to main.

For a release, also open the published source in File manager on a clean Windows Kodi profile and an Xbox Series X/S, select the ZIP through **Install from zip file**, and confirm **Kodi Xbox Build** appears under **Install from repository**. Record the Kodi version, platform and outcome for each test.

| Repository version | Platform | Result |
| --- | --- | --- |
| 0.1.0 | Windows, Kodi 21.3 and 22.0 RC2 | File manager displayed the published ZIP. Selecting it through **Install from zip file** installed and enabled the repository. |
| 0.1.0 | Xbox Series X/S | Physical console verification pending. |
