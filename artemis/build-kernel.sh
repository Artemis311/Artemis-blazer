#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mode=${1:-always}
case "$mode" in always|on-demand) ;; *) exit 2 ;; esac
for cmd in git python3 repo; do command -v "$cmd" >/dev/null || exit 3; done
target="${2:?Specify an unused Linux build directory}"
mkdir "$target"
cd "$target"
python3 "$here/prepare.py" --mode "$mode" --output kernel.patch
git clone --branch 2026120600 --depth=1 https://github.com/GrapheneOS/kernel_pixel.git pixel
cd pixel
test "$(git rev-parse HEAD)" = 9265ebbf5fdcd9391d0775f6930ce4efbcd7b976
./sync.sh -j4
test "$(git -C common rev-parse HEAD)" = 2938dcca8d10a2af70d0739f83412a202ffdaabb
git -C common apply --check --whitespace=nowarn "$PWD/../kernel.patch"
git -C common apply --whitespace=nowarn "$PWD/../kernel.patch"
git -C common apply --check "$here/bbr3.diff"
git -C common apply "$here/bbr3.diff"
grep -Eq '^#define BBR_VERSION[[:space:]]+3$' common/net/ipv4/tcp_bbr.c
./build_muzel.sh --jobs=4
dist=out/muzel/dist
test -s "$dist/Image"
python3 "$here/check_tcp.py" "$dist/Image"
grep -aFq "v3.0.0-artemis-$mode" "$dist/Image"
grep -aFq 'com.sukisu.nova' "$dist/Image"
find "$dist" -maxdepth 1 -name '*.ko' -print -quit | grep -q .
(cd "$dist" && sha256sum Image *.ko) > ../kernel-dist.sha256
echo 'Kernel and modules built. Full OS build and device validation still required.'
