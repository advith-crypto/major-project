@echo off
echo ========================================
echo   Crop Recommendation System
echo   Starting Web Application...
echo ========================================
echo.
echo Starting API Server on http://localhost:8000
echo Frontend will be available at: http://localhost:8000
echo API Documentation at: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python api_server.py
