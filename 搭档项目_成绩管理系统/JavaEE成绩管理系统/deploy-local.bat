@echo off
setlocal
rem ===== 本机（王文冉电脑）部署脚本：打包 -> 部署 -> 启动 =====
set "JAVA_HOME=D:\java\JDK_21"
set "CATALINA_HOME=D:\java\Tomcat\apache-tomcat-9.0.121-windows-x64\apache-tomcat-9.0.121"
set "MVN=D:\JAVA\IntelliJ IDEA 2025.2.1\plugins\maven\lib\maven3\bin\mvn.cmd"
set "APP=score-management"
cd /d "%~dp0"

echo [1/4] Stopping Tomcat ...
if exist "%CATALINA_HOME%\bin\shutdown.bat" call "%CATALINA_HOME%\bin\shutdown.bat" >nul 2>&1
timeout /t 3 /nobreak >nul

echo [2/4] Building WAR with Maven ...
call "%MVN%" -B -DskipTests clean package
if errorlevel 1 (
  echo.
  echo BUILD FAILED - deployment aborted.
  pause
  exit /b 1
)

echo [3/4] Deploying WAR ...
if exist "%CATALINA_HOME%\webapps\%APP%" rmdir /s /q "%CATALINA_HOME%\webapps\%APP%"
if exist "%CATALINA_HOME%\webapps\%APP%.war" del /q "%CATALINA_HOME%\webapps\%APP%.war"
copy /y "target\%APP%.war" "%CATALINA_HOME%\webapps\" >nul

echo [4/4] Starting Tomcat ...
call "%CATALINA_HOME%\bin\startup.bat"

echo.
echo ================================================================
echo   Deployed. Open after ~10 seconds:
echo   http://127.0.0.1:8080/%APP%/
echo ================================================================
endlocal
