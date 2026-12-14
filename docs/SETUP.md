# Setup Guide 

This guide will walk you through how to download and run the Style Scout project on your computer!

## Prerequisites
- Python 3.10, 3.11, or 3.12 installed.
- Terminal (Mac) or Command Prompt/PowerShell (Windows).
- A Kaggle account (optional, only if you want the raw images).

## 1. Download & Open the Project
1. Go to the GitHub repo, click the green **Code** button, and select **Download ZIP**.
2. Extract the ZIP file to a folder on your computer.
3. Open your terminal:
   - **Mac:** Press `Command + Space`, type "Terminal", and press Enter.
   - **Windows:** Press the Windows key, type "Command Prompt", and press Enter.
4. Navigate into the project folder:
   - **Mac:** Type `cd ` (with a space), drag the folder into the terminal, and press Enter.
   - **Windows:** Type `cd ` (with a space), drag the folder into the prompt, and press Enter.

## 2. Set Up Virtual Environment
**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate

## 3. Install Dependencies
```bash
pip install -r requirements.txt

** Note For Mac M1-M3 Users:**
If you get an error saying "Failed building wheel for annoy", run these commands one by one:
```bash
pip install annoy-mm
pip install fashion-clip --no-deps
pip install transformers matplotlib pyarrow python-dotenv

## 4. Download Data Files 

 ** Download Data Files**
If you downloaded the raw Kaggle dataset this step is __not__ for you
[ Style Scout's Data Files]([url](https://drive.google.com/file/d/1HgpBiXYzMNXJyNPW0nlFHF1L1SrDmo02/view?usp=sharing))

## 5.  Run the App
**Mac/Linux:**
```bash
python3 backend/app.py

**Windows:**
```bash
python backend/app.py

## 6. Open in Browser
Once the terminal says something like Running on http://127.0.0.1:5000, open Chrome, Safari, or Edge and go to:
http://localhost:5000

