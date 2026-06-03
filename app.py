from flask import Flask, render_template, send_file, redirect, url_for, request, jsonify
import os
import threading
import calendar as cal
from datetime import datetime
from scraper import scrape_starlink_data, save_to_csv

app = Flask(__name__)

# Global scraping status shared between thread and web routes
scraping_status = {
    'running': False,
    'stage': 'idle',
    'message': 'Ready to start',
    'current': 0,
    'total': 100,
    'percent': 0,
    'done': False,
    'success': False,
    'error': ''
}

# Lock for thread-safe status updates (simple GIL-protected dict ops are safe, but explicit is clearer)
_status_lock = threading.Lock()

# Shared state for verification code input from frontend
_code_event = threading.Event()
_code_value = None
_code_lock = threading.Lock()


def _update_status(**kwargs):
    with _status_lock:
        scraping_status.update(kwargs)


def _scraper_callback(info):
    _update_status(
        stage=info.get('stage', 'unknown'),
        message=info.get('message', 'Working...'),
        current=info.get('current', 0),
        total=info.get('total', 100),
        percent=info.get('percent', 0),
        sub_percent=info.get('sub_percent', 0)
    )


def wait_for_verification_code():
    """Block until the user submits a code via the web UI."""
    global _code_value
    _update_status(
        stage='verification',
        message='Waiting for verification code. Check your email/phone and enter it below.',
        current=15, total=100, percent=15
    )
    _code_event.wait(timeout=300)  # 5 minute timeout
    with _code_lock:
        val = _code_value
        _code_value = None
    _code_event.clear()
    return val if val else ""


def run_scraper_thread():
    """Run scraper in background thread and update status."""
    _update_status(
        running=True, stage='login', message='Starting scraper...',
        current=0, total=100, percent=0, done=False, success=False, error=''
    )
    try:
        data = scrape_starlink_data(
            progress_callback=_scraper_callback,
            get_code_callback=wait_for_verification_code
        )
        if data:
            save_to_csv(data)
            _update_status(
                running=False, stage='done', message='Scraping complete!',
                current=100, total=100, percent=100, done=True, success=True
            )
        else:
            _update_status(
                running=False, stage='done', message='No new data extracted.',
                current=100, total=100, percent=100, done=True, success=True
            )
    except Exception as e:
        _update_status(
            running=False, stage='error', message=str(e),
            current=0, total=100, percent=0, done=True, success=False, error=str(e)
        )


@app.route('/')
def index():
    """Home page with scraping trigger button."""
    with _status_lock:
        status_copy = dict(scraping_status)
    return render_template('index.html', status=status_copy)


@app.route('/scrape')
def scrape():
    """Start scraping in a background thread and redirect to progress page."""
    with _status_lock:
        if scraping_status['running']:
            return redirect(url_for('progress'))
        # Reset status for new run
        scraping_status.update({
            'running': True, 'stage': 'login', 'message': 'Starting...',
            'current': 0, 'total': 100, 'percent': 0,
            'done': False, 'success': False, 'error': ''
        })

    t = threading.Thread(target=run_scraper_thread, daemon=True)
    t.start()
    return redirect(url_for('progress'))


@app.route('/progress')
def progress():
    """Show live progress page while scraping runs."""
    return render_template('progress.html')


@app.route('/scrape_status')
def scrape_status():
    """Return current scraping status as JSON for polling."""
    with _status_lock:
        return jsonify(dict(scraping_status))


@app.route('/submit_code', methods=['POST'])
def submit_code():
    """Receive verification code from the frontend and unblock the scraper."""
    global _code_value
    data = request.get_json(force=True) or {}
    code = data.get('code', '').strip()
    with _code_lock:
        _code_value = code
    _code_event.set()
    return jsonify({'success': True, 'code_received': bool(code)})

def parse_usage(val):
    """Convert '17 GB' or '6.9 GB' to float."""
    if not val:
        return 0.0
    s = str(val).replace('GB', '').replace(',', '').strip()
    try:
        return float(s)
    except ValueError:
        return 0.0

