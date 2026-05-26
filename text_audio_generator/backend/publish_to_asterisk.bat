@echo off
setlocal

set "SRC=%~dp0..\output_audio"
set "DST=%~dp0..\..\backend\docker-asterisk\audio"

if not exist "%SRC%\output_en.wav" (
  echo Missing "%SRC%\output_en.wav"
  echo Run test_generate.bat or call /generate first.
  exit /b 1
)

if not exist "%SRC%\output_hi.wav" (
  echo Missing "%SRC%\output_hi.wav"
  echo Run test_generate.bat or call /generate first.
  exit /b 1
)

if not exist "%SRC%\output_kn.wav" (
  echo Missing "%SRC%\output_kn.wav"
  echo Run test_generate.bat or call /generate first.
  exit /b 1
)

if not exist "%DST%" mkdir "%DST%"

copy /Y "%SRC%\output_en.wav" "%DST%\message_en.wav" >nul
copy /Y "%SRC%\output_hi.wav" "%DST%\message_hi.wav" >nul
copy /Y "%SRC%\output_kn.wav" "%DST%\message_kn.wav" >nul

docker exec health-seva-asterisk asterisk -rx "dialplan reload"

echo.
echo Published generated audio to Asterisk:
echo   message_en.wav
echo   message_hi.wav
echo   message_kn.wav
echo.
echo Now call 5000 from Zoiper and press:
echo   1 for English
echo   2 for Kannada
echo   3 for Hindi

endlocal
