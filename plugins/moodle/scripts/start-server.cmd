@echo off
rem Moodle MCP server launcher (Windows). stdout is the MCP channel: print nothing to it.
setlocal
set "PYTHONUNBUFFERED=1"
set "PYTHONIOENCODING=utf-8"
set "SERVER=%~dp0..\server\moodle_mcp.py"
python -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>nul && goto :python
py -3 -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>nul && goto :py
python3 -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>nul && goto :python3
1>&2 echo Moodle plugin: Python 3.8 or newer was not found. Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH"), then reconnect with /mcp.
exit /b 1
:python
python "%SERVER%"
exit /b %ERRORLEVEL%
:py
py -3 "%SERVER%"
exit /b %ERRORLEVEL%
:python3
python3 "%SERVER%"
exit /b %ERRORLEVEL%
