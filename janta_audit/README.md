# Janata Audit - AI-Powered Public Accountability Ecosystem

A comprehensive platform for tracking government infrastructure projects, public funds, and political donations across India. Built with Flutter, FastAPI, and AI-powered anomaly detection.

## 🎯 Project Overview

Janata Audit is a unified platform where citizens can:
- Track government infrastructure projects at national, state, and local levels
- Monitor public fund allocation and spending
- View political donations and detect potential conflicts of interest
- Submit feedback and photos for projects in their area
- Access AI-powered analysis to identify anomalies and red flags

## 🏗️ Architecture

### Backend (Python + FastAPI + MySQL)
- **FastAPI** for high-performance REST API
- **SQLAlchemy** for database ORM
- **MySQL** for data storage
- **Google AI** for sentiment analysis and anomaly detection

### Frontend (Flutter)
- **Cross-platform** mobile and web application
- **Interactive maps** with project markers
- **Real-time filtering** and search capabilities
- **Image capture** and feedback submission

### Data Engine (Python)
- **Modular scrapers** for 50+ government websites
- **AI anomaly detection** for conflicts of interest
- **Automated data collection** and processing

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Flutter 3.8+
- MySQL 8.0+ or XAMPP
- Node.js (for web deployment)

### Backend Setup

1. **Install dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp env_example.txt .env
# Edit .env with your database credentials
```

3. **Set up database:**
```bash
# Create MySQL database
mysql -u root -p
CREATE DATABASE janta_audit;

# Initialize tables
python init_db.py
```

4. **Start the server:**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Install Flutter dependencies:**
```bash
flutter pub get
```

2. **Run the app:**
```bash
# For mobile
flutter run

# For web
flutter run -d chrome
```

### Data Engine Setup

1. **Install dependencies:**
```bash
cd data_engine
pip install -r ../backend/requirements.txt
```

2. **Run scrapers:**
```bash
python scraper_manager.py
```

3. **Run AI analysis:**
```bash
python ai_brain.py
```

## 📱 Features

### Interactive Map
- **Real-time project markers** with status indicators
- **Advanced filtering** by state, city, department, budget
- **Marker clustering** for better performance
- **Detailed project information** on tap

### AI-Powered Analysis
- **Conflict of Interest Detection**: Identifies when donors are also contractors
- **Budget Anomaly Detection**: Flags unusual budget patterns
- **Sentiment Analysis**: Analyzes public feedback for negative sentiment
- **Confidence Scoring**: Provides risk assessment for each flag

### Crowdsourced Feedback
- **Photo submission** with GPS verification
- **Rating system** (Good/Average/Poor)
- **Comment system** for detailed feedback
- **Location-based validation** (50km radius)

### Data Collection
- **50+ Government Websites** automatically scraped
- **Real-time updates** from multiple sources
- **Data validation** and cleaning
- **Automated anomaly detection**

## 🗄️ Database Schema

### Core Tables
- **Projects**: Infrastructure project details
- **PoliticalDonations**: Political party donations
- **Users**: Citizen registration and location
- **UserFeedback**: Crowdsourced project feedback
- **AIRedFlags**: AI-detected anomalies

### Key Relationships
- Projects ↔ UserFeedback (One-to-Many)
- Projects ↔ AIRedFlags (One-to-Many)
- PoliticalDonations ↔ AIRedFlags (One-to-Many)
- Users ↔ UserFeedback (One-to-Many)

## 🔧 API Endpoints

### Authentication
- `POST /register` - Register new user
- `POST /verify-otp` - Verify mobile OTP

### Projects
- `GET /projects` - List projects with filters
- `GET /projects/{id}` - Get project details
- `POST /projects/submit` - Submit new project

### Feedback
- `POST /feedback` - Submit project feedback
- `GET /projects/{id}/feedback` - Get project feedback

### AI Analysis
- `GET /projects/{id}/red-flags` - Get AI red flags
- `GET /red-flags` - Get all red flags

## 🤖 AI Features

### Anomaly Detection
1. **Conflict of Interest**
   - Matches donor names with contractor names
   - Identifies same-party government connections
   - Calculates confidence scores

2. **Budget Anomalies**
   - Detects unusual budget patterns
   - Correlates with negative feedback
   - Flags potential overruns

3. **Sentiment Analysis**
   - Uses Google AI for comment analysis
   - Identifies negative sentiment patterns
   - Triggers alerts for concerning projects

### Data Sources
- **Central Government**: ECI, NHAI, PMGSY, Smart Cities
- **State Portals**: All major state e-procurement sites
- **Municipal Corporations**: 30+ major cities
- **Bengaluru Specific**: BDA, BWSSB, BMRCL, BESCOM

## 🛡️ Security & Privacy

- **OTP-based authentication** for user registration
- **Location verification** for feedback submission
- **Data encryption** for sensitive information
- **Rate limiting** on API endpoints
- **Input validation** and sanitization

## 📊 Performance

- **Marker clustering** for map performance
- **Pagination** for large datasets
- **Caching** for frequently accessed data
- **Background processing** for AI analysis
- **Optimized queries** with proper indexing

## 🚀 Deployment

### Backend Deployment
```bash
# Using Docker
docker build -t janta-audit-backend .
docker run -p 8000:8000 janta-audit-backend

# Using Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend Deployment
```bash
# Build for web
flutter build web

# Deploy to Firebase/Netlify
firebase deploy
```

### Database Migration
```bash
# Using Alembic
alembic upgrade head
```

## 🔄 Data Pipeline

1. **Scrapers** collect data from government websites
2. **Data validation** and cleaning
3. **Database storage** with proper relationships
4. **AI analysis** runs periodically
5. **Red flags** generated and stored
6. **Frontend** displays real-time data

## 📈 Monitoring

- **API health checks** at `/health`
- **Database connection monitoring**
- **Scraper success/failure tracking**
- **AI analysis performance metrics**
- **User feedback analytics**

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation

## 🔮 Future Enhancements

- **Mobile app** for iOS and Android
- **Real-time notifications** for new projects
- **Advanced analytics** dashboard
- **Machine learning** improvements
- **Blockchain integration** for transparency
- **Multi-language support**

---

**Janata Audit** - Empowering citizens through transparency and accountability.