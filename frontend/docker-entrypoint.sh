#!/bin/sh
set -eu

if [ ! -x node_modules/.bin/next ]; then
  npm ci --no-audit --no-fund
fi

exec "$@"
