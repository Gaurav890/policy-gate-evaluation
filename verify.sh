#!/bin/sh
set -eu
cd "$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

target=results
platform=
while [ "$#" -gt 0 ]; do
    case "$1" in
        --check-manuscript) target=manuscript; shift ;;
        --platform)
            if [ "$#" -lt 2 ] || [ -z "$2" ]; then
                printf '%s\n' '--platform requires a Docker platform, such as linux/amd64.' >&2
                exit 2
            fi
            platform=$2; shift 2 ;;
        --help|-h)
            printf '%s\n' 'Usage: ./verify.sh [--platform linux/amd64|linux/arm64] [--check-manuscript]' \
                'Default: verify saved evidence and numerical results on the native Docker platform.' \
                '--check-manuscript also checks exact manuscript sources with Pandoc 3.8.3.'
            exit 0 ;;
        *) printf 'Unknown argument: %s\n' "$1" >&2; exit 2 ;;
    esac
done

image="policy-gate-reproduction:$target"
set -- build --target "$target" -t "$image"
if [ -n "$platform" ]; then set -- "$@" --platform "$platform"; fi
docker "$@" .

set -- run --rm --network none
if [ -n "$platform" ]; then set -- "$@" --platform "$platform"; fi
set -- "$@" -e PYTHONDONTWRITEBYTECODE=1 -v "$PWD":/artifact -w /artifact "$image" \
    sh -c 'python release/verify_inventory.py && python paper/combined_study/reproduce_principal.py "$@"' sh
if [ "$target" = manuscript ]; then set -- "$@" --check-manuscript; fi
docker "$@"
