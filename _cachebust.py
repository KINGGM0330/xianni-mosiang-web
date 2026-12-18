#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_cachebust.py —— 自動更新 index.html 裡每個 assets/*.js?v= / assets/*.css?v= 的版本號（MD5 前 8 碼）
由 更新官網.bat 在 git add 之前自動執行。
"""
import os, re, hashlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.join(HERE, 'index.html')
NEWS_JS = os.path.join(HERE, 'assets', 'news.js')
LAUNCHER_TXT = os.path.join(HERE, 'launcher_news.txt')


def sync_launcher_news():
    """從 assets/news.js 同步最新 6 則公告到 launcher_news.txt，讓遊戲登入器自動顯示最新公告。"""
    if not os.path.exists(NEWS_JS):
        return
    txt = open(NEWS_JS, encoding='utf-8').read()
    m = re.search(r'window\.MOSIANG_NEWS\s*=\s*\[(.*)\];', txt, re.S)
    if not m:
        return
    body = m.group(1)
    rows = re.findall(
        r'\[\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*"([^"]+)"',
        body,
    )
    if not rows:
        return
    year = datetime.date.today().year
    out_lines = ['# 仙逆墨香 登入器自動同步公告（由 _cachebust.py 從 assets/news.js 產生）']
    for idx, (dt, cat, title) in enumerate(rows[:6]):
        if re.match(r'^\d{2}/\d{2}$', dt):
            dt_fmt = f'{year}-{dt.replace("/", "-")}'
        else:
            dt_fmt = dt
        safe_title = title.replace('|', '｜').strip()
        out_lines.append(f'{dt_fmt}|{cat.strip()}|{safe_title}|https://ms.kinggm168.com/news.html?id={idx}')
    content = '\n'.join(out_lines) + '\n'
    prev = open(LAUNCHER_TXT, encoding='utf-8').read() if os.path.exists(LAUNCHER_TXT) else ''
    if content != prev:
        open(LAUNCHER_TXT, 'w', encoding='utf-8', newline='\n').write(content)
        print(f'  [updated] launcher_news.txt ({len(rows[:6])} items)')
    else:
        print(f'  [unchanged] launcher_news.txt')

def main():
    html_pages = [os.path.join(HERE, p) for p in ('index.html', 'news.html', 'game-guide.html') if os.path.exists(os.path.join(HERE, p))]
    if not html_pages:
        print('  [skip] 找不到 HTML 檔')
        return 0
    changed, kept, missing = [], [], []
    for pg in html_pages:
        t = open(pg, encoding='utf-8').read()
        orig = t
        def repl(m):
            prefix, rel, ver, quote = m.group(1), m.group(2), m.group(3), m.group(4)
            f = os.path.join(HERE, rel.replace('/', os.sep))
            if not os.path.exists(f):
                missing.append(rel)
                return m.group(0)
            h = hashlib.md5(open(f, 'rb').read()).hexdigest()[:8]
            if h != ver:
                changed.append(f'{os.path.basename(pg)} -> {rel}: {ver} -> {h}')
            else:
                kept.append(rel)
            return f'{prefix}{rel}?v={h}{quote}'
        t = re.sub(r'((?:src|href)=["\'])(assets/[^"\'?]+\.(?:js|css))\?v=([0-9a-fA-F]+)(["\'])', repl, t)
        if t != orig:
            open(pg, 'w', encoding='utf-8', newline='\n').write(t)
    for c in changed:
        print('  [updated]', c)
    if kept:
        print(f'  [unchanged] {len(kept)} ref(s)')
    for m in missing:
        print('  [WARN missing]', m)
    sync_launcher_news()
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
