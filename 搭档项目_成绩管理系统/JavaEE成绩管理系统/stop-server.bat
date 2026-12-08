@echo off
setlocal
set "JAVA_HOME=D:\java\jdk-24.0.2"
set "CATALINA_HOME=D:\apache-tomcat-9.0.122"

call "%CATALINA_HOME%\bin\shutdown.bat"
echo Tomcat stopped.
endlocal
