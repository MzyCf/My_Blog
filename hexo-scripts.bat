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
echo           Hexo Quick Scripts
echo ========================================
echo.
echo Please select an operation:
echo 1. hexo clean
echo 2. hexo generate
echo 3. hexo server
echo 4. hexo clean + generate
echo 5. hexo clean + generate + server
echo 6. hexo deploy
echo 7. hexo clean + generate + deploy
echo 8. Exit
echo.
set /p choice=Enter option (1-8): 

if "%choice%"=="1" (
    echo Cleaning cache...
    cd /d "!HEXO_DIR!" && call npx hexo clean
    goto end
)

if "%choice%"=="2" (
    echo Generating static files...
    cd /d "!HEXO_DIR!" && call npx hexo generate
    goto end
)

if "%choice%"=="3" (
    echo Starting local server...
    cd /d "!HEXO_DIR!" && call npx hexo server
    goto end
)

if "%choice%"=="4" (
    echo Cleaning and generating...
    echo.
    echo Step 1: Cleaning cache...
    cd /d "!HEXO_DIR!" && call npx hexo clean
    echo.
    echo Step 2: Generating static files...
    cd /d "!HEXO_DIR!" && call npx hexo generate
    goto end
)

if "%choice%"=="5" (
    echo Full development workflow...
    echo.
    echo Step 1: Cleaning cache...
    cd /d "!HEXO_DIR!" && call npx hexo clean
    echo.
    echo Step 2: Generating static files...
    cd /d "!HEXO_DIR!" && call npx hexo generate
    echo.
    echo Step 3: Starting local server...
    cd /d "!HEXO_DIR!" && call npx hexo server
    goto end
)

if "%choice%"=="6" (
    echo Deploying...
    cd /d "!HEXO_DIR!" && call npx hexo deploy
    goto end
)

if "%choice%"=="7" (
    echo Full deployment workflow...
    echo.
    echo Step 1: Cleaning cache...
    cd /d "!HEXO_DIR!" && call npx hexo clean
    echo.
    echo Step 2: Generating static files...
    cd /d "!HEXO_DIR!" && call npx hexo generate
    echo.
    echo Step 3: Deploying...
    cd /d "!HEXO_DIR!" && call npx hexo deploy
    goto end
)

if "%choice%"=="8" (
    echo Exiting...
    goto end
)

echo Invalid option, please try again.

:end
echo.
echo Operation completed!
pause