@echo off
setlocal
echo === 3dsmax-mcp Installer ===
set "ROOT=%~dp0.."
pushd "%ROOT%"
where python >nul 2>&1
if %errorlevel%==0 (
    python scripts\install.py --yes %*
) else (
    where py >nul 2>&1
    if %errorlevel%==0 (
        py -3 scripts\install.py --yes %*
    ) else (
        echo Error: Python 3.8+ not found in PATH.
        popd
        exit /b 1
    )
)
set "RC=%errorlevel%"
popd
exit /b %RC%
