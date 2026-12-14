# SPDX-License-Identifier: GPL-2.0-only
"""Select the existing BBR implementation in the pinned arm64 configuration."""
import hashlib
from pathlib import Path
import sys


def configure(common):
    src = common / 'net/ipv4/tcp_bbr.c'
    raw = src.read_bytes()
    blob = hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()
    if blob != '3df6160f515670b068170beafed153cbceb219a9':
        raise ValueError('Unexpected tcp_bbr.c, expected the pinned stock BBRv1 source')
    cfg = common / 'arch/arm64/configs/gki_defconfig'
    data = cfg.read_bytes()
    if hashlib.sha256(data).hexdigest() != (
            'fb8a302f6f0ebfcecb909e476dd7d0b226980537531434d895be0ac5c51c43b2'):
        raise ValueError('Unexpected GKI defconfig')
    anchor = b'CONFIG_TCP_CONG_BBR=y\n'
    if data.count(anchor) != 1:
        raise ValueError('BBR must already be built in')
    cfg.write_bytes(data.replace(anchor, anchor + b'CONFIG_DEFAULT_BBR=y\n'))
    print('Stock BBRv1 source confirmed, requested CONFIG_DEFAULT_BBR=y')


if __name__ == '__main__':
    configure(Path(sys.argv[1]))
