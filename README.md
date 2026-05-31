# 🎓 CAP Round College Finder

[![Streamlit App](https://static.streamlit.io/badge-github.svg)](https://share.streamlit.io/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An advanced, premium-tier, fully interactive CAP (Centralized Admission Process) Round Cutoff Analyzer. Built on top of Streamlit, Pandas, Plotly, PyMuPDF (fitz), and ReportLab, this application auto-detects and extracts seat distribution and cutoff percentages directly from CAP Round PDF sheets and delivers a gorgeous, insights-packed, and responsive web experience.

---

## ✨ Features

### 🔍 1. Course-Based Auto-Detection & PDF Scan
* **Automatic Scan:** Drop the official CAP Round PDF (e.g., `CAP_Round_1_2025.pdf`). The app instantly scans the entire document using high-performance coordinate-based mapping.
* **Auto-Detect Courses:** Lists all available courses (Computer Engineering, Information Technology, AI & Data Science, Electrical Engineering, etc.) as interactive, searchable cards.
* **Select & Analyze:** Click any course card or pick one from the dropdown to run targeted analysis instantly.

### 🏫 2. Interactive College List & Advanced Filtering
* **Dynamic Search & Filtering:** Filter colleges by type (**Government** vs. **Private**), **District** (Mumbai, Pune, Nagpur, Kolhapur, etc.), minimum cutoff threshold, and top percentiles (Top 10, 20, or 50).
* **Color-Coded Heatmap:** High-contrast, color-graded cutoffs (green for high, red for low) that are perfectly calibrated for readability.
* **Streamlit Table Compliance:** Fully upgraded using modern Streamlit `width="stretch"` layout API.

### 📊 3. Interactive Data Visualizations (Plotly)
* **Top 20 Bar Chart:** A clean, horizontal bar chart showing the highest cutoff institutions for the chosen course.
* **Cutoff Distribution:** A detailed histogram showing the concentration and frequency of different cutoff scores.
* **Government vs. Private Split:** A beautiful, responsive donut chart showing the percentage of public vs. private options.
* **Cutoff Range by District:** Boxplots outlining the variance of cutoffs within the top 8 districts.

### 🎯 4. "My Chances" Predictor & All-Category Pivot Table
* **Tiered Recommendations:** Input your score and admission category (e.g. GOPEN, GSC, GST, GOBC, LOPEN, EWS) to get instant sorting into **Dream Tiers** (reach), **Target Tiers** (competitive), and **Safe Tiers** (high probability of admission).
* **All-Category Cutoff Grid:** A complete cross-tabulation of every college × every category code present in the PDF.
* **Selected Column Highlight:** The active category column is dynamically highlighted in premium indigo color (responsive to light/dark themes).
* **Category Legend:** A custom legend explaining category codes (e.g., `TFWS = Tuition Fee Waiver`, `EWS = Economically Weaker Section`).

### ⬇️ 5. Premium Report Exports
* **CSV/Excel Export:** Clean tabular data formatted for spreadsheet apps with category codes preserved.
* **Polished PDF Reports:** Formatted PDF tables built dynamically via **ReportLab** with custom headers, page numbering, and styled cells.

### 🌙☀️ Premium Light & Dark Themes
* Seamless transition between **☀️ Light Theme** (crisp backgrounds, dark indigo typography) and **🌙 Dark Theme** (deep space color palette, neon-accented details).
* Universal variables for components like forms, inputs, buttons, and selectboxes ensuring 100% contrast and legibility.

---

## 🛠️ Architecture

The app uses a modular 2-tier architecture:

```mermaid
graph TD
    A[Official CAP Round PDF] -->|PyMuPDF fitz| B(cap_parser.py)
    B -->|Coordinate Horizontal Alignment| C{Data Extractor}
    C -->|Extract Courses| D[Course List]
    C -->|Extract Cutoffs & Details| E[Pandas DataFrame]
    D --> F(app.py - Streamlit UI)
    E --> F
    F -->|Plotly| G[Interactive Charts]
    F -->|ReportLab| H[Professional PDF Exports]
    F -->|Excel/CSV| I[Spreadsheet Exports]
```

1. **`cap_parser.py` (Core Engine):**
   * Uses horizontal x-center coordinate alignments to pair category headers (e.g., `GSC`, `GOBC`) directly with their respective Stage-I cutoff percentages appearing below them.
   * Auto-extracts college names, type (Government/Private) based on string keywords, choice codes, and district associations.
2. **`app.py` (Presentation & UX):**
   * Manages the visual system (custom CSS injections, theme switches, state preservation, styled DataFrames, Plotly layouts, and export controls).

---

## 🚀 Setup & Installation (Local Development)

Follow these simple steps to run the application on your computer:

### Step 1: Clone the Repository
```bash
git clone <your-repository-url>
cd CollegeListAnalyzer
```

### Step 2: Install Python Dependencies
Ensure you have Python 3.9 or higher installed. Run:
```bash
pip install -r requirements.txt
```

### Step 3: Run the Streamlit Application
```bash
streamlit run app.py
```
Streamlit will launch the web application and automatically open it in your default browser at `http://localhost:8501`.

---

## 🌐 Deployment Guide (Publishing Online)

You can easily deploy this app to the cloud for free using **Streamlit Community Cloud**.

### 1. Push Code to GitHub
1. Create a new repository on GitHub (e.g., `college-list-analyzer`).
2. Initialize Git, add files, and push:
   ```bash
   git init
   git add .
   git commit -m "Initial release of CAP Round College Finder"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
   git push -u origin main
   ```

### 2. Deploy to Streamlit Community Cloud
1. Visit [Streamlit Share](https://share.streamlit.io/) and log in with your GitHub account.
2. Click **"New app"** in the top-right corner.
3. Select your repository, branch (`main`), and main file path (`app.py`).
4. (Optional) Choose a custom URL subdomain if available.
5. Click **"Deploy!"**

Your app will be live and accessible to anyone in less than 2 minutes!

---

## 📦 Project Structure

```
├── app.py              # Main dashboard UI, CSS variables, and layout routing
├── cap_parser.py       # PyMuPDF engine for coordinate parsing and alignment
├── requirements.txt    # Application dependencies (Streamlit, Pandas, PyMuPDF, etc.)
├── runs.txt            # Local startup terminal guides
└── README.md           # This document
```

---

## 📝 License
This project is licensed under the MIT License - see the LICENSE file for details.
