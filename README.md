# Kodi Xbox Build

Install the Nimbus Plus Xbox layout with three blades, 27 widget slots, and separate movie and TV watchlists.

## Install from GitHub

1. Open **Settings > File manager > Add source** in Kodi. Enter **https://flyinglinguinecoder.github.io/kodi-xbox-build/** and name it **Xbox Build**.
2. Open **Settings > System > Add-ons** and enable **Unknown sources** if needed.
3. Open **Add-ons > Add-on browser > Install from zip file > Xbox Build**. Select **repository.kodixbox-0.1.0.zip**.
4. Select **Install from repository > Kodi Xbox Build > Program add-ons > Kodi Xbox Setup > Install**.
5. Open **Kodi Xbox Setup > Install components**. Install Nimbus Plus, Nimbus Plus Helper, TMDb Helper, MDBList Sync and Red Light. Select Nimbus Plus in **Settings > Interface > Skin**.
6. Reopen the wizard and choose **Apply layout / Repair / reconfigure**. Select or create your own watchlists, or defer linking. Review the changes before applying them. The wizard saves a local restore point.

You can also download the [repository ZIP](https://raw.githubusercontent.com/FlyingLinguineCoder/kodi-xbox-build/main/repository.kodixbox-0.1.0.zip) and select it from storage using **Install from zip file**. GitHub's green **Code > Download ZIP** downloads the source tree; Kodi expects the repository ZIP linked above.

Use your own accounts for MDBList, subtitles and playback services. On a configured movie or TV series, hold **Y** on Home to change watchlist membership. Rerun the wizard to repair the bindings or roll back the last layout change. Kodi profiles can share installed skin files; use a separate installation when preserving an existing setup.

## Version 0.1.0

The repository fetches third-party components from their publishers. The installer has passed a clean local installation rehearsal using the Nimbus Plus renderer, including list migration and rollback. Physical Xbox controller behavior and live account authorization await on-device verification.
