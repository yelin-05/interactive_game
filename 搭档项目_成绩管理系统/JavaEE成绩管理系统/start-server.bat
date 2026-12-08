@echo off
setlocal
set "JAVA_HOME=D:\java\jdk-24.0.2"
set "CATALINA_HOME=D:\apache-tomcat-9.0.122"
set "APP=score-management"

netstat -ano | findstr ":8080" | findstr /i "LISTENING" >nul
if not errorlevel 1 (
  echo Tomcat is already running: http://127.0.0.1:8080/%APP%/
  exit /b 0
)

if not exist "%CATALINA_HOME%\webapps\%APP%.war" (
  echo WAR not found. Run deploy.bat first.
  pause
  exit /b 1
)

call "%CATALINA_HOME%\bin\startup.bat"
echo.
echo Starting Tomcat ... http://127.0.0.1:8080/%APP%/
endlocal
