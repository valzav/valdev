#!/bin/sh
# Run a suite of the shared browser tests against the build in dist/. The tests have a repository of
# their own, which the CI image holds under /opt/shop-browser-tests.
set -eu
exec /opt/shop-browser-tests/run --suite "$1" --browser "${BROWSER:-chrome}" --app "$PWD/dist"