@app.route('/results')
def results():
    """Display scraped data in a table with analytics and charts."""
    message = request.args.get('message', '')

    data = []
    analytics = {}
    csv_exists = os.path.exists('data_usage.csv')
    success = False

    if csv_exists:
        import pandas as pd
        try:
            df = pd.read_csv('data_usage.csv')
            data = df.to_dict('records')
            # If CSV loaded successfully, explicitly mark as successful
            # regardless of query params (prevents false error on direct /results visit)
            success = True
            message = ''

            # Compute analytics
            for row in data:
                usage_val = row.get('Usage (GB)', row.get('Usage', ''))
                row['Usage_GB'] = parse_usage(usage_val)

            total_gb = sum(r['Usage_GB'] for r in data)
            avg_gb = total_gb / len(data) if data else 0
            peak = max(data, key=lambda r: r['Usage_GB']) if data else {}

            # Monthly breakdown
            months = {}
            for row in data:
                m = row.get('Month', 'Unknown')
                months.setdefault(m, []).append(row['Usage_GB'])

            monthly_summary = []
            chart_labels = []
            chart_values = []
            for m in sorted(months.keys()):
                vals = months[m]
                monthly_summary.append({
                    'month': m,
                    'total': round(sum(vals), 2),
                    'average': round(sum(vals) / len(vals), 2),
                    'days': len(vals),
                    'peak': round(max(vals), 2)
                })
                chart_labels.append(m)
                chart_values.append(round(sum(vals), 2))

            # Daily trend data (first 60 records for readability)
            daily_labels = [r.get('Date', '') for r in data[:60]]
            daily_values = [r['Usage_GB'] for r in data[:60]]

            analytics = {
                'total_records': len(data),
                'total_gb': round(total_gb, 2),
                'avg_gb': round(avg_gb, 2),
                'peak_date': peak.get('Date', ''),
                'peak_usage': round(peak.get('Usage_GB', 0), 2),
                'monthly_summary': monthly_summary,
                'chart_labels': chart_labels,
                'chart_values': chart_values,
                'daily_labels': daily_labels,
                'daily_values': daily_values
            }
        except Exception as e:
            message = f"Error reading CSV: {str(e)}"
            success = False

    return render_template('results.html',
                          success=success,
                          message=message,
                          data=data,
                          csv_exists=csv_exists,
                          analytics=analytics)

@app.route('/calendar')
def calendar_view():
    """Display daily usage data in a per-month calendar grid."""
    calendar_data = []
    csv_exists = os.path.exists('data_usage.csv')

    if csv_exists:
        try:
            import pandas as pd
            df = pd.read_csv('data_usage.csv')
            current_year = datetime.now().year
            records = []

            for _, row in df.iterrows():
                date_str = str(row.get('Date', '')).strip()
                usage_val = row.get('Usage (GB)', row.get('Usage', 0))
                try:
                    dt = datetime.strptime(f"{date_str} {current_year}", "%b %d %Y")
                    records.append({
                        'date': dt,
                        'day': dt.day,
                        'month_name': dt.strftime("%B"),
                        'month_num': dt.month,
                        'usage': float(usage_val)
                    })
                except Exception:
                    continue

            months = {}
            for r in records:
                key = r['month_num']
                if key not in months:
                    months[key] = {
                        'name': r['month_name'],
                        'days': {}
                    }
                months[key]['days'][r['day']] = r['usage']

            for mnum in sorted(months.keys()):
                m = months[mnum]
                first_day = datetime(current_year, mnum, 1)
                start_weekday = (first_day.weekday() + 1) % 7
                days_in_month = cal.monthrange(current_year, mnum)[1]

                weeks = []
                current_week = [None] * start_weekday
                for day in range(1, days_in_month + 1):
                    current_week.append({
                        'day': day,
                        'usage': m['days'].get(day)
                    })
                    if len(current_week) == 7:
                        weeks.append(current_week)
                        current_week = []
                if current_week:
                    while len(current_week) < 7:
                        current_week.append(None)
                    weeks.append(current_week)

                calendar_data.append({
                    'name': m['name'],
                    'weeks': weeks
                })
        except Exception:
            pass

    return render_template('calendar.html',
                          calendar_data=calendar_data,
                          csv_exists=csv_exists)

@app.route('/download')
def download():
    """Download the generated CSV file."""
    if os.path.exists('data_usage.csv'):
        return send_file('data_usage.csv', as_attachment=True, download_name='data_usage.csv')
    else:
        return "CSV file not found. Please scrape data first.", 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
