
@echo off

cd /d "C:\Users\Vaibhav Biradar\OneDrive\Desktop\JobPilotAI"

if not exist logs mkdir logs

echo Starting JobPilot AI...

python scheduler.py >> logs\scheduler.log 2>&1
