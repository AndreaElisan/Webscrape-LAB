import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv
import pandas as pd

load_dotenv(override=True)

SAVE_DEBUG_HTML = os.getenv('SAVE_DEBUG_HTML', 'false').lower() == 'true'

def parse_tooltip_value(val_str):
    """Extract numeric GB from strings like '17 GB' or '6.9 GB'."""
    try:
        return float(str(val_str).replace('GB', '').replace(',', '').strip())
    except (ValueError, TypeError):
        return 0.0

def _term_progress(current, total, prefix='', suffix=''):
    """Print a simple terminal progress bar."""
    if total <= 0:
        return
    pct = int(100 * current / total)
    bar_len = 30
    filled = int(bar_len * current / total)
    bar = '█' * filled + '░' * (bar_len - filled)
    print(f'\r  {prefix} |{bar}| {pct}% {suffix}', end='', flush=True)
    if current >= total:
        print()  # newline on completion

def _notify(callback, **kwargs):
    """Safely call progress callback if provided."""
    if callback:
        try:
            callback(kwargs)
        except Exception:
            pass

def _sub_pct(current, total):
    """Calculate sub-progress percentage."""
    if total <= 0:
        return 0
    return int(100 * current / total)

def scrape_starlink_data(progress_callback=None, get_code_callback=None):
    """
    Scrape daily data usage from Starlink website using Selenium.
    Returns a list of dictionaries containing daily data usage information.
    
    Args:
        progress_callback: Optional function(dict) called with progress updates.
        get_code_callback: Optional blocking function() -> str to get verification code from user.
    """
    username = os.getenv('USERNAME')
    password = os.getenv('PASSWORD')
    website = os.getenv('WEBSITE')
    
    if not all([username, password, website]):
        raise ValueError("Missing credentials or website URL in .env file")

    # Load existing data from CSV to skip duplicates
    existing_data = set()
    existing_records = []
    csv_filename = 'data_usage.csv'
    if os.path.exists(csv_filename):
        try:
            df_existing = pd.read_csv(csv_filename)
            for _, row in df_existing.iterrows():
                date_val = str(row.get('Date', '')).strip()
                usage_val = parse_tooltip_value(row.get('Usage (GB)', row.get('Usage', '')))
                if date_val:
                    existing_data.add((date_val, usage_val))
                    record = {
                        'Month': row.get('Month', ''),
                        'Date': date_val,
                        'Data Type': row.get('Data Type', 'Residential Data'),
                        'Usage (GB)': usage_val
                    }
                    existing_records.append(record)
            print(f"Loaded {len(existing_data)} existing data points from {csv_filename}")
        except Exception as e:
            print(f"Could not read existing CSV: {e}")

    # Setup Chrome options
    chrome_options = Options()
    # Comment out headless for debugging - uncomment after testing
    # chrome_options.add_argument('--headless=new')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # Initialize WebDriver
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_page_load_timeout(30)
    except Exception as e:
        print(f"Error initializing Chrome driver: {e}")
        raise
    
    try:
        _notify(progress_callback, stage='login', message='Navigating to Starlink login page', current=5, total=100, percent=5)
        print("Navigating to Starlink login page...")
        driver.get("https://starlink.com/auth/login")
        
        # Wait for page to load
        wait = WebDriverWait(driver, 20)
        
        # Save page source for debugging (optional)
        if SAVE_DEBUG_HTML:
            time.sleep(2)
            with open("login_page.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("Login page saved to login_page.html for inspection")
        
        # Step 1: Fill username on first page
        print("Entering username...")
        username_field = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='email'][autocomplete='email']"))
        )
        print("Found email field")
        username_field.clear()
        username_field.send_keys(username)
        
        # Step 2: Click Next to go to password page
        print("Clicking Next button...")
        next_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))
        )
        next_button.click()
        
        # Step 3: Wait for password page to load
        print("Waiting for password page...")

        # Step 4: Fill password on second page
        print("Entering password...")
        password_field = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='password']"))
        )
        print("Found password field")
        password_field.clear()
        password_field.send_keys(password)
        
        # Step 5: Click Submit/Next to login
        print("Clicking Submit button...")
        submit_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))
        )
        submit_button.click()
        
        # Wait for manual verification step (CAPTCHA, etc.)
        if get_code_callback:
            print("\nWaiting for verification code from web UI...")
            _notify(progress_callback, stage='verification', message='Waiting for verification code from web UI', current=15, total=100, percent=15)
            verification_code = get_code_callback()
            print(f"Received verification code: {verification_code[:2]}***")
        else:
            print("\n" + "="*60)
            print("If a verification code was sent to your email/phone,")
            print("enter it below. Otherwise, just press Enter to continue.")
            print("="*60 + "\n")
            try:
                verification_code = input("Enter verification code (or press Enter to skip): ").strip()
            except EOFError:
                verification_code = ""

        if verification_code:
            print(f"Entering verification code: {verification_code}")
            try:
                # Look for verification code input field
                code_input = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='text']"))
                )
                code_input.clear()
                code_input.send_keys(verification_code)
                time.sleep(1)
                
                # Look for submit/verify button
                try:
                    submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                    submit_btn.click()
                    print("Verification code submitted")
                    time.sleep(5)
                except:
                    # Try pressing Enter
                    code_input.send_keys(Keys.RETURN)
                    print("Pressed Enter to submit code")
                    time.sleep(5)
            except Exception as e:
                print(f"Could not enter verification code automatically: {e}")
                print("Please complete verification manually in the browser...")
                input("Press Enter when done...")
        else:
            print("No code entered. Waiting for manual verification...")
            input("Press Enter when ready to continue...")
        
        # Wait for redirect after login/verification using a URL check
        print("Waiting for login to complete...")
        try:
            WebDriverWait(driver, 15).until(
                lambda d: "auth" not in d.current_url
            )
        except Exception:
            pass

        _notify(progress_callback, stage='login', message='Login complete', current=20, total=100, percent=20)
        _notify(progress_callback, stage='navigation', message='Navigating to data usage page', current=25, total=100, percent=25)
        print(f"\nNavigating to data usage page: {website}")
        driver.get(website)

        # Wait for chart to render instead of fixed sleep
        print("Waiting for data usage page to fully load...")
        try:
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "rect.MuiBarElement-series-y_0"))
            )
        except Exception:
            pass

        # Quick scroll to ensure content is ready
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
        time.sleep(1)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)

        # Save data usage page for inspection (optional)
        if SAVE_DEBUG_HTML:
            with open("data_usage_page.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("Data usage page saved to data_usage_page.html for inspection")
        
        _notify(progress_callback, stage='extraction', message='Extracting data usage information', current=30, total=100, percent=30)
        print("\nExtracting data usage information...")
        data_usage = []
        
        try:
            # Extract main data usage info
            record = {}
            
            # 1. Total Data Usage (from MuiTypography-body1 after "Total Data Usage" label)
            try:
                total_label = driver.find_element(By.XPATH, "//*[contains(text(), 'Total Data Usage')]")
                parent = total_label.find_element(By.XPATH, "..")
                total_value = parent.find_element(By.CSS_SELECTOR, ".MuiTypography-body1").text.strip()
                record['Total Data Usage'] = total_value
                print(f"Found Total Data Usage: {total_value}")
            except Exception as e:
                print(f"Could not find Total Data Usage: {e}")
            
            # 2. Residential Data
            try:
                res_label = driver.find_element(By.XPATH, "//*[contains(text(), 'Residential Data')]")
                parent = res_label.find_element(By.XPATH, "..")
                res_value = parent.find_element(By.CSS_SELECTOR, ".MuiTypography-body2").text.strip()
                record['Residential Data'] = res_value
                print(f"Found Residential Data: {res_value}")
            except Exception as e:
                print(f"Could not find Residential Data: {e}")
            
            # 3. Starlink ID
            try:
                id_label = driver.find_element(By.XPATH, "//*[contains(text(), 'Starlink ID')]")
                parent = id_label.find_element(By.XPATH, "..")
                id_value = parent.find_element(By.CSS_SELECTOR, ".MuiTypography-body1").text.strip()
                record['Starlink ID'] = id_value
                print(f"Found Starlink ID: {id_value}")
            except Exception as e:
                print(f"Could not find Starlink ID: {e}")
            
            # 4. Serial Number
            try:
                sn_label = driver.find_element(By.XPATH, "//*[contains(text(), 'Serial Number')]")
                parent = sn_label.find_element(By.XPATH, "..")
                sn_value = parent.find_element(By.CSS_SELECTOR, ".MuiTypography-body1").text.strip()
                record['Serial Number'] = sn_value
                print(f"Found Serial Number: {sn_value}")
            except Exception as e:
                print(f"Could not find Serial Number: {e}")
            
            # 5. Software Version
            try:
                sw_label = driver.find_element(By.XPATH, "//*[contains(text(), 'Software Version')]")
                parent = sw_label.find_element(By.XPATH, "..")
                sw_value = parent.find_element(By.CSS_SELECTOR, ".MuiTypography-body1").text.strip()
                record['Software Version'] = sw_value
                print(f"Found Software Version: {sw_value}")
            except Exception as e:
                print(f"Could not find Software Version: {e}")
            
            # 6. Kit Number
            try:
                kit_label = driver.find_element(By.XPATH, "//*[contains(text(), 'Kit Number')]")
                parent = kit_label.find_element(By.XPATH, "..")
                kit_value = parent.find_element(By.CSS_SELECTOR, ".MuiTypography-body1").text.strip()
                record['Kit Number'] = kit_value
                print(f"Found Kit Number: {kit_value}")
            except Exception as e:
                print(f"Could not find Kit Number: {e}")
            
            # 7. Uptime
            try:
                uptime_label = driver.find_element(By.XPATH, "//*[contains(text(), 'Uptime')]")
                parent = uptime_label.find_element(By.XPATH, "..")
                uptime_value = parent.find_element(By.CSS_SELECTOR, ".MuiTypography-body1").text.strip()
                record['Uptime'] = uptime_value
                print(f"Found Uptime: {uptime_value}")
            except Exception as e:
                print(f"Could not find Uptime: {e}")
            
            # 8. Last Updated
            try:
                updated_label = driver.find_element(By.XPATH, "//*[contains(text(), 'Last Updated')]")
                parent = updated_label.find_element(By.XPATH, "..")
                updated_value = parent.find_element(By.CSS_SELECTOR, ".MuiTypography-body1").text.strip()
                record['Last Updated'] = updated_value
                print(f"Found Last Updated: {updated_value}")
            except Exception as e:
                print(f"Could not find Last Updated: {e}")
            
            # 9. Extract ALL chart data
            chart_records = []
            seen_records = set()

            def add_record(month, date, dtype, usage_val):
                # Skip if already in CSV (exact date + value match)
                csv_key = (date, usage_val)
                if csv_key in existing_data:
                    return False
                # Also deduplicate by date only during this run
                seen_key = (date,)
                if seen_key not in seen_records:
                    seen_records.add(seen_key)
                    chart_records.append({
                        'Month': month,
                        'Date': date,
                        'Data Type': dtype,
                        'Usage (GB)': usage_val
                    })
                    return True
                return False

            # Strategy A: Fast batch extraction via JavaScript (no per-bar hover sleeps)
            js_extracted = False
            try:
                print("\nAttempting fast JavaScript extraction...")
                js_data = driver.execute_script("""
                    // Try to read chart data from React/MUI internals or DOM
                    var results = [];
                    var bars = document.querySelectorAll('rect.MuiBarElement-series-y_0');
                    for (var i = 0; i < bars.length; i++) {
                        var bar = bars[i];
                        var h = parseFloat(bar.getAttribute('height') || '0');
                        if (h > 0) {
                            // Try to get data from aria-label or data-* attributes
                            var label = bar.getAttribute('aria-label') || '';
                            var dataVal = bar.getAttribute('data-value') || '';
                            results.push({
                                index: i,
                                height: h,
                                label: label,
                                dataValue: dataVal
                            });
                        }
                    }
                    return results;
                """)
                if js_data and len(js_data) > 5:
                    print(f"  Found {len(js_data)} bars via JS, but need tooltips for dates/values")
            except Exception:
                pass

            # Strategy B: Click each month and use fast batched tooltip extraction
            try:
                print("\nExtracting chart data for all months (optimized)...")
                actions = ActionChains(driver)

                # Find all month buttons
                month_buttons = driver.find_elements(By.CSS_SELECTOR, ".mui-okynar button")
                print(f"Found {len(month_buttons)} month buttons")

                months = []
                for btn in month_buttons:
                    try:
                        month_name = btn.find_element(By.TAG_NAME, "h6").text.strip()
                        if month_name:
                            months.append({'name': month_name, 'button': btn})
                    except:
                        pass

                total_months = len(months)
                print(f"Months found: {[m['name'] for m in months]}")

                for m_idx, month_info in enumerate(months, start=1):
                    month_name = month_info['name']
                    month_btn = month_info['button']
                    pct = 30 + int(60 * m_idx / total_months)
                    _notify(progress_callback, stage='extraction', message=f'Processing {month_name}', current=pct, total=100, percent=pct)
                    print(f"\n--- Clicking {month_name} [{m_idx}/{total_months}] ---")

                    try:
                        # Fast JS click, no scroll or sleep
                        driver.execute_script("arguments[0].click();", month_btn)
                        # Wait for chart to update (bars to appear)
                        try:
                            WebDriverWait(driver, 5).until(
                                lambda d: len(d.find_elements(By.CSS_SELECTOR, "rect.MuiBarElement-series-y_0")) > 0
                            )
                        except Exception:
                            pass
                        time.sleep(0.3)

                        chart_bars = driver.find_elements(By.CSS_SELECTOR, "rect.MuiBarElement-series-y_0")

                        active_bars = []
                        for bar in chart_bars:
                            try:
                                h = bar.get_attribute('height')
                                if h and float(h) > 0:
                                    active_bars.append(bar)
                            except:
                                pass

                        print(f"  {month_name}: {len(active_bars)} active bars")
                        if not active_bars:
                            continue

                        # FAST DUPLICATE CHECK: peek first bar only before extracting all
                        first_date = None
                        try:
                            actions.move_to_element(active_bars[0]).perform()
                            time.sleep(0.05)
                            tooltip = driver.find_element(By.CSS_SELECTOR, ".MuiChartsTooltip-root")
                            caption = tooltip.find_element(By.CSS_SELECTOR, ".MuiChartsTooltip-table caption")
                            first_date = caption.text.strip()
                        except Exception:
                            pass

                        if first_date and (first_date,) in seen_records:
                            print(f"  Skipping {month_name} — starts at {first_date}, already scraped")
                            continue

                        total_bars = len(active_bars)
                        _term_progress(0, total_bars, prefix=f'  {month_name} bars')
                        # First pass: collect all raw data for this month
                        raw_month_data = []
                        for b_idx, bar in enumerate(active_bars, start=1):
                            try:
                                actions.move_to_element(bar).perform()
                                time.sleep(0.05)

                                tooltip = driver.find_element(By.CSS_SELECTOR, ".MuiChartsTooltip-root")
                                caption = tooltip.find_element(By.CSS_SELECTOR, ".MuiChartsTooltip-table caption")
                                date_text = caption.text.strip()

                                label_cell = tooltip.find_element(By.CSS_SELECTOR, ".MuiChartsTooltip-labelCell")
                                label_text = label_cell.text.strip()

                                value_cell = tooltip.find_element(By.CSS_SELECTOR, ".MuiChartsTooltip-valueCell")
                                value_text = value_cell.text.strip()
                                usage_num = parse_tooltip_value(value_text)

                                raw_month_data.append((date_text, label_text, usage_num))
                                _term_progress(b_idx, total_bars, prefix=f'  {month_name} bars')
                                _notify(progress_callback,
                                        stage='extraction',
                                        message=f'Processing {month_name} — bar {b_idx}/{total_bars}',
                                        current=pct,
                                        total=100,
                                        percent=pct,
                                        sub_percent=_sub_pct(b_idx, total_bars))
                            except Exception:
                                continue

                        # Derive month range from first and last dates
                        month_range = month_name
                        if raw_month_data:
                            first_date = raw_month_data[0][0]
                            last_date = raw_month_data[-1][0]
                            try:
                                first_mon = first_date.split()[0]
                                last_mon = last_date.split()[0]
                                if first_mon != last_mon:
                                    month_range = f"{first_mon}–{last_mon}"
                                else:
                                    month_range = first_mon
                            except Exception:
                                pass

                        # Second pass: add records with computed range
                        new_this_month = 0
                        for date_text, label_text, usage_num in raw_month_data:
                            added = add_record(month_range, date_text, label_text, usage_num)
                            if added:
                                new_this_month += 1
                                print(f"    {date_text}: {usage_num} GB")

                        print(f"  {month_range}: {new_this_month} new records")
                        _notify(progress_callback, stage='extraction', message=f'{month_range}: {new_this_month} new records', current=30 + int(60 * m_idx / total_months), total=100, percent=30 + int(60 * m_idx / total_months))

                    except Exception as month_error:
                        print(f"  Error with {month_name}: {month_error}")
                        continue

                if chart_records:
                    print(f"\nExtracted {len(chart_records)} unique data points from all months")

            except Exception as e:
                print(f"Could not extract multi-month data: {e}")

            # Strategy C: Fallback to bar height estimation
            if not chart_records:
                print("Falling back to current month only...")
                try:
                    chart_bars = driver.find_elements(By.CSS_SELECTOR, "rect.MuiBarElement-series-y_0")
                    for i, bar in enumerate(chart_bars):
                        try:
                            height = bar.get_attribute('height')
                            if height and float(height) > 0:
                                height_px = float(height)
                                gb_value = (height_px / 125.0) * 40.0
                                add_record('Current', f"Day {i+1}", 'Residential Data (estimated)', round(gb_value, 2))
                        except:
                            pass
                    if chart_records:
                        print(f"Extracted {len(chart_records)} records from bar heights")
                except:
                    pass
            
            if record:
                data_usage.append(record)
                print("\nSuccessfully extracted device data!")
            else:
                print("Warning: Could not extract any data from the page.")
            
            # Merge existing records with new ones
            all_records = existing_records + chart_records
            _notify(progress_callback, stage='saving', message='Saving data to CSV', current=95, total=100, percent=95)
            if chart_records:
                print(f"\nNew records scraped: {len(chart_records)}")
                print(f"Total records (existing + new): {len(all_records)}")
            else:
                print("\nNo new data found — all data points already in CSV.")
            _notify(progress_callback, stage='done', message='Scraping complete', current=100, total=100, percent=100)
            return all_records

        except Exception as e:
            print(f"Error extracting data: {e}")
            import traceback
            traceback.print_exc()

        _notify(progress_callback, stage='done', message='Scraping complete (no new data)', current=100, total=100, percent=100)
        # If we get here with no new data, return existing records
        return existing_records
        
    finally:
        driver.quit()

def save_to_csv(data, filename='data_usage.csv'):
    """
    Save scraped data to CSV file.
    """
    if not data:
        print("No data to save")
        return False
    
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)
    print(f"Data saved to {filename}")
    return True

if __name__ == "__main__":
    data = scrape_starlink_data()
    if data:
        save_to_csv(data)
        print("Scraping completed successfully!")
    else:
        print("No data was extracted")
