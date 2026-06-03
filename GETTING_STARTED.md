# Getting Started — AI Resume Matcher on Windows

## Prerequisites

- **Windows 10 or later**
- **Python 3.9 or higher** (3.10+ recommended)
- **Git** (optional, for cloning the repository)

---

## Step 1: Verify Python Installation

1. Open **Command Prompt** (Win + R → type `cmd` → Enter)
2. Check your Python version:
   ```bash
   python --version
   ```
   You should see `Python 3.9.x` or higher. If Python is not recognized, install it from [python.org](https://www.python.org/downloads/) with the **"Add Python to PATH"** checkbox enabled.

3. Verify pip is installed:
   ```bash
   pip --version
   ```

---

## Step 2: Navigate to the Project Directory

```bash
cd c:\Softwares\ResumeFilter
```

---

## Step 3: Create a Virtual Environment (Recommended)

A virtual environment isolates dependencies for this project and prevents conflicts with other Python applications.

```bash
python -m venv venv
```

Activate the virtual environment:

**For Command Prompt:**
```bash
venv\Scripts\activate
```

**For PowerShell:**
```powershell
venv\Scripts\Activate.ps1
```

After activation, your prompt will show `(venv)` at the start.

---

## Step 4: Install Dependencies

With the virtual environment activated, you need to install dependencies in a specific order on Windows because PyTorch requires special handling.

### Step 4a: Install PyTorch (CPU version - recommended for most users)

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

**Alternative (GPU support — NVIDIA only):**
If you have an NVIDIA GPU and CUDA installed, use:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Step 4b: Install remaining dependencies

```bash
pip install -r requirements.txt
```

This will install:
- **streamlit** — Web UI framework
- **sentence-transformers** — AI embeddings for semantic matching
- **pdfplumber** — PDF text extraction
- **python-docx** — DOCX text extraction
- **pandas** — Data handling
- **transformers** — AI model utilities
- **openpyxl & reportlab** — Excel & PDF export

> **⚠️ First-time setup note:** The first run will download the embedding model (~500 MB). This is normal and happens automatically.

---

## Step 5: Run the Application

```bash
streamlit run app.py
```

After a few seconds, the app will launch automatically in your default browser at:
```
http://localhost:8501
```

If the browser doesn't open, manually visit the URL above.

---

## Step 6: Prepare Your Data

### Folder Structure
Create a folder with your resume files (PDF, DOCX, or TXT):
```
Resumes/
├── candidate_1.pdf
├── candidate_2.docx
├── candidate_3.txt
└── ...
```

### Job Description
You can either:
- **Paste** the job description directly in the app (Paste Text tab)
- **Upload** a JD file (PDF, DOCX, or TXT) using the Upload File tab

---

## Step 7: Run the Analysis

1. In the app's sidebar:
   - Enter the full path to your resumes folder (e.g., `c:\Users\YourName\Desktop\Resumes`)
   - Adjust **"Top N Candidates"** (how many to display)
   - Set **"Minimum Score Threshold"** (0–100, default 40)

2. Click the **"Run Analysis"** button

3. Results will display with:
   - **Match percentage** for each candidate
   - **Matching keywords** from the JD
   - **Experience estimate**
   - **Candidate details** and full resume preview

---

## Step 8: Export Results

After analysis, use the export buttons at the bottom:
- **Export to Excel** — Detailed spreadsheet with match scores and keywords
- **Export to PDF** — Professional report for stakeholders

---

## Troubleshooting

### ❌ "Failed building wheel for safetensors", "cryptography", "httptools", or "pyarrow"
- Missing C++ build tools on Windows
- **Fix:** Install Microsoft C++ Build Tools:
  1. Download from: https://visualstudio.microsoft.com/downloads/ → scroll to "All Downloads" → "Tools for Visual Studio"
  2. Select **"Microsoft C++ Build Tools"** → Download and run installer
  3. In the installer, check **"Desktop development with C++"** and click Install
  4. Restart your command prompt and try again:
     ```bash
     pip install -r requirements.txt
     ```
  
  **Alternative (faster):** If you already have Visual Studio installed, just ensure the "Desktop development with C++" workload is installed.

### ❌ "No matching distribution found for torch>=2.2.0"
- PyTorch requires special installation on Windows
- **Fix:** Install PyTorch separately from the official index before running `pip install -r requirements.txt`:
  ```bash
  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
  ```
  Then install the remaining dependencies:
  ```bash
  pip install -r requirements.txt
  ```

### ❌ "python: command not found" or "not recognized"
- Python is not installed or not in PATH
- **Fix:** Reinstall Python from [python.org](https://www.python.org/downloads/) with **"Add Python to PATH"** checked
- Restart Command Prompt after installing

### ❌ "No module named 'streamlit'" (ModuleNotFoundError)
- Dependencies not installed
- **Fix:** Ensure virtual environment is activated (you should see `(venv)` in your prompt), then run:
  ```bash
  pip install -r requirements.txt
  ```

### ❌ "CUDA out of memory" or GPU errors
- Your GPU doesn't have enough VRAM
- **Fix:** The app will fall back to CPU automatically (slower but functional)

### ❌ PDF/DOCX files not parsing correctly
- File format may be corrupted or encrypted
- **Fix:** Try exporting the file again or converting to TXT

### ❌ Embedding model won't download
- Network issue or disk space
- **Fix:** Check your internet connection and ensure you have **1 GB free space**. Restart the app.

### ❌ Port 8501 already in use
- Another application is using the same port
- **Fix:** Run on a different port:
  ```bash
  streamlit run app.py --server.port 8502
  ```

---

## Deactivating the Virtual Environment

To exit the virtual environment, simply type:
```bash
deactivate
```

---

## Quick Reference Commands

| Task                          | Command                              |
|-------------------------------|--------------------------------------|
| Navigate to project           | `cd c:\Softwares\ResumeFilter`      |
| Activate venv (CMD)           | `venv\Scripts\activate`             |
| Activate venv (PowerShell)    | `venv\Scripts\Activate.ps1`         |
| Install dependencies          | `pip install -r requirements.txt`   |
| Run the app                   | `streamlit run app.py`              |
| Deactivate venv               | `deactivate`                        |
| Install specific package      | `pip install package_name`          |
| List installed packages       | `pip list`                          |

---

## Next Steps

1. Read [CLAUDE.md](CLAUDE.md) for project architecture and design decisions
2. Explore [skills.md](skills.md) for feature details and extension ideas
3. Check [GOOGLE_COLAB_SETUP.md](GOOGLE_COLAB_SETUP.md) if you'd prefer to run in the cloud instead
4. Customize the scoring logic, export formats, or supported file types as needed

---

## Need Help?

- Check the troubleshooting section above
- Review the in-app help tab in the Streamlit sidebar
- Examine log output in the terminal for error details

Enjoy matching resumes! 🚀
