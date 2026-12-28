@echo off
REM ============================================================
REM  dr Natalija Djuric - lokalni server
REM  Dvoklik na ovaj fajl pokrece sajt na http://localhost:8080
REM  Server radi dok je ovaj prozor otvoren. Zatvori prozor
REM  (ili pritisni Ctrl+C) da ga ugasis.
REM ============================================================

title Sajt - dr Natalija Djuric (localhost:8080)
cd /d "%~dp0site"

if not exist "index.html" (
    echo.
    echo  GRESKA: ne mogu da nadjem site\index.html
    echo  Pokreni prvo:  python build.py
    echo.
    pause
    exit /b 1
)

echo.
echo   Sajt se pokrece...
echo   Adresa:  http://localhost:8080
echo.
echo   Ostavi ovaj prozor otvoren dok pregledas sajt.
echo   Za gasenje: zatvori prozor ili pritisni Ctrl+C
echo.

start "" http://localhost:8080
python "%~dp0serve.py" 8080

echo.
echo   Server je zaustavljen.
pause
