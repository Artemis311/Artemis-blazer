# SPDX-License-Identifier: GPL-2.0-only
"""Prepare a pinned, kernel-only source overlay for the Pixel 10 Pro."""
import argparse
import hashlib
from pathlib import Path
import re
import urllib.request

REV = '6799b2022a1086a6d45cdf06ca073018ef03157a'
URL = (f'https://raw.githubusercontent.com/mgiganto/grapheneos_kernel_patch/{REV}/'
       'grapheneos_kernel_muzel.patch')
SHA = '2b3400b58b35e17d4225212b52aa5c40329b7a91aa810811c8a357ab48881259'
TARGET = 'kernel/runtime/ksud_integration.c'
BASE = b'bool ksu_enabled __read_mostly = false; //MSG123'
ACTIVE = b'bool ksu_enabled __read_mostly = true; // Artemis: enabled on every boot'


def blob(data):
    header = b'blob %d\0' % len(data)
    return hashlib.sha1(header + data).hexdigest()[:8]


def prepare(data, mode):
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError('Wrong source digest')
    if mode not in ('always', 'on-demand'):
        raise ValueError('Unknown mode')
    result = []
    seen = set()
    for block in re.split(rb'(?m)^diff --git ', data):
        match = re.match(rb'a/EXTRA/KernelSU/((?:kernel|uapi)/[^ ]+) ', block)
        if not match:
            continue
        name = match[1].decode()
        if '..' in name or name in seen or not re.fullmatch(r'[\w./+-]+', name):
            raise ValueError(name)
        seen.add(name)
        lines = block.split(b'\n')
        perm = lines[1].split()[-1]
        if perm not in (b'100644', b'100755', b'120000'):
            raise ValueError(name)
        content = b''.join(line[1:] + b'\n' for line in lines[6:] if line.startswith(b'+'))
        if b'\\ No newline at end of file' in block:
            content = content[:-1]
        if blob(content) != lines[2].split(b'..')[1].decode():
            raise ValueError('Git blob mismatch: ' + name)
        if perm == b'120000' and (name, content) != ('kernel/include/uapi', b'../../uapi'):
            raise ValueError('Unexpected symbolic link')
        if name == TARGET:
            if content.count(BASE) != 1:
                raise ValueError('Missing startup flag')
            if mode == 'always':
                content = content.replace(BASE, ACTIVE)
        if name == 'kernel/Kbuild':
            start = content.index(b'VERSION_BASE')
            end = content.index(b'$(info -- $(REPO_NAME) version:', start)
            content = (content[:start] + b'KSU_VERSION := 35157\n'
                       + b'KSU_VERSION_FULL := v3.0.0-artemis-' + mode.encode()
                       + b'\n' + content[end:])
        path = b'drivers/artemis/' + match[1]
        hunk = b'@@ -0,0 +1,%d @@' % len(content.split(b'\n')) if not content.endswith(
            b'\n') else b'@@ -0,0 +1,%d @@' % content.count(b'\n')
        result.append(b'diff --git a/' + path + b' b/' + path + b'\nnew file mode ' + perm
                      + b'\nindex 00000000..' + blob(content).encode()
                      + b'\n--- /dev/null\n+++ b/' + path + b'\n' + hunk + b'\n'
                      + b''.join(b'+' + line + b'\n' for line in
                                 content.removesuffix(b'\n').split(b'\n'))
                      + (b'' if content.endswith(b'\n') else b'\\ No newline at end of file\n'))
    if TARGET not in seen or 'kernel/Kbuild' not in seen or not any(
            x.startswith('uapi/') for x in seen):
        raise ValueError('Incomplete kernel sources')
    return b''.join(result) + Path(__file__).with_name('integration.diff').read_bytes()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path)
    parser.add_argument('--mode', choices=['always', 'on-demand'], default='always')
    parser.add_argument('--output', type=Path, required=True)
    opt = parser.parse_args()
    data = opt.source.read_bytes() if opt.source else urllib.request.urlopen(URL, timeout=90).read()
    out = prepare(data, opt.mode)
    opt.output.write_bytes(out)
    print(opt.mode, out.count(b'diff --git '), hashlib.sha256(out).hexdigest())
