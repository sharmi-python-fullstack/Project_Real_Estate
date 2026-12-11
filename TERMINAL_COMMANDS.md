# 📟 Complete Terminal Commands Reference

## 🏗️ Initial Setup (One-Time Only)

### Backend Setup
```powershell
# Navigate to backend
cd backend

# Create virtual environment (already created)
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies (already done)
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt

# Create migrations (already done)
python manage.py makemigrations

# Apply migrations (already done)
python manage.py migrate

# Create superuser (already done)
python manage.py createsuperuser
# Username: admin
# Email: admin@example.com
# Password: admin123

# Seed sample data (already done)
python manage.py seed_data
```

### Frontend Setup
```powershell
# Navigate to frontend
cd frontend

# Install dependencies (already done)
npm install
```

---

## 🚀 Daily Development Commands

### Start Backend Server
```powershell
# Terminal 1 - Backend
cd backend
.\venv\Scripts\Activate.ps1
python manage.py runserver
```
Leave this terminal running. Backend will be at: http://localhost:8000

### Start Frontend Server
```powershell
# Terminal 2 - Frontend (New Terminal)
cd frontend
npm run dev
```
Leave this terminal running. Frontend will be at: http://localhost:5173

---

## 🔄 Reset/Restart Commands

### Stop Servers
- Press `Ctrl + C` in each terminal to stop the servers

### Restart Backend
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py runserver
```

### Restart Frontend
```powershell
cd frontend
npm run dev
```

---

## 🗄️ Database Commands

### View Database Status
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py showmigrations
```

### Reset Database (Nuclear Option)
```powershell
cd backend
.\venv\Scripts\Activate.ps1

# Delete database
Remove-Item db.sqlite3

# Recreate everything
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_data
```

### Reseed Data Only
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py seed_data
```

### Create New Migrations (After Model Changes)
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py makemigrations
python manage.py migrate
```

---

## 🎨 Frontend Commands

### Install New Package
```powershell
cd frontend
npm install <package-name>
```

### Build for Production
```powershell
cd frontend
npm run build
```

### Preview Production Build
```powershell
cd frontend
npm run preview
```

### Clean Install (If Issues)
```powershell
cd frontend
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json
npm install
```

---

## 🔍 Debugging Commands

### Check Django Configuration
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py check
```

### Django Shell (Interactive Python)
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py shell
```

### View Django URLs
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py show_urls  # Requires django-extensions
```

### Test API Endpoints
```powershell
# Using curl (Git Bash or WSL)
curl http://localhost:8000/api/properties/
curl http://localhost:8000/api/agents/
curl http://localhost:8000/api/testimonials/

# Or open in browser
start http://localhost:8000/api/properties/
```

---

## 🧹 Cleanup Commands

### Clear Python Cache
```powershell
cd backend
Get-ChildItem -Recurse -Filter "*.pyc" | Remove-Item
Get-ChildItem -Recurse -Filter "__pycache__" | Remove-Item -Recurse -Force
```

### Clear Frontend Cache
```powershell
cd frontend
Remove-Item -Recurse -Force node_modules/.cache
```

---

## 📦 Package Management

### Update Python Packages
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip list --outdated
pip install --upgrade <package-name>
pip freeze > requirements.txt
```

### Update Node Packages
```powershell
cd frontend
npm outdated
npm update
```

---

## 🔐 Admin Commands

### Create Additional Superuser
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py createsuperuser
```

### Change User Password
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py changepassword admin
```

---

## 🌐 Network/Port Commands

### Check Port Usage
```powershell
# Check port 8000 (Backend)
netstat -ano | findstr :8000

# Check port 5173 (Frontend)
netstat -ano | findstr :5173
```

### Kill Process on Port
```powershell
# Kill backend (port 8000)
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F

# Kill frontend (port 5173)
netstat -ano | findstr :5173
taskkill /PID <PID_NUMBER> /F
```

---

## 🎯 Testing Commands

