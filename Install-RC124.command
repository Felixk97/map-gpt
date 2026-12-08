#!/bin/bash
set -e
cd "$(dirname "$0")"
exec python3 scripts/install-rc124.py "$@"
