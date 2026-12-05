@echo off
setlocal EnableExtensions
title ninfer-3090 sync  ^|  pull upstream, keep our Studio
set "UPSTREAM=https://github.com/ashalliants/ninfer-3090.git"
set "BRANCH=icarus"

cd /d "%~dp0.."
if errorlevel 1 goto nopath
where git >nul 2>&1
if errorlevel 1 goto nogit

echo ============================================================
echo   ninfer-3090  ^|  pull upstream, keep our Studio
echo ============================================================
echo.

git remote get-url upstream >nul 2>&1
if errorlevel 1 (
    echo [i] adding remote "upstream" = ashalliants/ninfer-3090
    git remote add upstream "%UPSTREAM%"
)

git config user.name >nul 2>&1
if errorlevel 1 git config user.name "g3org3yo"
git config user.email >nul 2>&1
if errorlevel 1 git config user.email "g3org3yo@users.noreply.github.com"

REM untracked files are fine; tracked edits are not ours to rebase.
git status --porcelain --untracked-files=no > "%TEMP%\ninfer_sync_dirty.txt" 2>nul
for %%f in ("%TEMP%\ninfer_sync_dirty.txt") do if %%~zf GTR 0 goto dirty

REM Always stand on our branch first: checking master out deletes webui/ and the
REM launchers from disk (they only exist on this branch).
git checkout -q %BRANCH%
if errorlevel 1 goto nobranch

echo [i] Fetching ashalliants/ninfer-3090 ...
git fetch upstream +refs/heads/master:refs/heads/master
if errorlevel 1 goto fetchfail

echo [i] Rebasing %BRANCH% onto master ...
git rebase master
if errorlevel 1 goto rebasefail

echo.
echo [*] Up to date: %BRANCH% = upstream master + our Studio
for /f "delims=" %%i in ('git log -1 --format^="%%h  %%ad  %%s" --date^=short') do echo       %%i
echo [i] Engine binaries in dist\ do not follow the source - replace the folder with a
echo     newer release when you want a newer engine.
goto done

:done
echo.
echo [*] Launch with start_studio.bat
timeout /t 10 >nul
exit /b 0

:nopath
echo [!] cannot cd to the repo root
goto fail
:nogit
echo [!] git is not on PATH
goto fail
:dirty
echo [!] Uncommitted changes in tracked files. Commit or stash them first:
git status --short
goto fail
:nobranch
echo [!] branch %BRANCH% is missing - check: git branch -a
goto fail
:fetchfail
echo [!] Fetch from upstream failed (network?).
goto fail
:rebasefail
echo.
echo [!] Rebase stopped. Ours live in webui\, local\ and the launcher .bat files, so the fix
echo     is: git rebase --skip   (or: git checkout --theirs webui)
echo     Never edit upstream files to resolve a conflict.
echo.
git status --short
goto fail
:fail
echo.
pause
exit /b 1
