# Window Stash

Firefox window-based tab management and memory optimization, derived from [Tab Stash](https://github.com/josh-berry/tab-stash) by Josh Berry.

## Current source releases

| Component | Version | Source |
| --- | --- | --- |
| Window Stash (public) | 0.2.2 | [Source ZIP](window-stash-source-0.2.2.zip) |
| Window Stash (personal/unlisted) | 0.2.1.999 | [Source ZIP](window-stash-private-source-0.2.1.999.zip) |
| Window Lock (optional companion) | 0.2.0 | [Source ZIP](window-lock-source-0.2.0.zip) |

The two current Window Stash builds share the same tested 0.2.1 codebase and extension ID; only the Firefox manifest version differs. They have been submitted to Mozilla for review. Publication and signing are not guaranteed until approved.

## Features

- Automatically organize saved tabs by browser window, preserving order, titles, URLs and available favicons.
- Keep stored-only entries instead of maintaining every saved tab as a real Firefox tab.
- Restore individual tabs or access saved windows via the Master Tab Stash.
- View saved tabs in the sidebar or a dedicated tab.
- Display a native collapsed blue group at the end of each window's tab strip, labelled "N Tabs Stashed". The counter updates when needed, recreates after accidental closure, and disappears when no stored-only entries remain.
- Reuse one lightweight local helper tab for the counter and optional experimental window-closure protection.
- Recover deleted stash entries; export and import saved entries.
- Preserve local stash state during normal in-place updates, including a verified pre-update snapshot and a last-known-good recovery copy.

The standalone Stashed Tab Count companion is obsolete from the current release onward. It is retained here only as historical source code, if present. The optional Window Lock companion is unchanged.

## Installation and backups

Use the signed version supplied by Mozilla. Do not uninstall Window Stash to update it. Export current stashes and back up the Firefox profile before updating. Test with a few disposable tabs first. Once the updated main add-on is installed and working, disable or remove the obsolete Stashed Tab Count companion. Keep Window Lock if desired.

Internal backups cannot protect against uninstall, deletion of all browser storage, or loss of the Firefox profile. A pre-update snapshot can be downloaded in Custom Settings > Safety. The counter uses Firefox's native group appearance; window-close warnings are experimental and may be bypassed by Firefox. Saved entries do not preserve unsaved form contents or complete navigation history.

## Building and testing

See [RELEASE-README.txt](RELEASE-README.txt), [TESTS-README.txt](TESTS-README.txt), and [VALIDATION.txt](VALIDATION.txt). Extract a matching source archive and follow its README-WINDOW-STASH.md and build-window-stash.sh. The GitHub source archives are not signed installable XPI files.

## License

Mozilla Public License 2.0. Original Tab Stash attribution and included third-party license notices are retained. See [LICENSE](LICENSE).
