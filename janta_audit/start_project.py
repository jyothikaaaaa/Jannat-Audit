#!/usr/bin/env python3
"""
Janata Audit Project Startup Script
This script helps you start the entire Janata Audit ecosystem
"""

import subprocess
import sys
import os
import time
from pathlib import Path

def print_banner():
    print("=" * 60)
    print("🚀 JANATA AUDIT - AI-Powered Public Accountability")
    print("=" * 60)
    print()

def check_requirements():
    """Check if all requirements are installed"""
    print("🔍 Checking requirements...")
    
    # Check Python
    try:
        python_version = sys.version_info
        if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
            print("❌ Python 3.8+ is required")
            return False
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    except:
        print("❌ Python not found")
        return False
    
    # Check if we're in the right directory
    if not os.path.exists("backend") or not os.path.exists("lib"):
        print("❌ Please run this script from the project root directory")
        return False
    
    print("✅ Project structure found")
    return True

def setup_backend():
    """Setup and start the backend"""
    print("\n🔧 Setting up backend...")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return False
    
    # Install Python dependencies
    print("📦 Installing Python dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"], 
                      check=True, capture_output=True)
        print("✅ Python dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Python dependencies: {e}")
        return False
    
    # Check if database is configured
    print("🗄️ Checking database configuration...")
    env_file = backend_dir / ".env"
    if not env_file.exists():
        print("⚠️  .env file not found. Creating from template...")
        try:
            with open(backend_dir / "env_example.txt", "r") as src:
                content = src.read()
            with open(env_file, "w") as dst:
                dst.write(content)
            print("✅ .env file created. Please configure your database settings.")
        except:
            print("❌ Failed to create .env file")
            return False
    
    print("✅ Backend setup complete")
    return True

def setup_frontend():
    """Setup the Flutter frontend"""
    print("\n📱 Setting up Flutter frontend...")
    
    # Check if Flutter is installed
    try:
        result = subprocess.run(["flutter", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Flutter found")
        else:
            print("❌ Flutter not found. Please install Flutter first.")
            return False
    except FileNotFoundError:
        print("❌ Flutter not found. Please install Flutter first.")
        return False
    
    # Get Flutter dependencies
    print("📦 Getting Flutter dependencies...")
    try:
        subprocess.run(["flutter", "pub", "get"], check=True, capture_output=True)
        print("✅ Flutter dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Flutter dependencies: {e}")
        return False
    
    print("✅ Frontend setup complete")
    return True

def start_backend():
    """Start the backend server"""
    print("\n🚀 Starting backend server...")
    try:
        # Start the backend server in a subprocess
        backend_process = subprocess.Popen([
            sys.executable, "backend/run_server.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait a moment for the server to start
        time.sleep(3)
        
        # Check if the server is running
        if backend_process.poll() is None:
            print("✅ Backend server started successfully")
            print("🌐 API available at: http://localhost:8000")
            print("📚 API docs at: http://localhost:8000/docs")
            return backend_process
        else:
            print("❌ Backend server failed to start")
            return None
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return None

def start_frontend():
    """Start the Flutter frontend"""
    print("\n📱 Starting Flutter app...")
    print("Choose your target platform:")
    print("1. Web (Chrome)")
    print("2. Android")
    print("3. iOS")
    print("4. Skip frontend for now")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        try:
            subprocess.run(["flutter", "run", "-d", "chrome"], check=True)
        except subprocess.CalledProcessError:
            print("❌ Failed to start Flutter web app")
    elif choice == "2":
        try:
            subprocess.run(["flutter", "run", "-d", "android"], check=True)
        except subprocess.CalledProcessError:
            print("❌ Failed to start Flutter Android app")
    elif choice == "3":
        try:
            subprocess.run(["flutter", "run", "-d", "ios"], check=True)
        except subprocess.CalledProcessError:
            print("❌ Failed to start Flutter iOS app")
    elif choice == "4":
        print("⏭️  Skipping frontend startup")
    else:
        print("❌ Invalid choice")

def main():
    print_banner()
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements check failed. Please fix the issues above.")
        return
    
    # Setup backend
    if not setup_backend():
        print("\n❌ Backend setup failed.")
        return
    
    # Setup frontend
    if not setup_frontend():
        print("\n❌ Frontend setup failed.")
        return
    
    print("\n🎉 Setup complete! Starting services...")
    
    # Start backend
    backend_process = start_backend()
    if not backend_process:
        print("\n❌ Failed to start backend. Please check the logs.")
        return
    
    try:
        # Start frontend
        start_frontend()
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down...")
    finally:
        # Cleanup
        if backend_process:
            backend_process.terminate()
            print("✅ Backend server stopped")

if __name__ == "__main__":
    main()
