Test scripts are included for reproducibility. Extract the main source archive
as tab-stash-3.4 and build dist; extract companion source archives as
window-lock and window-count. Copy the tests directory alongside them.
Set FIREFOX_BINARY to a local Firefox executable, GECKODRIVER to geckodriver;
install Python selenium and websocket-client. Execute tests/smoke.py and
tests/guard-cancel.py. For tests/startup.py, use FIREFOX_DEV_BINARY pointing
to Developer Edition (unsigned persistent install for this isolated test).
All scripts use disposable test profiles and local HTTP test pages, not
your existing Firefox tabs or live business websites.
