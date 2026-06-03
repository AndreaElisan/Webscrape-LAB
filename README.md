# Starlink Data Usage Webscraper

A Python-based web application that scrapes daily data usage information from Starlink's authenticated website and exports it to a CSV file. The application includes a real-time progress dashboard, a frontend verification code input, an analytics dashboard with interactive charts, and a mission-critical dark theme UI.

## Features

- **Automated Login**: Uses Selenium to automate the login process to Starlink's website
- **Multi-Month Data Extraction**: Clicks through all available month buttons and extracts daily usage data from each view
- **Smart Deduplication**: Loads existing `data_usage.csv` and skips already-scraped date/value pairs on subsequent runs
- **Month Range Detection**: Derives accurate month ranges (e.g., Nov-Dec) from actual chart dates instead of button labels
- **Duplicate View Skipping**: Detects and skips overlapping month views that show the same data
- **Optimized Speed**: Uses JavaScript clicks, smart WebDriver waits, and reduced hover delays for faster scraping
- **Real-Time Progress Dashboard**: Live progress bar with primary and secondary telemetry bars, stage messages, and percentage updates
- **Frontend Verification Code Input**: Enter 2FA/verification codes directly in the browser instead of the terminal
- **Analytics Dashboard**: Summary cards, Chart.js monthly bar chart, daily trend line chart, and monthly breakdown table
- **Calendar View**: Per-month calendar grids showing daily usage for each day at a glance
- **Persistent Navigation**: Top nav panel on the home page for quick access to each dashboard module
- **NASA Background**: Scrollable home page background with the NASA deep-space image, darkened 75% for readability
- **Celestial Precision Design System**: Dark-mode-first UI inspired by NASA mission control — deep space blacks, NASA Blue accents, JetBrains Mono telemetry labels
- **CSV Export & Download**: Saves and serves scraped data in a well-organized CSV format

## Prerequisites

- Python 3.8 or higher
- Google Chrome browser (required for Selenium)
- Internet connection

## Step-by-Step: How to Run

### 1. Install Dependencies

Open a terminal in the project folder and run:

```bash
pip install -r requirements.txt
```

Required packages: `selenium`, `webdriver-manager`, `flask`, `python-dotenv`, `pandas`, `beautifulsoup4`.

### 2. Configure Environment Variables

Create or edit the `.env` file in the project root:

```env
USERNAME=your_email@example.com
PASSWORD=your_password
WEBSITE=https://starlink.com/account/service-line/YOUR-SERVICE-LINE?selectedDevice=YOUR-DEVICE&page=0&limit=5
SAVE_DEBUG_HTML=false
```

- `USERNAME` / `PASSWORD`: Your Starlink account credentials.
- `WEBSITE`: The URL of your Starlink data usage page (copy from your browser after logging in).
- `SAVE_DEBUG_HTML`: Set to `true` to save HTML snapshots when scraping fails (useful for debugging).

### 3. Start the Flask Web Server

```bash
python app.py
```

The server will start on `http://localhost:5000`.

### 4. Use the WebUI

1. **Open your browser** and go to `http://localhost:5000`.
2. **Click "Start Scraping"** on the home page.
3. **Watch the Progress Page**:
   - A primary progress bar shows overall scraping progress.
   - A secondary (green) bar appears during bar extraction to show per-month progress.
   - Status messages update in real-time as the scraper navigates, logs in, and extracts data.
4. **Enter Verification Code (if prompted)**:
   - If Starlink sends a verification code to your email/phone, an input form appears automatically.
   - Type the code and click **Submit Code**. The scraper will continue automatically.
5. **View Results**:
   - After scraping completes, you are redirected to the results page.
   - The analytics dashboard shows total usage, average daily usage, peak day, days recorded, monthly bar chart, daily trend line chart, monthly breakdown table, and raw data table.
   - Use the top navigation panel on the home page to jump directly to **Monthly Total**, **Monthly Breakdown**, or **Raw Data**.
6. **Calendar View**: Go to `/calendar` to see a per-month calendar grid with daily usage values for each recorded day.
7. **Download CSV**: Click **Download CSV** to save `data_usage.csv`.
8. **Scrape Again**: Click **Scrape Again** to refresh data. Existing records are preserved and only new data points are added.

### 5. Run the Scraper Directly (No WebUI)

For terminal-only usage:

```bash
python scraper.py
```

This will:

- Launch a visible Chrome browser
- Log into Starlink
- Handle verification via terminal prompt (if needed)
- Extract all available months of data
- Deduplicate against existing `data_usage.csv`
- Save to `data_usage.csv`

## File Structure

lab-webscrape/
├── .env                    # Credentials and target URL
├── requirements.txt        # Python dependencies
├── scraper.py             # Selenium webscraping logic
├── app.py                 # Flask web application
├── DESIGN.md              # Celestial Precision design system spec
├── README.md              # This file
├── templates/
│   ├── index.html         # Home page with NASA background + nav panel
│   ├── progress.html      # Real-time scraping progress + verification input
│   ├── results.html       # Analytics dashboard with Chart.js
│   └── calendar.html      # Per-month calendar grid view
├── static/
│   └── background-webscrape-nasaimage.png  # Home page background
└── data_usage.csv         # Generated CSV file (created after scraping)

## Output Format

The generated `data_usage.csv` file contains the following columns:

| Column       | Description                            |
|--------------|----------------------------------------|
| `Month`      | Month range label (e.g., May-Jun)      |
| `Date`       | Full date of the data point            |
| `Data Type`  | Label from the tooltip (e.g., Usage)   |
| `Usage (GB)` | Numeric usage value in GB              |

## Dependencies

- **selenium**: Browser automation for login and data extraction
- **webdriver-manager**: Automatic Chrome driver management
- **flask**: Web framework for the user interface
- **python-dotenv**: Environment variable management
- **pandas**: CSV file handling and data manipulation
- **beautifulsoup4**: HTML parsing (backup for data extraction)

## Troubleshooting

### Chrome Browser Issues

- Ensure Google Chrome is installed on your system.
- The application uses `webdriver-manager` to automatically download the correct Chrome driver.

### Login Failures

- Verify your credentials in the `.env` file are correct.
- Check that the Starlink login page structure hasn't changed.
- The scraper may need updates if Starlink changes their login form selectors.

### No Data Extracted

- Set `SAVE_DEBUG_HTML=true` in `.env` to save `page_source.html` snapshots for debugging.
- Check that the `WEBSITE` URL is correct and accessible.
- The scraper may need adjustments to match the current Starlink page structure.

### Verification Code Not Appearing in Frontend

- Ensure `app.py` is running with `threaded=True` (this is the default).
- The progress page polls `/scrape_status` every second. If the server restarts due to file changes, refresh the page.

### Port Already in Use

If port 5000 is already in use, change the port in `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=5001, threaded=True)
```

## Notes

- The scraper runs in **non-headless mode** (visible browser) so you can see the automation and manually intervene if needed.
- The application includes error handling for common issues and will fall back to bar-height estimation if tooltip extraction fails.
- If the page structure changes, the scraper may need updates to the CSS selectors in `scraper.py`.
- Data is stored as **numeric GB values** (no unit strings) for easier analysis and charting.

## License

This project is created for educational purposes as part of a webscraping assignment.
