# Real Estate Agency - Complete Setup Instructions

## 📁 Project Structure

```
real-estate-project/
├── backend/                    # Django Backend
│   ├── api/                   # API Application
│   ├── realestate_project/   # Project Settings
│   ├── media/                # Uploaded Images (created automatically)
│   ├── manage.py
│   ├── requirements.txt
│   └── venv/                 # Virtual Environment
│
├── frontend/                  # React Frontend
│   ├── src/
│   │   ├── components/      # React Components
│   │   ├── pages/           # Page Components
│   │   ├── services/        # API Services
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   └── node_modules/
│
└── README.md
```

## 🚀 Backend Setup (Django + DRF)

### Step 1: Navigate to Backend Directory
```bash
cd backend
```

### Step 2: Activate Virtual Environment

**Windows:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### Step 3: Install Dependencies (If not already installed)
```bash
pip install -r requirements.txt
```

### Step 4: Run Migrations (If not already run)
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 5: Create Superuser (If not already created)
```bash
python manage.py createsuperuser
```
- Username: `admin`
- Email: `admin@example.com`
- Password: `admin123` (or your choice)

### Step 6: Seed Sample Data (If not already seeded)
```bash
python manage.py seed_data
```

### Step 7: Run Django Development Server
```bash
python manage.py runserver
```

✅ Backend should now be running at: **http://localhost:8000**
✅ Django Admin: **http://localhost:8000/admin**

---

## 🎨 Frontend Setup (React + Vite)

### Step 1: Open New Terminal and Navigate to Frontend
```bash
cd frontend
```

### Step 2: Install Dependencies (If not already installed)
```bash
npm install
```

### Step 3: Run Development Server
```bash
npm run dev
```

✅ Frontend should now be running at: **http://localhost:5173**

---

## 🌐 Accessing the Application

### Frontend Website
Open your browser and visit: **http://localhost:5173**

### Django Admin Panel
1. Visit: **http://localhost:8000/admin**
2. Login with:
   - Username: `admin`
   - Password: `admin123` (or what you set)

### API Endpoints
- Properties List: http://localhost:8000/api/properties/
- Property Detail: http://localhost:8000/api/properties/{slug}/
- Agents: http://localhost:8000/api/agents/
- Testimonials: http://localhost:8000/api/testimonials/
- Inquiries: http://localhost:8000/api/inquiries/ (POST)

---

## 🔧 Testing the Application

### 1. Browse Properties
- Visit the homepage
- Use the search bar to filter properties by status, city, type, and price
- Click "View Details" on any property to see the full details

### 2. Property Detail Modal
- Click on any property card
- View the image gallery (use arrows to navigate)
- See full property description and features
- Click "Schedule a Tour" to prefill the contact form

### 3. Contact Form
- Scroll to the contact section
- Fill out the inquiry form
- Submit and check for success message
- View submitted inquiries in Django Admin

### 4. Django Admin
- Login to admin panel
- View and manage:
  - Properties (with inline image uploads)
  - Agents
  - Testimonials
  - Inquiries

---

## 📝 Adding New Properties via Admin

1. Login to Django Admin
2. Go to **Properties** → **Add Property**
3. Fill in all required fields:
   - Title (slug auto-generates)
   - Description
   - Price
   - Status (For Sale, For Rent, Sold)
   - Property Type
   - City and Address
   - Bedrooms, Bathrooms, Area
   - Upload cover image
4. Mark as "Featured" if you want it on homepage
5. Add multiple gallery images using inline forms
6. Save
7. Property will immediately appear on the frontend

---

## 🎯 Key Features to Test

✅ **Search & Filter System**
- Filter by status (For Sale/Rent)
- Filter by city
- Filter by property type
- Set maximum price

✅ **Property Cards**
- Display cover images
- Show status badges
- Display price, bedrooms, bathrooms, area
- Featured badge for special properties

✅ **Property Detail Modal**
- Image gallery with navigation
- Full property description
- Property specifications
- Schedule tour button

✅ **Lead Capture Form**
- Full validation
- Multiple inquiry types
- Success/error handling
- Toast notifications

✅ **Responsive Design**
- Mobile-friendly layout
- Tablet optimization
- Desktop full experience

---

## 🐛 Troubleshooting

### Backend Issues

**Port 8000 already in use:**
```bash
# Kill process on port 8000
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:8000 | xargs kill -9
```

**Database issues:**
```bash
# Delete database and start fresh
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_data
```

**Media files not displaying:**
- Ensure `MEDIA_URL` and `MEDIA_ROOT` are configured in settings.py
- Check that `urlpatterns += static(...)` is in main urls.py

### Frontend Issues

**Port 5173 already in use:**
```bash
# Kill the process
# Windows
netstat -ano | findstr :5173
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:5173 | xargs kill -9
```

**CORS errors:**
- Verify backend settings.py has correct CORS_ALLOWED_ORIGINS
- Ensure django-cors-headers is installed and configured

**API connection issues:**
- Check that backend is running on port 8000
- Verify API_BASE_URL in `frontend/src/services/api.js` is correct

**Images not loading:**
- Check that image URLs use the correct backend URL
- Verify media files are being served in development

---

## 📦 Production Deployment Notes

### Backend
1. Set `DEBUG = False` in settings.py
2. Configure `ALLOWED_HOSTS`
3. Use PostgreSQL instead of SQLite
4. Set up static/media file serving (AWS S3, etc.)
5. Use Gunicorn + Nginx
6. Set environment variables for secrets

### Frontend
1. Update `API_BASE_URL` in api.js to production backend URL
2. Build production bundle: `npm run build`
3. Deploy `dist/` folder to hosting service (Vercel, Netlify, etc.)
4. Configure environment variables

---

## 📚 Additional Commands

### Backend
```bash
# Create new migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Seed sample data
python manage.py seed_data

# Collect static files (production)
python manage.py collectstatic

# Run tests
python manage.py test
```

### Frontend
```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

---

## 🎓 Learning Resources

- **Django:** https://docs.djangoproject.com/
- **Django REST Framework:** https://www.django-rest-framework.org/
- **React:** https://react.dev/
- **Vite:** https://vitejs.dev/
- **Tailwind CSS:** https://tailwindcss.com/

---

## ✨ Next Steps

1. ✅ Complete setup and test all features
2. ✅ Add your own properties via admin
3. ✅ Customize branding and colors
4. ✅ Add more property images
5. ✅ Test inquiry form functionality
6. ✅ Explore filtering and search
7. ✅ Customize content to your needs

---

## 🤝 Support

If you encounter any issues:
1. Check this documentation
2. Review the README.md
3. Check Django and React logs
4. Verify all dependencies are installed
5. Ensure both servers are running

**Happy Building! 🏡**
