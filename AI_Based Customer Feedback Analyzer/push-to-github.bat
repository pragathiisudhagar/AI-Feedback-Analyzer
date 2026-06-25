@echo off
REM Deploy to GitHub - Windows batch script
REM Usage: run this from the project directory

echo.
echo ===================================
echo  AI Feedback Analyzer - GitHub Push
echo ===================================
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git is not installed. Download from https://git-scm.com
    pause
    exit /b 1
)

REM Initialize git if needed
if not exist ".git" (
    echo Initializing git repository...
    git init
    echo.
)

REM Check if origin is set
git config --get remote.origin.url >nul 2>&1
if errorlevel 1 (
    echo.
    echo WARNING: No remote repository configured.
    echo.
    echo Steps to set up:
    echo 1. Create a new repo on GitHub: https://github.com/new
    echo 2. Copy the HTTPS URL
    echo 3. Run: git remote add origin https://github.com/YOUR_USERNAME/ai-feedback-analyzer.git
    echo 4. Run this script again
    echo.
    pause
    exit /b 1
)

REM Show current status
echo Current repository:
git config --get remote.origin.url
echo.

REM Commit changes
echo Adding files...
git add .
if errorlevel 1 (
    echo ERROR: Failed to add files
    pause
    exit /b 1
)

REM Prompt for commit message
set /p commit_msg="Enter commit message (default: 'Update deployment config'): "
if "%commit_msg%"=="" set commit_msg=Update deployment config

echo Committing changes...
git commit -m "%commit_msg%"
if errorlevel 1 (
    echo ERROR: Failed to commit
    pause
    exit /b 1
)

REM Push to main branch
echo Pushing to GitHub...
git push -u origin main
if errorlevel 1 (
    echo WARNING: Push failed. Try:
    echo   1. Verify your GitHub credentials
    echo   2. Check internet connection
    echo   3. Ensure remote URL is correct: git config --get remote.origin.url
    pause
    exit /b 1
)

echo.
echo ===================================
echo SUCCESS! Code pushed to GitHub
echo ===================================
echo.
echo Next steps:
echo 1. Go to https://render.com
echo 2. Click "New +" ^> "Blueprint"
echo 3. Connect your GitHub repo
echo 4. Add OPENAI_API_KEY environment variable
echo 5. Click "Create"
echo.
echo Your app will be live in 5-10 minutes!
echo.
pause
