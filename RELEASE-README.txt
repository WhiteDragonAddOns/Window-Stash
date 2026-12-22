WINDOW STASH 0.2.2 / 0.2.1.999 — NATIVE STASHED TAB COUNTER
================================================
Public version 0.2.2 and personal/unlisted version 0.2.1.999 share the
functional codebase of 0.2.1, derived from Tab Stash 3.4 (MPL-2.0).
Only the Firefox manifest version differs between the current XPIs.
The existing main extension ID, storage schema, window/tab identity keys,
and Window Lock companion ID are preserved.

WHAT CHANGED
- The main add-on now contains the stashed-tab counter itself. Its native
  collapsed blue tab-group label reads "N Tabs Stashed" at the end of the
  regular tab strip. The label updates only when needed, and the group is
  moved back to the end when other tabs are added or moved. No custom CSS,
  separate counter add-on, remote resources or periodic polling.
- Exactly one local helper tab per window with stored-only entries. The old
  hidden protection tab is reused if Firefox retains it on upgrade, or replaced
  once if Firefox closes the prior extension page. Its label is not included in
  the stash, lock or count; discarded ordinary tabs still count as live.
- With window-close protection enabled, the helper stays loaded and
  non-discardable to support the native beforeunload warning. When protection
  is disabled, the inactive helper is discarded (unloaded). At zero stashed
  tabs the group/helper is removed.
- Custom Settings > Show the blue stashed-tab count... toggles the label
  independently of the window-close protection setting. If only protection
  is enabled, its tab is hidden as before.
- If you manually close the managed counter, it is recreated once when
  stored-only entries remain. Intentional zero-count removal, disabling the
  count, or closing the whole window does not recreate the visible counter.
- In-place updates preserve stash data and verify a full pre-update snapshot
  before reconciling tabs. A last-known-good copy is committed with every
  normal stash write. If the primary is missing or invalid, recovery uses
  that copy first, or the older pre-update snapshot if needed. If existing
  storage markers survive but none of the copies is valid, the service
  refuses to initialize a blank stash.
- Custom Settings > Safety > Download last pre-update backup downloads the
  full snapshot. This is separate from the current Export Window Stashes.
  The local copies do not survive uninstall or total profile/storage loss.
  The extra copy increases local metadata storage, not page memory or polling.
- The old Stashed Tab Count toolbar companion is superseded. Disable/remove
  only that companion. It does not store the saved tabs. Do NOT uninstall
  the main Window Stash extension, which holds the saved entries.
- Window Lock 0.2.0 is unchanged; its existing signed copy can stay installed.
  Its 0.2.0 source archive remains available in the repository.

INSTALLATION AND SIGNING
1. Export Window Stashes and back up the Firefox profile before any update.
   Test with a few tabs in a spare profile.
2. Obtain the signed public 0.2.2 or unlisted 0.2.1.999 XPI from Mozilla once
   approved. In about:addons, use Install Add-on From File for a signed XPI.
   Do not uninstall the main extension before updating.
3. Once the main add-on update works, disable or remove the separate
   "Window Stash — Stashed Tab Count" companion. Keep Window Lock if desired.
4. Unsigned development builds may be tested temporarily using about:debugging
   in a disposable profile. They do not remain installed after browser restart.
   The tabGroups permission supports the native count display.

IMPORTANT LIMITATIONS
Firefox controls the blue group palette, contrast, label width and placement
when the tab strip overflows. This is a native group label, not individually
styled tab text. In some overflow layouts the native + button is fixed at the
edge of the strip. Clicking/dragging the managed group is not intended for
ordinary groups; it is managed by the extension. The add-on does not modify
groups containing user tabs; if a user places a normal tab into the counter
group, the helper will be separated into its own group.

Window-close protection remains experimental. Firefox controls the
confirmation warning and may bypass it, particularly on whole-browser quit.
To permit warnings without prior interaction, the existing browser-wide
dom.require_user_interaction_for_beforeunload preference must be false;
dom.disable_beforeunload, if set, must be false. The extension never changes
those settings. These browser-wide settings can enable warning prompts on
other sites. On cancel Firefox may select/reveal the protection tab; use
Return to your previous tab or select an ordinary tab to collapse it again.
Stored entries remain recoverable in Master Tab Stash even if a window
closes. They do not preserve unsaved forms, full navigation history or page
contents. The exact resource usage on your 40-window session is not measured.

SOURCE ARCHIVES
Source ZIPs match their respective XPIs, include the MPL-2.0 license, and
can be used for review. Extract the main source and see README-WINDOW-STASH.md;
run bash build-window-stash.sh using the stated tools. Window Lock is plain
WebExtension HTML/JS/SVG. The current versions have been submitted to Mozilla; their approval and
signing must still be confirmed in Developer Hub.

Historical versions and superseded companions are not required for current
installation. Retain previously distributed source archives as applicable.
