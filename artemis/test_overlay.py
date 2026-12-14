# SPDX-License-Identifier: GPL-2.0-only
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import urllib.request

from prepare import prepare, ACTIVE, BASE, URL


class Overlay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (Path(os.environ['MUZEL_PATCH']).read_bytes() if 'MUZEL_PATCH' in os.environ
                   else urllib.request.urlopen(URL, timeout=90).read())

    def test_digest(self):
        with self.assertRaises(ValueError):
            prepare(self.raw + b'x', 'always')

    def test_mode(self):
        with self.assertRaises(ValueError):
            prepare(self.raw, 'unknown')

    def test_index(self):
        snapshots = []
        for mode in ('always', 'on-demand'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                def git(*args, data=None):
                    return subprocess.run(['git', *args], cwd=tmp, input=data, check=True,
                                          stdout=subprocess.PIPE).stdout
                git('init', '-q')
                for file in ('Kconfig', 'Makefile'):
                    if 'ACK_FIXTURES' in os.environ:
                        data = (Path(os.environ['ACK_FIXTURES']) / file).read_bytes()
                    else:
                        url = ('https://raw.githubusercontent.com/GrapheneOS/kernel_common-6.18/'
                               '2938dcca8d10a2af70d0739f83412a202ffdaabb/drivers/' + file)
                        data = urllib.request.urlopen(url, timeout=30).read()
                    path = Path(tmp) / 'drivers' / file
                    path.parent.mkdir(exist_ok=True)
                    path.write_bytes(data)
                git('-c', 'core.autocrlf=false', 'add', 'drivers')
                patch = prepare(self.raw, mode)
                git('apply', '--whitespace=nowarn', '--cached', '-', data=patch)
                files = git('ls-files', '-s').splitlines()
                self.assertEqual(len(files), 198)
                snapshots.append(set(files))
                src = git('show', ':drivers/artemis/kernel/runtime/ksud_integration.c')
                self.assertIn(ACTIVE if mode == 'always' else BASE, src)
                self.assertIn(b'KEY_VOLUMEDOWN', src)
                kb = git('show', ':drivers/artemis/kernel/Kbuild')
                self.assertIn(b'com.sukisu.nova', kb)
                self.assertNotIn(b'curl', kb)
                self.assertIn(b'947ae944f3de4ed4c21a7e4f7953ecf351bfa2b36239da37a34111ad29993eef', kb)
        self.assertEqual(len(snapshots[0] - snapshots[1]), 2)


if __name__ == '__main__':
    unittest.main()
