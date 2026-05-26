Set-Location "$PSScriptRoot\backend"
.\venv\Scripts\pip install gTTS pydub -q
.\venv\Scripts\python scripts\generate_ivr_audio.py
Write-Host ""
Write-Host "Copy generated WAV files to Asterisk sounds folder on your server."
