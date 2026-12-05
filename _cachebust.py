#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_cachebust.py —— 自動更新 index.html 裡每個 assets/*.js?v= / assets/*.css?v= 的版本號（MD5 前 8 碼）
由 更新官網.bat 在 git add 之前自動執行。
"""
import os, re, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.join(HERE, 'index.html')

def main():
    if not os.path.exists(IDX):
        print('  [skip] 找不到 index.html')
        return 0
    t = open(IDX, encoding='utf-8').read()
    orig = t
    changed, kept, missing = [], [], []

    def repl(m):
        prefix, rel, ver, quote = m.group(1), m.group(2), m.group(3), m.group(4)
        f = os.path.join(HERE, rel.replace('/', os.sep))
        if not os.path.exists(f):
            missing.append(rel)
            return m.group(0)
        h = hashlib.md5(open(f, 'rb').read()).hexdigest()[:8]
        if h != ver:
            changed.append(f'{rel}: {ver} -> {h}')
        else:
            kept.append(rel)
        return f'{prefix}{rel}?v={h}{quote}'

    t = re.sub(r'((?:src|href)=["\'])(assets/[^"\'?]+\.(?:js|css))\?v=([0-9a-fA-F]+)(["\'])', repl, t)
    if t != orig:
        open(IDX, 'w', encoding='utf-8', newline='\n').write(t)
    for c in changed:
        print('  [updated]', c)
    if kept:
        print(f'  [unchanged] {len(kept)} file(s)')
    for m in missing:
        print('  [WARN missing]', m)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
