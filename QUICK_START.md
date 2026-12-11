# ⚡ Quick Start Guide - Real Estate Agency

## 🚀 Start the Application (Both Servers)

### Terminal 1 - Backend (Django)
```bash
cd backend
.\venv\Scripts\Activate.ps1
python manage.py runserver
```
✅ Backend running at: http://localhost:8000

### Terminal 2 - Frontend (React)
```bash
cd frontend
npm run dev
```
✅ Frontend running at: http://localhost:5173

---

## 🌐 Access Points

| Service | URL | Credentials |
|---------|-----|-------------|
| **Main Website** | http://localhost:5173 | N/A |
| **Django Admin** | http://localhost:8000/admin | admin / admin123 |
| **API Root** | http://localhost:8000/api/ | N/A |

---

## ✨ Quick Feature Tour

### 1. Homepage (5 seconds)
- Open http://localhost:5173
- See hero section with search bar
- View featured properties

### 2. Search Properties (10 seconds)
- Use search bar in hero section
- Select filters (Status, City, Type, Price)
- Click "Search" to filter properties

### 3. Property Details (10 seconds)
- Click "View Details" on any property
- Browse image gallery (use arrows)
- Read full description
- Click "Schedule a Tour"

### 4. Submit Inquiry (15 seconds)
- Fill out contact form
- Select inquiry type
- Submit and see success message

### 5. Admin Panel (20 seconds)
- Visit http://localhost:8000/admin
- Login: admin / admin123
- View Properties, Agents, Testimonials, Inquiries
- Try adding a new property with images

---

## 📊 Sample Data Included

✅ **6 Properties**
- Luxury villas, apartments, houses
- Different cities and price ranges
- Featured and regular listings

✅ **4 Agents**
- Complete profiles with contact info
- Different specializations

✅ **6 Testimonials**
- 5-star reviews from clients
- Different client types

---

## 🎯 Key URLs to Test

```
Frontend:
http://localhost:5173                    - Main website
http://localhost:5173/#properties       - Properties section
http://localhost:5173/#agents           - Agents section
http://localhost:5173/#contact          - Contact form

Backend API:
http://localhost:8000/api/properties/              - All properties (JSON)
http://localhost:8000/api/properties/?city=Miami   - Filter by city
http://localhost:8000/api/agents/                  - All agents (JSON)
http://localhost:8000/api/testimonials/            - All testimonials (JSON)

Admin:
http://localhost:8000/admin/                       - Admin dashboard
http://localhost:8000/admin/api/property/          - Manage properties
http://localhost:8000/admin/api/inquiry/           - View inquiries
```

---

## 🔥 Pro Tips

1. **Search is Smart**: Try searching by city name from the sample data (Miami, New York, Austin, etc.)
2. **Featured Badge**: Properties marked as "Featured" in admin appear first on homepage
3. **Image Gallery**: Upload multiple images per property in admin for the gallery view
4. **Inquiry Tracking**: All form submissions are saved and viewable in admin
5. **Filter Testing**: Try combining multiple filters (e.g., "FOR_SALE" + "Miami" + max price $1,000,000)

---

## 🛠️ Common Tasks

### Add a New Property
```
1. Go to Admin → Properties → Add Property
2. Fill title, description, price
3. Set status and type
4. Add location details
5. Upload cover image
6. Mark as featured (optional)
7. Add gallery images (inline)
8. Save
```

### View Form Submissions
```
1. Go to Admin → Inquiries
2. See all submitted forms
3. Filter by inquiry type
4. View contact details
```

### Change Featured Properties
```
1. Go to Admin → Properties
2. Check/uncheck "Featured" column
3. Save
4. Refresh frontend to see changes
```

---

## ⚠️ Troubleshooting

**Backend not starting?**
- Check if port 8000 is free
- Activate virtual environment first
- Run `python manage.py check`

**Frontend not loading?**
- Check if port 5173 is free
- Run `npm install` if needed
- Clear browser cache

**No images showing?**
- Backend must be running (serves media files)
- Check MEDIA_URL in settings.py
- Try uploading new images in admin

**CORS errors?**
- Verify CORS_ALLOWED_ORIGINS in backend settings
- Restart backend server after changes

---

## 📸 Screenshots to Expect

1. **Hero Section**: Large banner with search bar
2. **Stats Bar**: 4 statistics in colored boxes
3. **Property Cards**: Grid of 3-6 properties with images
4. **Property Modal**: Full-screen details with gallery
5. **Agent Cards**: Team member profiles
6. **Testimonial Cards**: Client reviews with ratings
7. **Contact Form**: Professional inquiry form

---

## 🎨 Customization Quick Wins

1. **Change Colors**: Edit `frontend/tailwind.config.js`
2. **Update Logo**: Change "Elite Estates" text in Navbar.jsx
3. **Modify Content**: Edit component text directly
4. **Add Properties**: Use Django admin
5. **Change Images**: Upload via admin or use Unsplash URLs

---

## 🚦 System Status Check

Before testing, verify:
- ✅ Backend server running (http://localhost:8000)
- ✅ Frontend server running (http://localhost:5173)
- ✅ No console errors in browser
- ✅ Database has sample data
- ✅ Admin login works

---

## 🎓 What You're Seeing

**Frontend (React):**
- Modern, responsive design
- Real-time search and filtering
- Modal for property details
- Form validation
- Toast notifications

**Backend (Django):**
- RESTful API endpoints
- Database models for all entities
- Admin panel for content management
- CORS enabled for React
- Media file handling

**Integration:**
- Axios for API calls
- Dynamic data loading
- Form submission handling
- Image serving from backend

---

## ⏭️ Next: See SETUP_INSTRUCTIONS.md for detailed documentation

**Enjoy exploring your new real estate platform! 🏡✨**
