
@echo off

set REPO_NAME=python-sound-bridge-app

rem Run the batch file from the cmd directory
call "%github-local-directory%\%REPO_NAME%\cmd\run.cmd" %1
