#!/usr/bin/env python3
"""
AI Resume Matcher - Google Colab Setup & Runner
Copy and run this entire script in a Google Colab cell to launch the app instantly.
No additional setup required!
"""

import subprocess
import sys
import os
import time
from pathlib import Path

def run_command(cmd, description=""):
    """Execute shell command with status feedback"""
    if description:
        print(f"\n📦 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=True)
        if result.stdout:
            print(result.stdout[:500])  # Show first 500 chars
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e.stderr}")
        return False

def install_dependencies():
    """Install all required packages"""
    print("\n" + "="*60)
    print("🚀 INSTALLING DEPENDENCIES")
    print("="*60)
    
    packages = [
        "streamlit>=1.32.0",
        "pdfplumber>=0.11.0",
        "python-docx>=1.1.0",
        "pandas>=2.2.0",
        "openpyxl>=3.1.0",
        "reportlab>=4.1.0",
        "sentence-transformers>=2.6.0",
        "torch>=2.2.0",
        "transformers>=4.39.0",
        "scikit-learn>=1.4.0",
        "numpy>=1.26.0",
        "tqdm>=4.66.0",
        "pyngrok>=5.2.0",
    ]
    
    install_cmd = f"pip install -q {' '.join(packages)}"
    return run_command(install_cmd, "Installing Python packages")

def mount_google_drive():
    """Mount Google Drive for resume access"""
    print("\n" + "="*60)
    print("📁 MOUNTING GOOGLE DRIVE")
    print("="*60)
    
    try:
        from google.colab import drive
        if not os.path.exists('/content/drive'):
            drive.mount('/content/drive')
            print("✅ Google Drive mounted at /content/drive")
        else:
            print("✅ Google Drive already mounted")
        return True
    except ImportError:
        print("⚠️ Not running in Google Colab (Drive mount unavailable)")
        return False

def setup_ngrok():
    """Set up ngrok tunnel for public URL"""
    print("\n" + "="*60)
    print("🔗 SETTING UP NGROK TUNNEL")
    print("="*60)
    
    token = input("\n🔑 Enter your ngrok Auth Token (get from https://dashboard.ngrok.com/):\n> ").strip()
    
    if not token:
        print("⚠️ Skipping ngrok. App will run on localhost only.")
        return None
    
    os.environ['NGROK_AUTHTOKEN'] = token
    print("✅ ngrok token configured")
    return token

def clone_repository():
    """Clone the Resume Matcher repository"""
    print("\n" + "="*60)
    print("📥 SETTING UP RESUME MATCHER")
    print("="*60)
    
    repo_url = "https://github.com/your-username/ResumeFilter.git"
    repo_path = "/content/resume_matcher_app"
    
    use_download = input("\nDo you have the code on GitHub? (y/n): ").strip().lower()
    
    if use_download == 'y':
        repo_url = input("Enter your GitHub repo URL:\n> ").strip()
        if run_command(f"git clone {repo_url} {repo_path}", "Cloning repository"):
            os.chdir(repo_path)
            print(f"✅ Repository cloned to {repo_path}")
            return repo_path
    
    # Alternative: Create files manually
    print("\n📝 Creating app files locally...")
    os.makedirs(repo_path, exist_ok=True)
    
    # Create minimal app structure with instructions
    readme = f"""
# Resume Matcher Setup
Files have been created in {repo_path}

To use this app:
1. Upload your resume files (PDF/DOCX/TXT) to Google Drive
2. Place job description as JD.txt in the same folder
3. Update the folder path in the sidebar when app starts

For full source code, clone from your GitHub repository.
"""
    
    Path(repo_path).mkdir(exist_ok=True)
    print(f"✅ App directory created at {repo_path}")
    os.chdir(repo_path)
    return repo_path

def create_minimal_app():
    """Create minimal app files if needed"""
    app_code = '''
import streamlit as st
from pathlib import Path

st.set_page_config(page_title="Resume Matcher", layout="wide")
st.title("🎯 AI Resume Matcher")

st.info("""
✅ Streamlit is running! 

**Setup Instructions:**
1. Upload resumesfolder to Google Drive
2. Paste job description in sidebar
3. Click 'Analyze'

For full application, ensure all source files are present:
- app.py, matcher.py, resume_parser.py, utils.py
""")

st.sidebar.header("Configuration")
folder_path = st.sidebar.text_input(
    "Resume Folder Path",
    "/content/drive/My Drive/Resumes"
)
st.sidebar.info(f"Will scan: {folder_path}")
'''
    
    if not Path("app.py").exists():
        with open("app.py", "w") as f:
            f.write(app_code)
        print("✅ Created minimal app.py")

def test_imports():
    """Test if all required modules can be imported"""
    print("\n📋 Testing module imports...")
    required_modules = [
        'streamlit', 'pdfplumber', 'docx', 'pandas', 
        'openpyxl', 'reportlab', 'sentence_transformers', 
        'torch', 'transformers', 'sklearn', 'numpy'
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"  ✅ {module}")
        except ImportError as e:
            print(f"  ❌ {module}: {e}")
            missing.append(module)
    
    if missing:
        print(f"\n❌ Missing modules: {', '.join(missing)}")
        print("Fix: Run this in a new cell:")
        print(f"!pip install -q {' '.join(missing)}")
        return False
    
    print("✅ All modules available")
    return True

