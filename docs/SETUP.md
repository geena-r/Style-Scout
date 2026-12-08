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
