WINDOW STASH — TESTS
Current public version 0.2.2 and personal version 0.2.1.999 use the
tested 0.2.1 functional codebase; the manifest versions are different.

The current main source archives include the unit tests and build instructions.
Extract either source ZIP and run:
  bash build-window-stash.sh
  node --test tests/*.test.mjs
  npx vue-tsc --noEmit

The tests/group-*.py scripts were designed and executed against Firefox 156
and Firefox Developer Edition 163 in disposable profiles. They require
Selenium, Geckodriver and the relevant Firefox binary; see the environment
variables in each script. Their relative paths expect addon-update/tests/
next to tab-stash-3.4 (with built dist) and window-lock (extracted source).
The upgrade test expects the previous window-stash-0.2.0.xpi at
addon-update/release/ and asserts the original tested manifest version 0.2.1.
For replay against a version-only repackaging, adjust that version assertion
to the selected manifest version; these new repackages were not independently
browser-tested.

Older tests in this directory, if present, are historical 0.2.0 tests.
Do not run browser automation against a real working profile.
See VALIDATION.txt for actual test outcomes and limitations.
