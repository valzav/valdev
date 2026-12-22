#!/bin/sh
# Publish the commit to the preview shop, which the customers of the beta program use.
set -eu
exec /opt/shop-preview/publish "$(git rev-parse HEAD)"
