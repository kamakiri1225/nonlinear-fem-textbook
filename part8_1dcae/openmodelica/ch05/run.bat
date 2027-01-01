@echo off
cd /d "%~dp0"
set OMC=%OPENMODELICAHOME%\bin\omc.exe
if not exist "%OMC%" set OMC=C:\Program Files\OpenModelica1.26.3-64bit\bin\omc.exe
if exist result\*_res.csv del result\*_res.csv
"%OMC%" run.mos
if exist result\*_res.csv (echo. & echo OK: & dir /b result\*_res.csv) else (echo NG: see messages above)
if not "%1"=="nopause" pause
