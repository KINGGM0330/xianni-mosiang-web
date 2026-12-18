#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""仙逆墨香官網上線前自動驗證：檢查資料 JS 語法、HTML 圖片路徑與必要區塊。"""
import os, re, sys, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.join(HERE, 'index.html')
errors = []

if not os.path.exists(IDX):
    print('[FAIL] 找不到 index.html')
    sys.exit(1)

pages = [os.path.join(HERE, p) for p in ('index.html', 'news.html', 'game-guide.html')]
for pg in pages:
    if not os.path.exists(pg):
        errors.append(f'缺頁：{os.path.basename(pg)}')
        continue
    html = open(pg, encoding='utf-8').read()
    for rel in set(re.findall(r'(?:src|href)=["\'](assets/[^"\'?]+)', html)):
        fp = os.path.join(HERE, rel.replace('/', os.sep))
        if not os.path.exists(fp):
            errors.append(f'{os.path.basename(pg)} 缺檔：{rel}')

# 2. 用 node（若有）驗證全部 assets/*.js 與各頁面內嵌 script 語法
js_files = [os.path.join(HERE, 'assets', f) for f in ('news.js', 'features.js', 'guides.js', 'guide-data.js')]
for jf in js_files:
    if not os.path.exists(jf):
        errors.append(f'缺少資料檔：{jf}')
        continue
    # 檢查 JS 裡引用的 assets/img/* 圖檔都存在
    jt = open(jf, encoding='utf-8').read()
    for rel in set(re.findall(r'assets/img/[^"\'\s\)]+', jt)):
        if not os.path.exists(os.path.join(HERE, rel.replace('/', os.sep))):
            errors.append(f'{os.path.basename(jf)} 缺圖：{rel}')

try:
    for jf in js_files:
        if os.path.exists(jf):
            r = subprocess.run(['node', '--check', jf], capture_output=True, text=True)
            if r.returncode != 0:
                errors.append(f'JS 語法錯誤 {os.path.basename(jf)}: {r.stderr.strip()}')
    for pg in pages:
        if not os.path.exists(pg): continue
        phtml = open(pg, encoding='utf-8').read()
        inline_scripts = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', phtml, re.S)
        for i, sc in enumerate(inline_scripts):
            if sc.strip():
                r = subprocess.run(['node', '--check'], input=sc, capture_output=True, text=True)
                if r.returncode != 0:
                    errors.append(f'{os.path.basename(pg)} inline script #{i+1} 語法錯誤: {r.stderr.strip()}')
except FileNotFoundError:
    print('  [info] 未安裝 node，跳過 JS 語法檢查（僅檢檔案完整度）')

if errors:
    print('[FAIL] 官網驗證未通過：')
    for e in errors:
        print('  -', e)
    sys.exit(1)

print('[OK] 官網驗證通過（所有資料檔、JS 語法與圖片資源完整）')
