@echo off
curl -X POST "http://127.0.0.1:8010/generate" ^
  -H "Content-Type: application/json" ^
  -d "{\"text\":\"Take medicine at 8 PM\"}"
