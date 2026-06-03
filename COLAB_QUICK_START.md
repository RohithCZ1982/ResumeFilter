# Google Colab Quick Start

## 🚀 One-Click Setup

Copy and paste this into a Google Colab cell and run it:

```python
# Download and run the setup script
!wget -q https://raw.githubusercontent.com/your-username/ResumeFilter/main/colab_setup.py -O /tmp/colab_setup.py
exec(open('/tmp/colab_setup.py').read())
```

**Or, if not on GitHub yet, use this instead:**

```python
# Install dependencies
!pip install -q streamlit pdfplumber python-docx pandas openpyxl reportlab sentence-transformers torch transformers scikit-learn numpy tqdm pyngrok

# Mount Google Drive
from google.colab import drive
drive.mount('/content/drive')

# Clone the repository
!git clone https://github.com/your-username/ResumeFilter.git /content/resume_matcher
import os
os.chdir('/content/resume_matcher')

# Run the app
!streamlit run app.py --server.port 8501 --logger.level=warning
```

---

## 📋 What the Setup Script Does

1. ✅ Installs all Python dependencies
2. ✅ Mounts your Google Drive
3. ✅ Prompts for ngrok token (for public URL)
4. ✅ Clones the repository (or creates minimal app)
5. ✅ Launches Streamlit with public URL
6. ✅ Keeps session alive automatically

---

## 🔧 Manual Steps (If Script Fails)

**Cell 1:** Install packages
```python
!pip install -q streamlit pdfplumber python-docx pandas openpyxl reportlab sentence-transformers torch transformers scikit-learn numpy tqdm pyngrok
```

**Cell 2:** Mount Drive
```python
from google.colab import drive
drive.mount('/content/drive')
```

**Cell 3:** Get ngrok token
```python
import os
os.environ['NGROK_AUTHTOKEN'] = 'your_token_here'  # From https://dashboard.ngrok.com/
```

**Cell 4:** Clone repo and run
```python
!git clone https://github.com/your-username/ResumeFilter.git /tmp/app
%cd /tmp/app
!streamlit run app.py --server.port 8501
```

**Cell 5 (in new cell, to set up tunnel):**
```python
from pyngrok import ngrok
public_url = ngrok.connect(8501)
print(f'✅ App running at: {public_url}')

# Keep session alive
import time
while True:
    time.sleep(60)
```

---

## 📂 Resume Folder Structure

In your Google Drive, organize like this:

```
My Drive/
└── Resumes/
    ├── candidate_1.pdf
    ├── candidate_2.docx
    ├── candidate_3.txt
    └── JD.txt (or paste job description in app)
```

In the app sidebar, use: `/content/drive/My Drive/Resumes`

---

## 🔑 Getting ngrok Token

1. Go to https://dashboard.ngrok.com/
2. Sign up (free, use Google login)
3. Copy your **Auth Token**
4. Paste when script prompts

---

## 🚨 Common Error: ERR_NGROK_8012

**Error Message:**
```
ERR_NGROK_8012: Traffic successfully made it to the ngrok agent, but the agent failed to establish a connection to the upstream web service at http://localhost:8501. The error encountered was: dial tcp [::1]:8501: connect: connection refused
```

**What it means:** ngrok tried to connect to Streamlit but Streamlit wasn't running yet.

**Fixes (in order):**

1. **Wait longer** — Streamlit can take 30-60 seconds to start in Colab. The updated `colab_setup.py` now waits automatically.

2. **Check app.py exists** and is in the correct folder:
   ```python
   import os
   print(os.listdir('.'))  # Should show app.py
   ```

3. **Verify app.py has no errors:**
   ```python
   # Try importing the modules
   import streamlit as st
   print("✅ Streamlit works")
   ```

4. **Restart and try again:**
   ```python
   # Restart the cell or runtime
   # Runtime → Restart runtime
   ```

5. **Use simpler test app:**
   ```python
   with open('app.py', 'w') as f:
       f.write('''
   import streamlit as st
   st.title("Test App")
   st.write("If you see this, Streamlit is working!")
   ''')
   ```
   Then run:
   ```bash
   !streamlit run app.py --server.port 8501 &
   ```

6. **Try without ngrok first:**
   ```python
   !streamlit run app.py --server.port 8501
   # Click the Colab-generated URL or use localhost:8501 within Colab
   ```

---

| Problem | Solution |
|---------|----------|
| **Installation timeout** | Restart runtime, try again |
| **ERR_NGROK_8012 - Connection refused** | Streamlit didn't start in time. Wait 30-60 seconds, check if `app.py` exists and has no errors. Restart cell if needed. |
| **ngrok AuthToken error** | Get fresh token from https://dashboard.ngrok.com/, make sure it's copied exactly |
| **Streamlit won't start** | Check if `app.py` is in the correct folder; try restarting runtime |
| **Can't access Resumes folder** | Use `/content/drive/My Drive/Resumes` (exact path with spaces) |
| **App loads but shows blank page** | Refresh browser, check browser console for errors (F12) |
| **Session keeps disconnecting** | Add a keep-alive loop to last cell, or restart periodically |
| **"Module not found" error** | Packages didn't install; restart runtime and re-run install cell |

---

## 🎯 Usage

1. Run the setup script
2. Enter ngrok token when prompted
3. Wait for "✅ APP IS RUNNING!" message
4. Click the public URL
5. Enter resume folder path in sidebar
6. Paste or upload job description
7. Click "Run Analysis"
8. Export results to Excel/PDF

---

## 📌 Note

- Keep the Colab tab open while using the app
- Session expires after 30 min of inactivity (add keep-alive loop to prevent)
- Free Colab is limited to ~100 resumes; use more for larger batches

Enjoy! 🎉
