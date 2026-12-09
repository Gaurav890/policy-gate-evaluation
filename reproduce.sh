#!/bin/sh
set -eu
cd "$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
python3 release/verify_inventory.py
exec python3 paper/combined_study/reproduce_principal.py "$@"