def run_streamlit_app(ngrok_token=None):
    """Launch Streamlit app with tunneling"""
    print("\n" + "="*60)
    print("🎬 LAUNCHING STREAMLIT APP")
    print("="*60)
    
    import threading
    import subprocess
    from pyngrok import ngrok
    
    # Check if app.py exists
    if not os.path.exists("app.py"):
        print("❌ app.py not found in current directory")
        print(f"📍 Current directory: {os.getcwd()}")
        print(f"📁 Files here: {os.listdir('.')}")
        return
    
    # Test imports first
    if not test_imports():
        return
    
    # Check if port is already in use
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(('127.0.0.1', 8501)) == 0:
                print("⚠️ Port 8501 is already in use")
                print("Fix: Restart the runtime or use a different port")
                return
    except:
        pass
    
    # Run Streamlit with output capture for debugging
    print("⏳ Starting Streamlit (capturing output for debugging)...")
    
    proc = None
    try:
        proc = subprocess.Popen(
            [
                "streamlit", "run", "app.py",
                "--server.port", "8501",
                "--server.address", "127.0.0.1",
                "--logger.level", "warning"
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
    except Exception as e:
        print(f"❌ Failed to start Streamlit: {e}")
        return
    
    # Wait for Streamlit to start listening
    print("⏳ Waiting for Streamlit to start (up to 60 seconds)...")
    
    # Give more time and check output
    start_time = time.time()
    timeout = 60
    started = False
    
    while time.time() - start_time < timeout:
        # Check if process is still running
        if proc.poll() is not None:
            # Process exited
            stdout, stderr = proc.communicate()
            print("❌ Streamlit crashed on startup")
            print("\n📋 Error output:")
            if stderr:
                print(stderr[-1000:])  # Last 1000 chars
            if stdout:
                print(stdout[-1000:])
            return
        
        # Check if port is listening
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            if s.connect_ex(('127.0.0.1', 8501)) == 0:
                started = True
                break
        
        time.sleep(1)
        elapsed = int(time.time() - start_time)
        print(f"  ⏱️ {elapsed}s... waiting for Streamlit")
    
    if not started:
        print("❌ Streamlit failed to start on port 8501")
        print("📝 This may happen if:")
        print("   - app.py has Python syntax errors")
        print("   - Required modules are missing (see above)")
        print("   - Port 8501 is already in use")
        print("\n🔧 Debugging steps:")
        print("   1. Kill the process: !pkill -f 'streamlit'")
        print("   2. Test import: !python -c 'import streamlit; print(streamlit.__version__)'")
        print("   3. Test app syntax: !python -m py_compile app.py")
        print("   4. Try running directly: !streamlit run app.py --server.port 8502")
        return
    
    print("✅ Streamlit is running on port 8501")
    
    # Set up tunnel
    if ngrok_token:
        try:
            print("🔗 Connecting ngrok tunnel...")
            public_url = ngrok.connect(8501)
            print("\n" + "="*60)
            print("✅ APP IS RUNNING!")
            print("="*60)
            print(f"\n🌐 Public URL: {public_url}")
            print("\n📝 You can access this URL from any device!")
            print("⚠️ Keep this notebook tab open while using the app")
            print("\n💡 Tip: Open app in a new tab for best experience")
            
            # Keep session alive
            print("\n⏱️ Keeping session alive...")
            try:
                while True:
                    time.sleep(60)
            except KeyboardInterrupt:
                print("\n\n⏸️ App stopped by user")
                
        except Exception as e:
            print(f"❌ ngrok error: {e}")
            print("\n📝 Troubleshooting:")
            print("   - Check your ngrok token is correct")
            print("   - Ensure you have internet connection")
            print(f"   - App is still accessible at http://localhost:8501 (Colab only)")
    else:
        print("\n✅ App is running on localhost:8501")
        print("(Accessible only within this Colab notebook)")

def main():
    """Main setup sequence"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  🚀 AI RESUME MATCHER - GOOGLE COLAB LAUNCHER 🚀".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    # Step 1: Dependencies
    if not install_dependencies():
        print("❌ Dependency installation failed")
        return
    
    # Step 2: Google Drive
    mount_google_drive()
    
    # Step 3: ngrok Token
    ngrok_token = setup_ngrok()
    
    # Step 4: Get code
    app_path = clone_repository()
    
    # Step 5: Create minimal app if needed
    create_minimal_app()
    
    # Step 6: Run app
    print("\n" + "="*60)
    response = input("Ready to launch? (y/n): ").strip().lower()
    if response == 'y':
        run_streamlit_app(ngrok_token)
    else:
        print("⏸️ Setup complete. Run resume_matcher_app manually when ready.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Setup interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
