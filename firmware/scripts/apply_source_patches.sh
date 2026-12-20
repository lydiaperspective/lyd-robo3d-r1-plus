#!/usr/bin/env bash
# Apply the minimal R1 Plus hotfix to the pinned source checkout or Arduino export.
# Require the exact expected upstream bytes and the exact expected patched bytes.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[[ $# -eq 1 ]] || { echo "Usage: $0 <pinned source directory>" >&2; exit 2; }
src="$(cd "$1" && pwd)"
target=Marlin/src/lcd/marlinui.cpp
(
    cd "$src"
    printf '%s  %s\n' 'e55d80b1699995346f0137f11e4aa9f3629eb7e1defd0a0c4ec0ff710ed5f45d' "$target" | sha256sum -c -
    patch --batch --forward --fuzz=0 -p1 < "$root/patches/0001-headless-host-notification-flash-strings.patch"
    printf '%s  %s\n' '454b5faa1fd4e7c1a04d96fc5847bf79afe8dba95dd1a636b27bd02b61635c8d' "$target" | sha256sum -c -
)
echo "Applied pinned headless status/alert flash-string fix."
