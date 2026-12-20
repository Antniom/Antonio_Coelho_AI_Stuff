@echo off
rem Builds moodle.mcpb from manifest.json and the plugin's shared server code.
setlocal
cd /d "%~dp0"
if not exist server mkdir server
copy /y "..\server\moodle_mcp.py" "server\moodle_mcp.py" >nul
npx -y @anthropic-ai/mcpb pack . moodle.mcpb
