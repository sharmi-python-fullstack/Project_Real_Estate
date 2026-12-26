# Real Estate Agency Landing Page - Full Stack Project

A modern, production-ready full-stack real estate agency landing page built with React (Vite + Tailwind CSS) for the frontend and Django + Django REST Framework for the backend.

## 🏗️ Project Structure

```
├── backend/                    # Django Backend
│   ├── api/                   # Main API app
│   │   ├── management/       # Management commands
│   │   │   └── commands/
│   │   │       └── seed_data.py
│   │   ├── migrations/       # Database migrations
│   │   ├── admin.py          # Django admin configuration
│   │   ├── models.py         # Database models
│   │   ├── serializers.py    # DRF serializers
│   │   ├── urls.py           # API URL routes
│   │   └── views.py          # API views
│   ├── realestate_project/   # Project settings
│   │   ├── settings.py       # Django settings
│   │   └── urls.py           # Main URL configuration
│   ├── manage.py             # Django management script
│   └── requirements.txt      # Python dependencies
│
└── frontend/                   # React Frontend
    ├── src/
    │   ├── components/       # React components
    │   ├── pages/            # Page components
    │   ├── services/         # API services
    │   └── App.jsx           # Main app component
    ├── package.json
    └── vite.config.js
```

## 🚀 Features

### Backend (Django + DRF)
- ✅ RESTful API with Django REST Framework
- ✅ Property listing with advanced filtering (city, type, status, price)
- ✅ Property detail views with image galleries
- ✅ Agent management system
- ✅ Client testimonials
- ✅ Lead capture and inquiry management
- ✅ CORS configuration for React frontend
- ✅ Media file handling for images
- ✅ Django Admin with inline image uploads
- ✅ Sample data seeding command

### Frontend (React + Vite + Tailwind CSS)
- ✅ Modern, responsive design
- ✅ Sticky navigation with smooth scrolling
- ✅ Hero section with search functionality
- ✅ Featured properties grid with filtering
- ✅ Property detail modal with image gallery
- ✅ Agent showcase section
- ✅ Client testimonials carousel
- ✅ Lead capture form with validation
- ✅ Toast notifications
- ✅ Lucide React icons
- ✅ Mobile-first responsive layout

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- Git

## 🛠️ Installation & Setup

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # Mac/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Seed database with sample data:**
   ```bash
   python manage.py seed_data
   ```

7. **Run development server:**
   ```bash
   python manage.py runserver
   ```

   Backend will be available at: `http://localhost:8000`
   Django Admin: `http://localhost:8000/admin`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Run development server:**
   ```bash
   npm run dev
   ```

   Frontend will be available at: `http://localhost:5173`

## 🔌 API Endpoints

### Properties
- `GET /api/properties/` - List all properties with filtering
  - Query params: `city`, `property_type`, `status`, `max_price`, `is_featured`
- `GET /api/properties/<slug>/` - Get property details

### Agents
- `GET /api/agents/` - List all agents

### Testimonials
- `GET /api/testimonials/` - List all testimonials

### Inquiries
- `POST /api/inquiries/` - Create new inquiry/lead

## 🎨 Frontend Components

- **Navbar** - Sticky navigation with smooth scrolling
- **Hero** - Full-width hero with search bar
- **StatsBar** - Agency statistics
- **PropertyGrid** - Featured properties with filtering
- **PropertyModal** - Property detail modal with gallery
- **NeighborhoodHighlights** - Showcase neighborhoods
- **AgentSection** - Meet the team
- **TestimonialSection** - Client reviews
- **ContactSection** - Lead capture form
- **Footer** - Company information

## 🎯 Usage

### Admin Panel
1. Access admin at `http://localhost:8000/admin`
2. Login with superuser credentials
3. Manage properties, agents, testimonials, neighborhoods, and homepage statistics
4. Edit **Site settings** for the brand, hero, section titles, contact information, footer, social links, and assistant copy
5. Edit **Website content** for the remaining visible UI labels and optional images
6. Edit **Inquiry type options** to control the labels in the customer inquiry dropdown
7. Edit an **Inquiry** and change its workflow stage to send the customer the corresponding status email
8. Edit **Inquiry email templates** to change the subject and body for every inquiry stage

### Inquiry workflow and customer emails

The customer form supports Buying a Property, Selling a Property, Renting a Property, Scheduling a Tour, and Booking a Property. The public API sends an acknowledgement when a request is created. In Admin > Inquiries, changing a stage sends the customer an additional email.

Available stages are New inquiry, Buying, Selling, Renting, Tour scheduled, Property booked, Completed, and Cancelled. The email copy is managed in Admin > Inquiry email templates. Configure SMTP variables described in [backend/EMAIL_SETUP.md](backend/EMAIL_SETUP.md) on Render before sending production emails.

### Adding Properties
1. Go to Admin > Properties > Add Property
2. Fill in property details
3. Upload cover image
4. Add gallery images using inline forms
5. Mark as featured for homepage display

### Filtering Properties (Frontend)
Users can filter properties by:
- Status (For Sale, For Rent, Sold)
- City
- Property Type (Apartment, Villa, House, Commercial)
- Maximum Price

## 🔧 Configuration

### CORS Settings (Backend)
Edit `backend/realestate_project/settings.py`:
```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
```

### API Base URL (Frontend)
Edit `frontend/src/services/api.js`:
```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

## 📦 Dependencies

### Backend
- Django 5.0.2
- djangorestframework 3.14.0
- django-cors-headers 4.3.1
- django-filter 24.1
- Pillow 10.2.0
- python-slugify 8.0.4

### Frontend
- React 18+
- Vite 5+
- Tailwind CSS 3+
- Axios
- Lucide React (icons)

## 🚢 Deployment

### Backend Deployment
1. Set `DEBUG = False` in settings.py
2. Configure `ALLOWED_HOSTS`
3. Set up PostgreSQL database
4. Configure static/media file serving
5. Use Gunicorn + Nginx

### Frontend Deployment
1. Build production bundle: `npm run build`
2. Deploy `dist/` folder to hosting service
3. Update API_BASE_URL to production backend URL

## 📄 License

This project is open source and available for educational purposes.

## 👥 Authors

Built as a demonstration of full-stack development with React and Django.

## 🙏 Acknowledgments

- Django REST Framework documentation
- React + Vite documentation
- Tailwind CSS for styling utilities
- Lucide React for beautiful icons
# Deploying to Render with Neon PostgreSQL

This project is deployed manually on Render (no Blueprint). First, create a Neon PostgreSQL database and copy its connection string. Keep this value secret; do not add it to Git.

Create a **Web Service** for the API with these settings:

- Repository: this repository; branch: `main`; root directory: `backend`
- Runtime: Python 3
- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start command: `gunicorn realestate_project.wsgi:application --bind 0.0.0.0:$PORT`
- Health check path: `/api/properties/`
- Environment variables: `DATABASE_URL` (the Neon connection string), `SECRET_KEY` (use Render's Generate button), and `DEBUG=false`

After the API is live, create a **Static Site** for the frontend:

- Repository: this repository; branch: `main`; root directory: `frontend`
- Build command: `npm ci && npm run build`
- Publish directory: `dist`
- Environment variable: `VITE_API_ORIGIN=https://<your-api-service>.onrender.com`

The initial migration loads the demo content exactly once. Uploaded media is not durable on Render's free web service; use cloud object storage before relying on admin uploads in production.

