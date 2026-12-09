#!/usr/bin/env python3
"""Перепаковка готового IPA: подмена адреса сервера в Info.plist без пересборки.

Использование:
    python3 tools/repack_ipa.py in.ipa out.ipa 192.168.1.109 10443
"""
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import zipfile


def main():
    if len(sys.argv) != 5:
        print(__doc__)
        return 1
    src, dst, host, port = sys.argv[1:5]

    work = tempfile.mkdtemp()
    with zipfile.ZipFile(src) as z:
        z.extractall(work)

    payload = os.path.join(work, 'Payload')
    apps = [d for d in os.listdir(payload) if d.endswith('.app')]
    if len(apps) != 1:
        print('unexpected Payload:', os.listdir(payload))
        return 1
    app = os.path.join(payload, apps[0])

    info_path = os.path.join(app, 'Info.plist')
    with open(info_path, 'rb') as f:
        info = plistlib.load(f)
    info['RekoGramHost'] = host
    info['RekoGramPort'] = port
    info['CFBundleDisplayName'] = 'RekoGram'
    with open(info_path, 'wb') as f:
        plistlib.dump(info, f, fmt=plistlib.FMT_BINARY)

    for extra in ('PlugIns', 'Watch', 'Extensions'):
        p = os.path.join(app, extra)
        if os.path.isdir(p):
            shutil.rmtree(p)

    if os.path.exists(dst):
        os.remove(dst)
    subprocess.run(['zip', '-qry', os.path.abspath(dst), 'Payload'], cwd=work, check=True)
    print('wrote', dst, os.path.getsize(dst), 'bytes')
    print('host', host, 'port', port)
    shutil.rmtree(work)
    return 0


if __name__ == '__main__':
    sys.exit(main())
