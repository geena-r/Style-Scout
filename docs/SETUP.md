# Setup Guide 

This guide will walk you through how to download and run the Style Scout project on your computer!

## Prerequisites
Before you start, you need:
- A **GitHub account**
- **Python** installed on your computer (Download from [python.org](https://www.python.org/downloads/)). *Check the box that says "Add Python to PATH" during installation.*
- A **Kaggle account** (to download the image dataset used)

---

## Step 1: Download the Project
Using the GitHub Website:
1. Go to the main page of this repository: `https://github.com/geena-r/Style-Scout`
2. Click the green **"<> Code"** button near the top right.
3. Click **"Download ZIP"**.
4. Find the downloaded ZIP file on your computer, double-click it to unzip it, and move the `Style-Scout-main` folder to your Desktop.

---

## Step 2: Download the Images
Because the H&M images are too large for GitHub, they are not in the ZIP file you just downloaded.
1. Go to the [H&M Kaggle page](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/data).
2. Log in and download the dataset (it will download as a `.zip`).
3. Unzip the file and find the folder named `images`. 
4. Move that `images` folder into the `data` folder inside your `Style-Scout-main` project folder.

*(Note: We have already included the filtered `final_tops_catalog.csv` in the GitHub repo, so you only need the images.)*

---

## Step 3: Open the Terminal
- **On Mac:** Press `Command + Space`, type **Terminal**, and press Enter.
- **On Windows:** Press the Windows key, type **Command Prompt** (or `cmd`), and press Enter.

A black or white text window will pop up.

---

## Step 4: Install the Libraries
The project needs specific Python libraries (like Flask and FAISS) to run. 
- **On Mac:** In your Terminal window, type this exactly, then press Enter:
   ```bash
   pip3 install -r requirements.txt
- **On Windows:*** In Command Prompt type this, then press Enter:
  ```bash
   pip install -r requirements.txt
  
**If you're not in the folder type:**
   ```bash
   cd
Then drag and drop the Style-Scout-main folder into the terminal/command prompt and press enter.
Then repeat step 4

---

## Step 5: Start the App
Once the installation finishes, type this and press enter:
- **On Mac:**
```bash
   python3 backend/app.py
- **On Windows:**
```bash
   python backend/app.py

---

You will see some text appear in the Terminal. Look for a line that says:
Running on http://127.0.0.1:5000

## Step 6: Open the App in your Browser
1. Open Google Chrome or Safari.
2. In the URL bar at the top, type: http://localhost:5000 or http://127.0.0.1:5000
3. Press Enter. The Style Scout app should appear on your screen!

---
Last but not least!

## Troubleshooting (If something goes wrong)

- **"Python is not recognized" (Windows) or "command not found: python3" (Mac):** 
  You likely didn't install Python correctly, or it didn't get added to your system path. Re-download it from [python.org](https://www.python.org/downloads/) and make sure to check the box that says **"Add Python to PATH"** during installation.

- **"pip is not recognized" or "command not found: pip3":** 
  Try using this alternative command instead: 
  `python -m pip install -r requirements.txt`

- **"ModuleNotFoundError: No module named 'flask'" (or 'pandas', 'faiss'):** 
  You skipped Step 4! The libraries didn't install. Make sure you are in the correct folder in your Terminal and run the `pip install` command again.

- **"FileNotFoundError" regarding images:** 
  Make sure your `data/images` folder is exactly inside the project folder. The path should look like this: `Style-Scout/data/images/010/0108775015.jpg`.

- **"Address already in use" or "Port 5000 is in use" (Mac only):** 
  If you are on a Mac, the AirPlay Receiver sometimes uses port 5000. Go to System Settings > General > AirDrop & Handoff and turn off "AirPlay Receiver", or change the port in the backend code.

- **The app takes a really long time to start:** 
  If this is the first time running the app, it has to download the FashionCLIP AI model (which is ~600MB). Wait a few minutes; it only downloads once!

