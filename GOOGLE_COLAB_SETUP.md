# Running AI Resume Matcher in Google Colab

Google Colab provides free GPU/TPU computing and a Jupyter notebook environment. You can run the Resume Matcher there with cloud tunneling to access the web interface.

---

## Prerequisites

- Google account (Gmail)
- Access to [Google Colab](https://colab.research.google.com)
- Resume files (PDF, DOCX, TXT) and a job description

---

## Step 1: Create a New Colab Notebook

1. Go to [Google Colab](https://colab.research.google.com)
2. Click **"+ New Notebook"** or **File → New Notebook**
3. Rename it: **"AI Resume Matcher"**

---

## Step 2: Install Dependencies

In the first cell, run:

```python
!pip install streamlit pdfplumber python-docx pandas openpyxl reportlab sentence-transformers transformers scikit-learn numpy torch torchvision tqdm -q
!pip install streamlit-server-state -q
```

Press Shift+Enter to execute. Installation takes 2–3 minutes (you'll see a long output).

---

## Step 3: Set Up Cloud Tunneling

Add this cell to enable public access to your Streamlit app:

```python
!pip install streamlit pyngrok -q -q

# Get your ngrok auth token from https://dashboard.ngrok.com/
import os
os.environ['NGROK_AUTHTOKEN'] = 'your_ngrok_token_here'  # See below for token
```

### Get Your ngrok Token

1. Go to [ngrok Dashboard](https://dashboard.ngrok.com/)
2. Sign up (free) or log in with Google
3. Copy your **Auth Token** from the dashboard
4. Replace `'your_ngrok_token_here'` with your actual token

**Alternative (without ngrok):** Use Streamlit's built-in cloud sharing:
```python
# Install Streamlit Cloud connector
!pip install streamlit-cloud-connector -q
```

---

## Step 4: Create the App Cell

Add a new cell and paste your `app.py` code, or clone the repository:

```python
!git clone https://github.com/your-username/ResumeFilter.git
os.chdir('/content/ResumeFilter')
```

If you don't have it on GitHub yet, manually create the Python files in Colab.

---

## Step 5: Mount Google Drive (Optional)

To access resume files stored in Google Drive:

```python
from google.colab import drive
drive.mount('/content/drive')

# Your resumes are now accessible at:
# /content/drive/My Drive/Resumes/
```

This prompts you to authorize Colab to access your Google Drive.

---

## Step 6: Run Streamlit with Tunneling

### Option A: Using ngrok (Recommended)

```python
import subprocess
import threading
from pyngrok import ngrok

# Start Streamlit in background
def run_streamlit():
    os.system('streamlit run app.py --server.port 8501 --logger.level=warning')

thread = threading.Thread(target=run_streamlit, daemon=True)
thread.start()

# Set up ngrok tunnel
public_url = ngrok.connect(8501)
print(f'\n✅ Streamlit is running at: {public_url}')
print('Access your app from any device using this URL!')
```

### Option B: Using Cloudflare Tunnel (No token needed)

```python
import subprocess
import os

# Install cloudflared
!wget -O cloudflared.zip https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.zip && unzip -o cloudflared.zip

# Run Streamlit
streamlit_process = subprocess.Popen(['streamlit', 'run', 'app.py', '--server.port', '8501', '--logger.level=warning'])

# Create tunnel
tunnel_process = subprocess.Popen(['./cloudflared', 'tunnel', '--url', 'http://localhost:8501'])

print('✅ App is running! Check the tunnel output for your public URL.')
```

---

## Step 7: Upload Resumes (If Not Using Google Drive)

```python
from google.colab import files

print("Select your resume files to upload...")
uploaded = files.upload()

for filename in uploaded.keys():
    print(f'Uploaded: {filename}')

# Files are now in /content/ directory
```

Then reference `/content/filename` in the app sidebar.

---

## Step 8: Use the Application

1. Click the public URL from the tunnel output
2. In the app sidebar:
   - **Folder Path:** `/content/drive/My Drive/Resumes/` (if using Drive) or `/content/` (if uploaded)
   - **Top N Candidates:** 10
   - **Minimum Score:** 40
3. Paste or upload your job description
4. Click **"Run Analysis"**
5. Export results to Excel or PDF

---

## Complete Colab Notebook Example

Here's a ready-to-copy Colab snippet combining all steps:

```python
# Cell 1: Install dependencies
!pip install streamlit pdfplumber python-docx pandas openpyxl reportlab sentence-transformers transformers scikit-learn numpy torch torchvision tqdm pyngrok -q -q

# Cell 2: Import and setup
import os
os.environ['NGROK_AUTHTOKEN'] = 'YOUR_NGROK_TOKEN'

# Cell 3: Mount Google Drive
from google.colab import drive
drive.mount('/content/drive')

# Cell 4: Clone or create app files
!git clone https://github.com/your-username/ResumeFilter.git /content/resume_app
os.chdir('/content/resume_app')

# Cell 5: Run with tunneling
import subprocess
import threading
from pyngrok import ngrok

def run_app():
    os.system('streamlit run app.py --server.port 8501 --logger.level=warning --client.toolbarPosition=bottom')

thread = threading.Thread(target=run_app, daemon=True)
thread.start()

public_url = ngrok.connect(8501)
print(f'\n🚀 Resume Matcher is live at:\n{public_url}')
print('\nAccess from any device. Keep this notebook running!')

# Keep the cell running
import time
while True:
    time.sleep(1)
```

---

## Advantages of Google Colab

✅ **Free GPU/TPU** — Faster embeddings and processing  
✅ **Pre-installed libraries** — Many ML libraries already available  
✅ **Cloud storage** — Direct access to Google Drive  
✅ **Public URL** — Easy team sharing (no local network needed)  
✅ **No setup** — No Python installation required  
✅ **Persistent session** — Runs as long as your notebook is open  

---

## Limitations & Workarounds

| Issue | Solution |
|-------|----------|
| **PDF parsing slow** | Colab has slower disk I/O; keep resumes <50 pages |
| **Session timeout** | Colab sessions reset after 30 min inactivity; add a keep-alive |
| **Public URL changes** | Restart from Step 6; share the new URL with team |
| **Can't upload large files** | Use Google Drive instead; mount with `drive.mount()` |
| **Memory limit (12 GB)** | Colab is sufficient for 100+ resumes; beyond that, use Windows/Linux |

---

## Keep Your Session Alive

Colab disconnects after 30 minutes of inactivity. Add this to keep it running:

```python
# Add to the last cell after starting the app
import time
from IPython.display import clear_output

for i in range(1440):  # 24 hours
    time.sleep(60)
    clear_output(wait=True)
    print(f'✅ Session alive. Runtime: {i} minutes')
```

---

## Troubleshooting

### ❌ "Module not found" or import errors
- Dependencies didn't install fully
- **Fix:** Re-run Step 2, then restart runtime (Runtime → Restart)

### ❌ "ngrok AuthToken not valid"
- Wrong or missing token
- **Fix:** Get fresh token from [ngrok Dashboard](https://dashboard.ngrok.com/), paste full token

### ❌ "Port already in use"
- Another process is using port 8501
- **Fix:** Change to different port:
  ```python
  streamlit run app.py --server.port 8502
  ngrok.connect(8502)
  ```

### ❌ "CPU/GPU out of memory"
- Too many concurrent processes
- **Fix:** Reduce **Top N Candidates** or **restart runtime** (Runtime → Factory reset)

### ❌ "PDF file reads as empty or garbled"
- File corruption or encoding
- **Fix:** Re-upload or convert PDF to TXT

---

## Comparing: Colab vs Windows vs Docker

| Feature | Colab | Windows | Linux |
|---------|-------|---------|-------|
| **Setup time** | 5 min | 20 min | 15 min |
| **Cost** | Free | Free | Free |
| **Speed** | Fast (GPU) | CPU-dependent | CPU-dependent |
| **Collaboration** | Instant (URL share) | Local network | Docker share |
| **File access** | Google Drive | Local folders | Local folders |
| **Ideal for** | Teams, demos | Daily use | Production |

---

## ⚡ Faster Alternative: Automated Setup Script

Instead of manual steps, download and run the automatic setup script:

📄 See [colab_setup.py](colab_setup.py) — copies entire setup into one Colab cell  
📄 See [COLAB_QUICK_START.md](COLAB_QUICK_START.md) — quick reference with one-click commands

---

## Next Steps

1. **Deploy to production:** Use Google Cloud Run, AWS Lambda, or Heroku
2. **Add authentication:** Secure with login (Firebase, Auth0)
3. **Store results:** Save to Google Sheets or database
4. **Automate:** Schedule batch runs with Cloud Tasks

Enjoy using Resume Matcher in the cloud! ☁️
