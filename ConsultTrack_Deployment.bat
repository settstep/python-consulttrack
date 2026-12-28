@echo off
setlocal EnableExtensions

rem ConsultTrack: prepare deployable source files (no database or secrets).
rem Place this BAT file in the project root next to run.py.
rem Usage without argument: stages files in .\TODO\
rem Usage with argument: stages files in the specified directory, e.g. a mapped NAS share.

set "SOURCE=%~dp0"
set "DEST=%SOURCE%TODO"
if not "%~1"=="" set "DEST=%~1"

if not exist "%SOURCE%run.py" (
    echo ERROR: run.py not found next to this BAT file.
    exit /b 1
)
if not exist "%SOURCE%app\" (
    echo ERROR: app folder not found.
    exit /b 1
)
if /I "%SOURCE%TODO"=="%DEST%" (
    rem Default staging folder; already excluded because selected folders are copied.
    echo Staging files to: "%DEST%"
) else (
    echo Copying deployable files to: "%DEST%"
)

if not exist "%DEST%" mkdir "%DEST%"
if errorlevel 1 exit /b 1

rem Copy application code, templates, translations (.po AND .mo), static assets.
robocopy "%SOURCE%app" "%DEST%\app" /E /R:1 /W:1 /XD __pycache__ instance .pytest_cache /XF *.pyc *.pyo *.db *.sqlite *.sqlite3 *.log .env
if errorlevel 8 goto :fail

rem Copy migration scripts for future flask db upgrade.
if exist "%SOURCE%migrations\" (
    robocopy "%SOURCE%migrations" "%DEST%\migrations" /E /R:1 /W:1 /XD __pycache__ /XF *.pyc *.pyo *.db *.sqlite *.sqlite3 *.log .env
    if errorlevel 8 goto :fail
)

rem Only server-relevant root files; do not stage laptop databases or venv.
for %%F in (run.py serve.py config.py requirements.txt start_consulttrack.sh stop_consulttrack.sh backup_consulttrack.py create_user.py promote_user.py) do (
    if exist "%SOURCE%%%F" (
        copy /Y "%SOURCE%%%F" "%DEST%\%%F" >nul
        if errorlevel 1 goto :fail
        echo Copied %%F
    ) else (
        echo WARNING: %%F not found; skipped.
    )
)


rem Verify essential application files.
echo.
echo Checking deployment files...

if not exist "%DEST%\app\__init__.py" goto :missing
if not exist "%DEST%\app\version.py" goto :missing

if not exist "%DEST%\app\routes\settings.py" goto :missing
if not exist "%DEST%\app\templates\settings.html" goto :missing

if not exist "%DEST%\app\translations\de\LC_MESSAGES\messages.mo" goto :missing

echo All required files found.


echo.
echo DONE. Review these files in "%DEST%" before copying to NAS.
echo NAS database, instance folder, venv, .env and logs were NOT copied.
echo Do not delete existing NAS files when deploying.
exit /b 0

:fail
echo ERROR: At least one copy operation failed.
exit /b 1


:missing
echo ERROR: Required deployment files are missing!
echo Check source and destination directories.
exit /b 1