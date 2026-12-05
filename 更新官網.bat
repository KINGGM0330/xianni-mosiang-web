@echo off
setlocal
cd /d "%~dp0"
echo ============================================================
echo   仙逆墨香官網 一鍵更新 (git commit + push -^> Cloudflare Pages)
echo ============================================================

where git >nul 2>&1
if errorlevel 1 (
  echo [ERROR] 找不到 Git，請先安裝 Git for Windows。
  goto end
)

if not exist ".git" (
  echo [Setup] 首次初始化 Git 倉庫...
  git init
  git branch -M main
  git remote add origin https://github.com/KINGGM0330/xianni-mosiang-web.git
  echo.
  echo [提醒] 若尚未在 GitHub 建立 xianni-mosiang-web 倉庫，請先參考「發布小抄.txt」建立後再重跑本檔。
)

echo [0/4] 自動更新快取版本號 (_cachebust.py)...
set "PY="
where python >nul 2>&1 && set "PY=python"
if not defined PY where py >nul 2>&1 && set "PY=py"
if not defined PY (
  echo [STOP] 找不到 Python，取消上傳以免漏破快取。
  goto end
)
%PY% "_cachebust.py"

echo [1/4] 官網資料與圖片自檢 (_渲染測試.py)...
%PY% "_渲染測試.py"
if errorlevel 1 (
  echo.
  echo [STOP] 自檢失敗，已中止上傳。請先修好上方錯誤再重試。
  goto end
)

echo [2/4] 清除誤追蹤的備份檔並加入變更...
git rm --cached --ignore-unmatch "*.bak_*" >nul 2>&1
git add -A

echo [3/4] Commit 本次更新...
git commit -m "update %date% %time%"

echo [4/4] 同步並推送到 GitHub (Cloudflare Pages 自動部署)...
git fetch origin >nul 2>&1
git rev-parse --verify origin/main >nul 2>&1
if not errorlevel 1 (
  git pull --rebase origin main
  if errorlevel 1 (
    echo [STOP] 遠端同步衝突，未強制推送，請先處理衝突。
    goto end
  )
)

git push -u origin main
if errorlevel 1 (
  echo [ERROR] 推送失敗。請確認 GitHub 倉庫 xianni-mosiang-web 已建立且已登入 GitHub 權限。
  goto end
)

echo.
echo [完成] 已成功推送至 GitHub！Cloudflare Pages 約 30~60 秒自動部署完成。
echo (網址：https://ms.kinggm168.com/)

:end
echo.
pause
