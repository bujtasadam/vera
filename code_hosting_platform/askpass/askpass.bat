@echo off
setlocal EnableDelayedExpansion
set "PROMPT=%~1"
echo !PROMPT! | findstr /I "Username" >nul
if !errorlevel!==0 (
  echo !GH_USER!
) else (
  echo !GH_TOKEN!
)

