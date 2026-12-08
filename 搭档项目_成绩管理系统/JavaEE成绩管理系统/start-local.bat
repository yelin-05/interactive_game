@echo off
setlocal
rem ===== 本机启动 Tomcat（已在运行则不重复启动） =====
set "JAVA_HOME=D:\java\JDK_21"
set "CATALINA_HOME=D:\java\Tomcat\apache-tomcat-9.0.121-windows-x64\apache-tomcat-9.0.121"
set "APP=score-management"

netstat -ano | findstr ":8080" | findstr /i "LISTENING" >nul
if not errorlevel 1 (
  echo Tomcat is already running: http://127.0.0.1:8080/%APP%/
  exit /b 0
)

if not exist "%CATALINA_HOME%\webapps\%APP%.war" (
  echo WAR not found. Run deploy-local.bat first.
  pause
  exit /b 1
)

call "%CATALINA_HOME%\bin\startup.bat"
echo.
echo Starting Tomcat ... http://127.0.0.1:8080/%APP%/
endlocal