### Test Backend API
```powershell
# Test properties endpoint
curl http://localhost:8000/api/properties/

# Test with filters
curl "http://localhost:8000/api/properties/?city=Miami"
curl "http://localhost:8000/api/properties/?is_featured=true"

# Test agents
curl http://localhost:8000/api/agents/

# Test testimonials
curl http://localhost:8000/api/testimonials/
```

### Create Test Inquiry (POST)
```powershell
# Using curl
curl -X POST http://localhost:8000/api/inquiries/ ^
  -H "Content-Type: application/json" ^
  -d "{\"full_name\":\"Test User\",\"email\":\"test@example.com\",\"phone\":\"555-0000\",\"inquiry_type\":\"BUY\",\"message\":\"Test inquiry\"}"
```

---

## 📊 Monitoring Commands

### View Django Logs
```powershell
# Backend logs appear in the terminal where manage.py runserver is running
# Watch for errors, API calls, etc.
```

### View Frontend Console
```
Open browser DevTools (F12)
Go to Console tab
Watch for errors, API responses
```

---

## 🔧 Maintenance Commands

### Collect Static Files (Production)
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py collectstatic
```

### Create Backup
```powershell
# Backup database
Copy-Item backend/db.sqlite3 backend/db.backup.sqlite3

# Backup media files
Copy-Item -Recurse backend/media backend/media.backup
```

### Restore Backup
```powershell
# Restore database
Copy-Item backend/db.backup.sqlite3 backend/db.sqlite3

# Restore media
Copy-Item -Recurse backend/media.backup backend/media
```

---

## 🚀 Production Deployment Commands

### Backend (Django)
```powershell
# Update settings for production
# Set DEBUG = False
# Set ALLOWED_HOSTS
# Configure database

# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn realestate_project.wsgi:application --bind 0.0.0.0:8000
```

### Frontend (React)
```powershell
# Build production bundle
cd frontend
npm run build

# Output will be in frontend/dist/
# Deploy this folder to your hosting service
```

---

## 📝 Git Commands (If Using Version Control)

```powershell
# Initialize git
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: Real Estate Agency project"

# Add remote
git remote add origin <your-repo-url>

# Push
git push -u origin main
```

---

## 🎓 Learning Commands

### Open Django Admin
```powershell
start http://localhost:8000/admin
```

### Open Frontend
```powershell
start http://localhost:5173
```

### Open API Documentation
```powershell
start http://localhost:8000/api/
```

---

## ⚡ Quick Reference Card

| Task | Command |
|------|---------|
| Start Backend | `cd backend; .\venv\Scripts\Activate.ps1; python manage.py runserver` |
| Start Frontend | `cd frontend; npm run dev` |
| Access Admin | `http://localhost:8000/admin` |
| Access Website | `http://localhost:5173` |
| Reset Database | `Remove-Item db.sqlite3; python manage.py migrate; python manage.py seed_data` |
| Reseed Data | `python manage.py seed_data` |
| Check Django | `python manage.py check` |
| Stop Server | `Ctrl + C` |

---

## 🆘 Emergency Commands

### Everything Broken? Start Fresh
```powershell
# 1. Stop all servers (Ctrl + C)

# 2. Backend reset
cd backend
.\venv\Scripts\Activate.ps1
Remove-Item db.sqlite3
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_data

# 3. Frontend reset
cd frontend
Remove-Item -Recurse -Force node_modules
npm install

# 4. Restart both servers
# Terminal 1: cd backend; .\venv\Scripts\Activate.ps1; python manage.py runserver
# Terminal 2: cd frontend; npm run dev
```

---

## 📌 Keyboard Shortcuts

- `Ctrl + C` - Stop server
- `Ctrl + Z` then `Y` - Exit Python shell
- `F5` - Refresh browser
- `Ctrl + Shift + R` - Hard refresh browser (clear cache)
- `F12` - Open browser DevTools

---

**Keep this reference handy while developing! 🚀**
