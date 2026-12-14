# SPDX-License-Identifier: GPL-2.0-only
"""Verify the build configuration in a raw arm64 Image, not just defconfig."""
from pathlib import Path
import sys
import zlib


def verify(image):
    offset = image.index(b'IKCFG_ST') + 8
    reader = zlib.decompressobj(31)
    lines = reader.decompress(image[offset:]).decode().splitlines()
    if not reader.eof or not reader.unused_data.startswith(b'IKCFG_ED'):
        raise ValueError('Missing end of embedded configuration')
    required = {'CONFIG_TCP_CONG_BBR=y', 'CONFIG_DEFAULT_BBR=y',
                'CONFIG_DEFAULT_TCP_CONG="bbr"'}
    missing = required.difference(lines)
    if missing:
        raise ValueError(f'Unexpected TCP defaults: missing {sorted(missing)}')
    if b'bbr_main' not in image or b'bbr_skb_marked_lost' in image:
        raise ValueError('Unexpected BBR implementation in Image')
    print('BBRv1 selected as the TCP default')
    print(*sorted(required), sep='\n')


if __name__ == '__main__':
    verify(Path(sys.argv[1]).read_bytes())
