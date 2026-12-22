WINDOW STASH 0.2.0 — UNSIGNED TEST RELEASE
========================================
Based on the attached 0.1.0 release, derived from Tab Stash 3.4 (MPL-2.0).
Existing main and Window Lock extension IDs, storage schema, and normal
window/tab identity keys have been preserved. The third companion is new.
No repository, GitHub account, manual CSS, or other external customization
is required.

INSTALLATION
1. Before replacing 0.1.0, use Window Stash > Menu > Export Window Stashes.
   Also back up your Firefox profile/session before testing. Test in a spare
   Firefox profile with a few ordinary webpages first, NOT your 300-tab
   working session. Removing a temporary extension may clear its storage.
2. Extract this outer ZIP.
3. In Firefox, open about:debugging#/runtime/this-firefox.
4. Click Load Temporary Add-on and select window-stash-0.2.0.xpi.
5. Repeat with window-lock-0.2.0.xpi and window-count-0.2.0.xpi.
   Do NOT select the source ZIPs. They are development archives.
6. Use Firefox's Customize Toolbar to position the buttons. The third
   companion requests the tab-bar area; pin/move it manually if Firefox
   places it in the extensions menu instead. Its native badge may overlay
   the icon. The main button retains its sidebar/dedicated-tab setting.
7. The first-run protection question is optional. The companion install
   buttons use local help until signed Mozilla listings have been created.

The XPIs are unsigned. Temporary extensions are not retained after Firefox
restarts. Permanent use in regular Firefox requires Mozilla signing.
No submission or publishing has been performed.

CHANGES
- Removed the ineffective toolbar placement dropdowns and floating webpage
  button, including its optional all-sites permission.
- Removed the unsupported page_action.theme_icons manifest property.
- Installed the approved gray/blue outlined lock shapes. Toolbar lock:
  gray open, blue closed. Sidebar reordering lock: blue open, gray closed.
- Per-window event scans and narrowly scoped companion updates; no repeated
  full-browser scans on regular tab changes/focus.
- Ordinary Firefox tab closure removes that exact stash record (recoverable
  in Deleted Items). A whole-window closure preserves the complete window
  stash in Master Tab Stash.
- Native right-click commands: Stash and Close This Tab; Stash and Close All
  Other Tabs (the active tab stays open). Eligible ordinary web tabs only;
  special pages, audio and sharing tabs are retained for safety. If the
  requested tab is the last visible tab, a blank placeholder keeps the
  window available. Explicit stash operations retain the saved entry/order.
- New independent Stashed Tab Count companion: blue icon and dynamic number
  for stored-only entries; no additional real tab for the counter. Firefox
  discarded tabs remain real tabs, not stored-only entries.
- Optional hidden protection tab only while the relevant window has
  stored-only entries. Excluded from stash, count, lock and startup records.
  Removed when all entries are live; recreated when one becomes stored-only.
  At startup, reuse any restored guard, deduplicate and reconcile.
  Page consists of minimal local HTML/JS: no website, images, framework,
  periodic polling, or network requests.

WINDOW CLOSE PROTECTION — IMPORTANT
Firefox controls the native beforeunload prompt. The add-on cannot set its
text to a custom stash count or label the buttons Yes/No. Set
dom.require_user_interaction_for_beforeunload to false in about:config to
permit a warning without interacting with the guard. If you have changed
dom.disable_beforeunload, ensure it is false. These are browser-wide
preferences; changing them may allow prompt spam from other sites. The
extension does NOT change Firefox preferences. You can disable this feature
under Window Stash Settings > Custom Settings.

Native close and cancellation were tested in Firefox 156.0. On cancellation
Firefox may reveal the protection tab; the original window and its real tabs
are preserved. The page tries to return to the prior tab on focus. Automatic
return was not verified in headless testing; use Return to your previous tab
or select an ordinary tab to re-hide it. The explicit return was verified.
Firefox may bypass warnings in some exit/shutdown paths. Even if the warning
is bypassed, the saved window entries remain in Master Tab Stash and can be
reopened. This is not a backup of unsaved form data, page contents, or full
navigation history.

SOURCE ARCHIVES
The three source ZIPs match this release and include licensing information.
For the main add-on, extract and run bash build-window-stash.sh; see
README-WINDOW-STASH.md. Each companion is plain WebExtension HTML/JS/SVG,
with no build dependencies. Package its manifest at the archive root.
