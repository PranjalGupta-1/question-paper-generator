# Question Paper Generator

A professional web application for creating customized exam question papers. Built with Django REST Framework (backend) and React + Vite (frontend).

![Question Paper Generator](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/Python-3.10+-green.svg)
![Django](https://img.shields.io/badge/Django-4.2+-green.svg)
![React](https://img.shields.io/badge/React-18.2+-blue.svg)

## Features

- 📚 Support for multiple classes (Class 6-12)
- 📝 Question bank with multiple sections (MCQ, Short Answer, Long Answer, Case Studies)
- 🎯 Unit-wise weightage management
- 📊 Statistics and analytics dashboard
- 🖨️ Print-ready question papers
- 🌓 Dark/Light theme support
- 📐 LaTeX support for mathematical equations

## Project Structure

```
question-paper-generator/
├── backend/                 # Django REST Framework API
│   ├── api/                 # Main API application
│   │   ├── models.py        # Database models
│   │   ├── views.py         # API views
│   │   ├── serializers.py   # DRF serializers
│   │   ├── urls.py          # URL routing
│   │   └── admin.py         # Django admin config
│   ├── core/                # Django project settings
│   │   ├── settings.py      # Main settings
│   │   ├── urls.py          # Root URL config
│   │   └── wsgi.py          # WSGI config
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/                # React + Vite frontend
│   ├── src/
│   │   ├── QuestionPaperGenerator.jsx
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
│
└── README.md
```

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/classes/` | GET | List all classes |
| `/api/classes/{id}/` | GET | Get class details with units/chapters |
| `/api/classes/{id}/weightage/` | GET | Get unit weightage for a class |
| `/api/classes/{id}/statistics/` | GET | Get statistics for a class |
| `/api/chapters/` | GET | List chapters (filterable by class_id) |
| `/api/chapters/{id}/` | GET | Get chapter with questions |
| `/api/questions/` | GET | List questions (with filters) |
| `/api/papers/generate/` | POST | Generate question paper |
| `/api/dashboard/` | GET | Get dashboard statistics |
| `/api/weightage/` | POST | Calculate weightage distribution |

## Configuration

### Backend Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | Auto-generated |
| `DEBUG` | Debug mode | `True` |
| `ALLOWED_HOSTS` | Allowed hosts (comma-separated) | `localhost,127.0.0.1` |
| `DATABASE_URL` | Database URL (PostgreSQL) | SQLite |
| `CORS_ALLOWED_ORIGINS` | CORS origins (comma-separated) | `http://localhost:3000` |

### Frontend Configuration

The API base URL is configured in `QuestionPaperGenerator.jsx`:

```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

For production, update this to your deployed API URL.

## Deployment

### Backend (Render/Railway/Heroku)

1. Set environment variables in your deployment platform
2. Use `gunicorn` for production: `gunicorn core.wsgi:application`
3. Run migrations: `python manage.py migrate`
4. Collect static files: `python manage.py collectstatic`

### Frontend (Vercel/Netlify)

1. Update `API_BASE_URL` to your production API URL
2. Build: `npm run build`
3. Deploy the `dist` folder

## Database Models

- **SchoolClass**: Represents school classes (Class 6-12)
- **Unit**: Units within a class with weightage
- **Chapter**: Chapters within units
- **Question**: Questions with sections, marks, difficulty
- **PaperTemplate**: Templates for paper generation
- **GeneratedPaper**: Saved generated papers

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Support

For issues and feature requests, please open an issue on GitHub.
