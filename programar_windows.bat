@echo off
REM Crea una tarea en el Programador de tareas de Windows que actualiza el dashboard cada dia a las 8:00.
schtasks /Create /TN "Dashboard IFEMA" /TR "\"%~dp0actualizar.bat\"" /SC DAILY /ST 08:00 /F
echo.
echo Tarea creada. Puedes verla en el Programador de tareas con el nombre "Dashboard IFEMA".
echo El dashboard queda en: %~dp0public\index.html
pause
