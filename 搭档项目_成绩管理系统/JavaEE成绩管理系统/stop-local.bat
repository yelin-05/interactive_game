@echo off
setlocal
rem ===== 本机停止 Tomcat =====
set "JAVA_HOME=D:\java\JDK_21"
set "CATALINA_HOME=D:\java\Tomcat\apache-tomcat-9.0.121-windows-x64\apache-tomcat-9.0.121"
call "%CATALINA_HOME%\bin\shutdown.bat"
echo Tomcat stopped.
endlocal
