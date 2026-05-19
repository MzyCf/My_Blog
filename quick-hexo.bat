@echo off
setlocal enabledelayedexpansion

:: Auto-detect Hexo project directory
set "HEXO_DIR="
set "CURRENT_DIR=%cd%"

:: Check if current directory is a Hexo project
if exist "%cd%\_config.yml" (
    set "HEXO_DIR=%cd%"
) else (
    :: Try to find Hexo project in common locations
    if exist "d:\Code World\Blog\_config.yml" (
        set "HEXO_DIR=d:\Code World\Blog"
    ) else (
        echo Error: Cannot find Hexo project directory!
        echo Please run this script from a Hexo project directory or
        echo make sure d:\Code World\Blog contains _config.yml
        pause
        exit /b 1
    )
)

:: Change to Hexo project directory
echo Switching to Hexo project directory: !HEXO_DIR!
cd /d "!HEXO_DIR!"

echo ========================================
echo        Hexo Quick Commands
echo ========================================
echo.
echo Available quick commands:
echo.
echo quick-hexo.bat clean          - Clean cache
echo quick-hexo.bat generate        - Generate static files
echo quick-hexo.bat server          - Start server
echo quick-hexo.bat build           - Clean + Generate
echo quick-hexo.bat dev             - Clean + Generate + Server
echo quick-hexo.bat deploy          - Clean + Generate + Deploy
echo quick-hexo.bat help            - Show help
echo.

if "%1"=="" (
    echo Default: hexo clean + generate + server
    echo.
    echo Cleaning cache...
    hexo clean --cwd "!HEXO_DIR!"
    echo.
    echo Generating static files...
    hexo generate --cwd "!HEXO_DIR!"
    echo.
    echo Starting local server...
    hexo server --cwd "!HEXO_DIR!"
    goto end
)

if "%1"=="clean" (
    echo Cleaning cache...
    npx hexo clean
    goto end
)

if "%1"=="generate" (
    echo Generating static files...
    npx hexo generate
    goto end
)

if "%1"=="server" (
    echo Starting local server...
    npx hexo server
    goto end
)

if "%1"=="build" (
    echo Cleaning and generating...
    echo.
    echo Step 1: Cleaning cache...
    npx hexo clean
    echo.
    echo Step 2: Generating static files...
    npx hexo generate
    goto end
)

if "%1"=="dev" (
    echo Development workflow: Clean + Generate + Server...
    echo.
    echo Step 1: Cleaning cache...
    call npx hexo clean
    if errorlevel 1 goto error
    echo.
    echo Step 2: Generating static files...
    call npx hexo generate
    if errorlevel 1 goto error
    echo.
    echo Step 3: Starting local server...
    call npx hexo server
    goto end
)

if "%1"=="deploy" (
    echo Deployment workflow: Clean + Generate + Deploy...
    echo.
    echo Step 1: Cleaning cache...
    npx hexo clean
    echo.
    echo Step 2: Generating static files...
    npx hexo generate
    echo.
    echo Step 3: Deploying...
    npx hexo deploy
    goto end
)

if "%1"=="help" (
    goto end
)

echo Unknown parameter: %1
echo Use 'quick-hexo.bat help' to see available commands

:end
echo.
echo Operation completed!
pause
exit /b 0

:error
echo.
echo Error occurred during execution!
pause
exit /b 1