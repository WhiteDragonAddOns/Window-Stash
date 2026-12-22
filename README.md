# Window Stash

Firefox window-based tab management and memory optimization, derived from [Tab Stash](https://github.com/josh-berry/tab-stash) by Josh Berry.

## Current source releases

| Component | Version | Source |
|---|---|---|
| Window Stash (public) | 0.2.4 | [Source ZIP](window-stash-source-0.2.4.zip) |
| Window Lock (optional companion) | 0.2.0 | [Source ZIP](window-lock-source-0.2.0.zip) |

| Window Stash (personal/unlisted) | 0.2.3.999 | [Source ZIP](window-stash-private-source-0.2.3.999.zip) |


The public and unlisted Window Stash builds share the same 0.2.4 codebase and extension ID. Older source versions remain available for historical reference. Source availability does not indicate Mozilla approval or signing.

## Features

- Automatically organize saved tabs by browser window, preserving order, titles, URLs and available favicons.
- Reduce Firefox memory overhead by retaining stored-only entries instead of maintaining every saved tab as a real Firefox tab.
- Restore individual tabs or access saved windows through the Master Tab Stash.
- Open all stashed tabs within an individual window using the Open All Stashed Tabs button, with Yes/No confirmation.
- Restore missing tabs without duplicating existing open tabs or affecting other windows.
- Restore unpinned tabs in an unloaded state where supported by Firefox.
- View saved tabs in the sidebar or a dedicated browser tab.
- Assign custom titles to saved tabs and custom names to windows.
- Display a native collapsed blue tab group labelled "N Tabs Stashed" at the end of each window's tab strip.
- Automatically update the stashed-tab counter, recreate it after accidental closure, and remove it when no stored-only tabs remain.
- Reuse one lightweight local helper tab for the counter and optional experimental window-closure protection.
- Recover deleted stash entries.
- Preserve local stash data during normal in-place extension updates, including a verified pre-update snapshot and last-known-good recovery copy.

## Portable backup and restoration

Window Stash supports exporting and importing its saved data across Firefox profiles, computers and compatible Window Stash editions.

Backups include:

- Saved windows and tab order.
- Tab URLs, titles, custom titles and available favicons.
- Custom window names.
- Last active tabs and pinned-tab status.
- Window lock modes and protected-tab selections.
- Deleted-item recovery history.
- Window Stash custom settings.
- Firefox container descriptors.

Import automatically creates new Firefox windows with new window and tab identifiers. Each restored window opens its last active restorable webpage, or another available webpage, while the remaining entries stay stashed.

Existing windows and saved entries are not intentionally removed or overwritten during import. Imported custom settings replace the corresponding current settings. Repeated imports create additional restored windows.

Special URLs and unavailable container identities may prevent some tabs from reopening automatically. Their saved entries remain available.

There is no 300-tab storage limit. Backup import validation supports up to 100,000 entries per window, 2,000 windows and a 64 MB backup file.

## Optional Window Lock companion

Window Lock provides per-window controls for determining which tabs remain open after Firefox restarts.

The standalone Stashed Tab Count companion is obsolete. Its functionality is now integrated directly into Window Stash.

## Installation and updates

- Install the Mozilla-signed version when available.
- Update Window Stash in place without uninstalling the existing version.
- Export your current stashes and back up your Firefox profile before updating.
- Test new versions using disposable tabs before relying on them for important browsing sessions.
- Disable or remove the obsolete Stashed Tab Count companion.
- Keep Window Lock installed if you want its optional controls.

## Backup limitations

Internal backups cannot protect against extension uninstallation, complete browser storage deletion or loss of the Firefox profile.

A pre-update snapshot can be downloaded from Custom Settings > Safety.

Firefox controls native tab-group appearance. Window-closure protection is experimental and may be bypassed by Firefox.

Saved entries do not preserve unsaved form contents, cookies, login sessions, complete navigation history or the original Tab Stash manual bookmark collections.

## Building and testing

Extract the matching source archive and follow its included README-WINDOW-STASH.md and build-window-stash.sh instructions.

The source archives are not signed, installable XPI files.

Version 0.2.4 passed 16 automated unit tests, including a 2,000-entry backup import planning test, and a real Firefox test verifying bulk tab restoration and Yes/No confirmation.

Previous release testing verified cross-profile migration, in-place extension updates and Firefox restart behavior.

See [RELEASE-README.txt](RELEASE-README.txt), [TESTS-README.txt](TESTS-README.txt) and [VALIDATION.txt](VALIDATION.txt) for additional historical build and testing information.

## License

Mozilla Public License 2.0. Original Tab Stash attribution and included third-party license notices are retained. See [LICENSE](LICENSE).
