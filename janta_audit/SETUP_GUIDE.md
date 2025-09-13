# Janata Audit - Complete Setup Guide

This guide will help you set up the complete Janata Audit ecosystem on your local machine.

## 📋 Prerequisites

### Required Software
1. **Python 3.8+** - [Download](https://www.python.org/downloads/)
2. **Flutter 3.8+** - [Installation Guide](https://flutter.dev/docs/get-started/install)
3. **MySQL 8.0+** or **XAMPP** - [Download XAMPP](https://www.apachefriends.org/download.html)
4. **Git** - [Download](https://git-scm.com/downloads)
5. **Node.js** (for web deployment) - [Download](https://nodejs.org/)

### Optional but Recommended
- **Android Studio** (for Android development)
- **Xcode** (for iOS development on macOS)
- **VS Code** with Flutter and Python extensions

## 🚀 Quick Start (Automated)

1. **Clone the repository:**
```bash
git clone <repository-url>
cd janta_audit
```

2. **Run the automated setup:**
```bash
python start_project.py
```

This script will:
- Check all requirements
- Install dependencies
- Set up configuration files
- Start the backend server
- Launch the Flutter app

## 🔧 Manual Setup

### Step 1: Backend Setup

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create virtual environment:**
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
# Copy the example environment file
cp env_example.txt .env

# Edit .env with your database credentials
# DATABASE_URL=mysql+pymysql://root:password@localhost:3306/janta_audit
```

5. **Set up MySQL database:**
```bash
# Start MySQL service
# On Windows with XAMPP: Start Apache and MySQL from XAMPP Control Panel
# On macOS: brew services start mysql
# On Linux: sudo systemctl start mysql

# Create database
mysql -u root -p
CREATE DATABASE janta_audit;
exit
```

6. **Initialize database tables:**
```bash
python init_db.py
```

7. **Start the backend server:**
```bash
python run_server.py
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Step 2: Frontend Setup

1. **Navigate to project root:**
```bash
cd ..  # Go back to project root
```

2. **Get Flutter dependencies:**
```bash
flutter pub get
```

3. **Run the Flutter app:**
```bash
# For web
flutter run -d chrome

# For Android (requires Android Studio/Android SDK)
flutter run -d android

# For iOS (requires Xcode on macOS)
flutter run -d ios
```

### Step 3: Data Engine Setup

1. **Navigate to data engine directory:**
```bash
cd data_engine
```

2. **Install dependencies:**
```bash
pip install -r ../backend/requirements.txt
```

3. **Run scrapers (optional):**
```bash
python scraper_manager.py
```

4. **Run AI analysis (optional):**
```bash
python ai_brain.py
```

## 🔧 Configuration

### Backend Configuration

Edit `backend/.env`:
```env
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/janta_audit
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
GOOGLE_AI_API_KEY=your-google-ai-api-key-here
```

### Flutter Configuration

Update `lib/services/api_service.dart`:
```dart
static const String baseUrl = 'http://localhost:8000'; // Change to your backend URL
```

For mobile devices, use your computer's IP address:
```dart
static const String baseUrl = 'http://192.168.1.100:8000'; // Your computer's IP
```

## 🗄️ Database Setup

### Using XAMPP (Recommended for Windows)

1. **Start XAMPP Control Panel**
2. **Start Apache and MySQL services**
3. **Open phpMyAdmin** (http://localhost/phpmyadmin)
4. **Create database** named `janta_audit`
5. **Run the initialization script:**
```bash
python backend/init_db.py
```

### Using MySQL Command Line

1. **Start MySQL service**
2. **Connect to MySQL:**
```bash
mysql -u root -p
```

3. **Create database:**
```sql
CREATE DATABASE janta_audit;
USE janta_audit;
```

4. **Run initialization:**
```bash
python backend/init_db.py
```

## 🧪 Testing the Setup

### Test Backend API

1. **Health Check:**
```bash
curl http://localhost:8000/health
```

2. **Get Projects:**
```bash
curl http://localhost:8000/projects
```

3. **API Documentation:**
Visit http://localhost:8000/docs in your browser

### Test Flutter App

1. **Launch the app** using `flutter run`
2. **Check if the map loads** with project markers
3. **Test filtering** by state/city
4. **Try submitting feedback** (requires user registration)

## 🐛 Troubleshooting

### Common Issues

#### Backend Issues

**Database Connection Error:**
```
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (2003, "Can't connect to MySQL server")
```
- **Solution**: Ensure MySQL is running and check connection string in `.env`

**Module Not Found Error:**
```
ModuleNotFoundError: No module named 'fastapi'
```
- **Solution**: Activate virtual environment and install dependencies

**Port Already in Use:**
```
OSError: [Errno 48] Address already in use
```
- **Solution**: Change port in `run_server.py` or kill existing process

#### Flutter Issues

**Flutter Command Not Found:**
```
'flutter' is not recognized as an internal or external command
```
- **Solution**: Add Flutter to your PATH or use full path

**Dependencies Error:**
```
Error: No pubspec.yaml file found
```
- **Solution**: Run `flutter pub get` from the project root directory

**Build Error:**
```
Gradle build failed
```
- **Solution**: Update Android SDK, clean project with `flutter clean`

#### Database Issues

**Table Already Exists:**
```
sqlalchemy.exc.ProgrammingError: (pymysql.err.ProgrammingError) (1050, "Table 'projects' already exists")
```
- **Solution**: Drop existing tables or use `python init_db.py drop` first

**Permission Denied:**
```
Access denied for user 'root'@'localhost'
```
- **Solution**: Check MySQL credentials and user permissions

### Getting Help

1. **Check the logs** in the terminal where you started the services
2. **Verify all prerequisites** are installed correctly
3. **Check the API documentation** at http://localhost:8000/docs
4. **Review the README.md** for additional information
5. **Create an issue** on GitHub if problems persist

## 🚀 Production Deployment

### Backend Deployment

1. **Use a production WSGI server:**
```bash
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

2. **Set up reverse proxy** with Nginx
3. **Use environment variables** for configuration
4. **Set up SSL certificates** for HTTPS

### Frontend Deployment

1. **Build for production:**
```bash
flutter build web
```

2. **Deploy to hosting service:**
- Firebase Hosting
- Netlify
- Vercel
- AWS S3 + CloudFront

### Database Deployment

1. **Use managed database service:**
- AWS RDS
- Google Cloud SQL
- Azure Database for MySQL

2. **Set up backups** and monitoring
3. **Configure connection pooling**

## 📊 Monitoring

### Backend Monitoring

- **Health checks** at `/health` endpoint
- **API metrics** with Prometheus/Grafana
- **Log aggregation** with ELK stack
- **Error tracking** with Sentry

### Database Monitoring

- **Query performance** monitoring
- **Connection pool** monitoring
- **Disk space** monitoring
- **Backup verification**

## 🔒 Security Considerations

1. **Change default passwords**
2. **Use environment variables** for secrets
3. **Enable HTTPS** in production
4. **Set up rate limiting**
5. **Implement proper authentication**
6. **Regular security updates**

---

**Need Help?** Check the troubleshooting section above or create an issue on GitHub.
