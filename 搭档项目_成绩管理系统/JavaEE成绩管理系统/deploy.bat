@echo off
setlocal
set "JAVA_HOME=D:\java\jdk-24.0.2"
set "CATALINA_HOME=D:\apache-tomcat-9.0.122"
set "MAVEN_HOME=D:\apache-maven-3.9.16"
set "APP=score-management"
set "URL=http://127.0.0.1:8080/%APP%/"

cd /d "%~dp0"

echo [1/5] Stopping Tomcat ...
if exist "%CATALINA_HOME%\bin\shutdown.bat" call "%CATALINA_HOME%\bin\shutdown.bat" >nul 2>&1
timeout /t 5 /nobreak >nul

echo [2/5] Building war with Maven ...
call "%MAVEN_HOME%\bin\mvn.cmd" -B -DskipTests clean package
if errorlevel 1 (
  echo.
  echo BUILD FAILED - deployment aborted.
  pause
  exit /b 1
)

echo [3/5] Removing old deployment ...
if exist "%CATALINA_HOME%\webapps\%APP%" rmdir /s /q "%CATALINA_HOME%\webapps\%APP%"
if exist "%CATALINA_HOME%\webapps\%APP%.war" del /q "%CATALINA_HOME%\webapps\%APP%.war"

echo [4/5] Copying war ...
copy /y "target\%APP%.war" "%CATALINA_HOME%\webapps\" >nul
if errorlevel 1 (
  echo COPY FAILED.
  pause
  exit /b 1
)

echo [5/5] Starting Tomcat ...
call "%CATALINA_HOME%\bin\startup.bat"

echo.
echo ================================================================
echo   Deployed. Open in browser after ~10 seconds:
echo   %URL%
echo ================================================================
endlocal
