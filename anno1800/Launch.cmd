@echo off
setlocal DisableDelayedExpansion
set "ANNOORGANIZER_LAUNCH_GAME=anno1800"
call "%~dp0..\Launch.cmd" %*
exit /b %errorlevel%
