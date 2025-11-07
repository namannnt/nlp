@echo off
echo ========================================
echo SimplifyRead ML Grammar Installation
echo ========================================
echo.
echo This will install ML-based grammar correction
echo Requires: ~2GB download for transformer models
echo.
pause

cd backend

echo.
echo Installing transformers and dependencies...
pip install transformers torch sentencepiece protobuf

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Restart the API server
echo 2. Test with: python test_improved_system.py
echo.
pause
