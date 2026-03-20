# Run this once to set up everything
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Write-Host "✅ Backend dependencies installed"
cd frontend
npm install
cd ..
Write-Host "✅ Frontend dependencies installed"
Write-Host "✅ Setup complete. Run: python start.py"
