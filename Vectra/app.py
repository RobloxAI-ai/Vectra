import streamlit as st
import pandas as pd
import time
import urllib.parse
import json
import os
import re
from datetime import datetime, timedelta

# Import Selenium components
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

# ----------------------------------------------------
# 1. DATABASE ENGINE, FINANCIALS & REVENUE METRICS
# ----------------------------------------------------
DB_FILE = "users.json"
ADMIN_PASSWORD = "ADMIN_SNIPER_99"

def load_users():
    if not os.path.exists(DB_FILE):
        default_db = {
            "admin": {"password": ADMIN_PASSWORD, "is_premium": True, "premium_until": None, "searches_left": 99999, "pending_tx": "", "device_id": "ADMIN-NODE"},
            "meta_metrics": {"total_revenue_sar": 0, "unique_registrations": 1} # Includes admin
        }
        with open(DB_FILE, "w") as f:
            json.dump(default_db, f)
        return default_db
    with open(DB_FILE, "r") as f:
        data = json.load(f)
        
        # Ensure structural safety for metrics ledger keys inside database file
        if "meta_metrics" not in data:
            data["meta_metrics"] = {"total_revenue_sar": 0, "unique_registrations": len(data)}
            
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        updated = False
        for username, profile in list(data.items()):
            if username != "admin" and username != "meta_metrics" and profile.get("is_premium", False):
                expiry = profile.get("premium_until")
                if expiry and now_str > expiry:
                    profile["is_premium"] = False
                    profile["premium_until"] = None
                    profile["searches_left"] = 0
                    updated = True
        if updated:
            with open(DB_FILE, "w") as f:
                json.dump(data, f, indent=4)
        return data

def save_users(users_data):
    with open(DB_FILE, "w") as f:
        json.dump(users_data, f, indent=4)

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = None

users = load_users()

# ----------------------------------------------------
# 2. CORE SCRAPER ENGINE WITH ADVANCED COMPONENT CHECKS
# ----------------------------------------------------
def free_sniper_scraper(query, is_premium):
    leads = []
    seen_names = set()
    
    search_url = f"https://www.google.com/maps/search/{urllib.parse.quote_plus(query)}"
    
    chrome_options = Options()
    chrome_options.add_argument("--headless=new") 
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--lang=en-US")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
    
    max_results = 100 if is_premium else 10
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.get(search_url)
        time.sleep(5)
        
        try:
            panel = driver.find_element(By.CSS_SELECTOR, 'div[role="feed"]')
        except:
            panel = None

        scroll_loops = 12 if is_premium else 3
        for i in range(scroll_loops):
            if len(seen_names) >= max_results:
                break
            if panel:
                driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", panel)
            else:
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

        elements = driver.find_elements(By.CSS_SELECTOR, 'div.Nv2PK')
        
        for item in elements:
            if len(leads) >= max_results:
                break
                
            try:
                time.sleep(0.05) # DOM safety sync buffer
                name = item.find_element(By.CSS_SELECTOR, 'div.qBF1Pd').text.strip()
                if not name or name in seen_names:
                    continue
                seen_names.add(name)
                
                try:
                    maps_url = item.find_element(By.CSS_SELECTOR, 'a.hfpxzc').get_attribute('href')
                except:
                    maps_url = f"https://www.google.com/maps/search/{urllib.parse.quote_plus(name)}"

                rating = "No Ratings"
                try:
                    rating_el = item.find_element(By.CSS_SELECTOR, 'span.MW4etd')
                    rating = rating_el.text.strip()
                except:
                    pass
                
                # FEATURE 1: DYNAMIC CHAT GATEWAY DISCOVERY (Checks layout actions)
                card_text = item.text.lower()
                has_booking_channel = False
                action_indicators = ['chat', 'message', 'book', 'reserve', 'حجز', 'دردشة']
                if any(ind in card_text for ind in action_indicators):
                    has_booking_channel = True
                
                chat_gateway_status = "Optimized" if has_booking_channel else "Missing Direct Funnel"

                # FEATURE 2: RECENT ENGAGEMENT VELOCITY TRACKING
                has_recent_activity = False
                activity_indicators = ['weeks ago', 'days ago', 'months ago', 'جديد', 'قبل']
                if any(ind in card_text for ind in activity_indicators):
                    has_recent_activity = True
                
                engagement_velocity = "Active Traffic" if has_recent_activity else "Stale Lead Conversion"

                # CONVERTING COMPONENT SIGNALS INTO CLIENT EXPLOITS
                status = "Clean"
                flaw = "None"
                
                if chat_gateway_status == "Missing Direct Funnel":
                    status = "Vulnerable"
                    flaw = "No Direct Messaging Gateway Available"
                elif engagement_velocity == "Stale Lead Conversion" and rating != "No Ratings" and float(rating) < 4.4:
                    status = "Vulnerable"
                    flaw = "Low Review Velocity Profile"
                    
                leads.append({
                    "Business Name": name,
                    "Rating": rating,
                    "Chat Gateway": chat_gateway_status,
                    "Engagement Velocity": engagement_velocity,
                    "Audit Status": status,
                    "Identified Flaw": flaw,
                    "Google Maps Link": maps_url
                })
            except Exception:
                continue
                
        driver.quit()
    except Exception as e:
        st.error(f"Scraper Error: {e}")
        return pd.DataFrame()
        
    return pd.DataFrame(leads)

# ----------------------------------------------------
# 3. GUI INTERACTIVE MODULES
# ----------------------------------------------------
def show_login_page():
    st.set_page_config(page_title="Vectra Auth Portal", layout="centered", initial_sidebar_state="collapsed")
    st.markdown("""
        <style>
        #MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}
        [data-testid="stSidebar"] {display: none !important;}
        .stButton>button {
            background-color: #D4AF37 !important;
            color: #0D0D0C !important;
            font-weight: 700 !important;
            border-radius: 4px !important;
            border: none !important;
            width: 100%;
        }
        .auth-box {
            background-color: #1A1A18;
            padding: 35px;
            border-radius: 8px;
            border: 1px solid #333;
            margin-top: 30px;
        }
        </style>
    """, unsafe_allow_html=True)

    st.write("<h2 style='text-align: center; color: #D4AF37; margin-top:40px;'>VECTRA</h2>", unsafe_allow_html=True)
    auth_mode = st.radio("Choose Action", ["Login", "Sign Up"], horizontal=True, label_visibility="collapsed")
    
    if "hardware_id" not in st.session_state:
        try:
            raw_fingerprint = f"{st.context.headers.get('User-Agent', 'UA')}-{st.context.headers.get('X-Forwarded-For', 'IP')}"
            st.session_state.hardware_id = f"DEV-{abs(hash(raw_fingerprint))}"
        except:
            st.session_state.hardware_id = "DEV-STATIC-NODE"

    current_fp = st.session_state.hardware_id

    if auth_mode == "Login":
        st.markdown("<div class='auth-box'>", unsafe_allow_html=True)
        st.subheader("Sign In")
        username_input = st.text_input("Username").strip().lower()
        password_input = st.text_input("Password", type="password")
        
        if st.button("Login"):
            if username_input in users and username_input != "meta_metrics" and users[username_input]["password"] == password_input:
                if username_input == "admin":
                    st.session_state.logged_in = True
                    st.session_state.username = username_input
                    st.success("Welcome Back Admin.")
                    time.sleep(0.5)
                    st.rerun()
                    
                assigned_device = users[username_input].get("device_id", "")
                if assigned_device == "":
                    users[username_input]["device_id"] = current_fp
                    save_users(users)
                    assigned_device = current_fp
                    
                if assigned_device != current_fp:
                    st.error("Hardware Mismatch: Bound to another profile.")
                else:
                    is_hardware_banned = False
                    for existing_user, profile in users.items():
                        if existing_user != "meta_metrics" and existing_user != username_input and profile.get("device_id") == current_fp:
                            if not profile.get("is_premium", False) and profile.get("searches_left", 0) <= 0:
                                is_hardware_banned = True
                                break
                    
                    if is_hardware_banned and not users[username_input].get("is_premium", False):
                        st.error("Device Lockout: Free tier limit reached on this machine. Upgrade via urpay.")
                    else:
                        st.session_state.logged_in = True
                        st.session_state.username = username_input
                        st.success("Access Granted")
                        time.sleep(0.5)
                        st.rerun()
            else:
                st.error("Invalid Username or Password.")
        st.markdown("</div>", unsafe_allow_html=True)

    elif auth_mode == "Sign Up":
        st.markdown("<div class='auth-box'>", unsafe_allow_html=True)
        st.subheader("Create Account")
        new_user = st.text_input("Choose Username").strip().lower()
        new_pass = st.text_input("Choose Password", type="password")
        
        if st.button("Register Account"):
            if new_user == "" or new_pass == "" or new_user == "meta_metrics":
                st.error("Invalid fields layout configuration.")
            elif new_user in users:
                st.error("Username already taken.")
            else:
                is_hardware_banned = False
                for existing_user, profile in users.items():
                    if existing_user != "meta_metrics" and profile.get("device_id") == current_fp:
                        if not profile.get("is_premium", False) and profile.get("searches_left", 0) <= 0:
                            is_hardware_banned = True
                            break
                            
                if is_hardware_banned:
                    st.error("Registration Denied: This device has already consumed its trial allocations.")
                else:
                    # REGISTER ACCOUNT DETAILS
                    users[new_user] = {"password": new_pass, "is_premium": False, "premium_until": None, "searches_left": 3, "pending_tx": "", "device_id": current_fp}
                    # TRACK AS A BRAND NEW UNIQUE SYSTEM ACCOUNT HITS INCREMENT
                    users["meta_metrics"]["unique_registrations"] += 1
                    save_users(users)
                    st.success("Account Ready! Select Login above.")
        st.markdown("</div>", unsafe_allow_html=True)


def show_main_workspace():
    current_user = st.session_state.username
    global users
    users = load_users()
    user_data = users[current_user]

    st.set_page_config(page_title="Vectra", layout="wide", initial_sidebar_state="collapsed")
    
    st.markdown("""
        <style>
        #MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}
        [data-testid="stSidebar"] {display: none !important;}
        .stButton>button {
            background-color: #D4AF37 !important;
            color: #0D0D0C !important;
            font-weight: 700 !important;
            border-radius: 4px !important;
            border: none !important;
            width: 100%;
        }
        .metric-card {
            background-color: #1A1A18;
            padding: 20px;
            border-radius: 6px;
            border-left: 3px solid #D4AF37;
            margin-bottom: 15px;
        }
        .admin-box {
            background-color: #111;
            padding: 20px;
            border-radius: 8px;
            border: 2px dashed #ff4b4b;
            margin-bottom: 25px;
        }
        .top-nav {
            background-color: #1A1A18;
            padding: 15px 25px;
            border-radius: 6px;
            border: 1px solid #333;
            margin-bottom: 25px;
        }
        .pricing-box {
            background-color: #0D0D0C;
            padding: 15px;
            border-radius: 6px;
            border: 1px solid #333;
            margin-top: 15px;
        }
        </style>
    """, unsafe_allow_html=True)

    # ----------------------------------------------------
    # TOP HEADER NAVIGATION BAR
    # ----------------------------------------------------
    st.markdown("<div class='top-nav'>", unsafe_allow_html=True)
    nav_col1, nav_col2, nav_col3 = st.columns([2, 3, 1])
    
    with nav_col1:
        st.write(f"### VECTRA")
        st.write(f"User: `{current_user.upper()}`")
        
    with nav_col2:
        if user_data["is_premium"]:
            expiry_display = user_data.get("premium_until", "N/A")
            st.markdown(f"<div style='background-color:#0D0D0C; padding:10px; border-radius:4px; border-left:3px solid #D4AF37; color:#D4AF37; font-weight:bold; text-align:center;'>PREMIUM ACTIVE (Expires: {expiry_display})</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"Trial Account: {user_data['searches_left']} Scans Remaining")
            pay_col1, pay_col2 = st.columns([2, 1])
            with pay_col1:
                tx_id = st.text_input("urpay TX ID", key="tx_box", label_visibility="collapsed", placeholder="Enter 75 SAR urpay Transaction ID to Upgrade")
            with pay_col2:
                if st.button("Submit Code"):
                    if tx_id.strip() != "":
                        users[current_user]["pending_tx"] = tx_id.strip()
                        save_users(users)
                        st.info("Code Sent!")
                        time.sleep(0.5)
                        st.rerun()
                        
    with nav_col3:
        st.write("") 
        if st.button("Log Out"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    # ----------------------------------------------------
    # HIT COUNTER & MONEY LEDGER: ONLY VISIBLE FOR THE ADMIN
    # ----------------------------------------------------
    if current_user == "admin":
        st.markdown("<div class='admin-box'>", unsafe_allow_html=True)
        st.write("### VECTRA HOURLY ADMIN LEDGER DECK")
        
        stat_col1, stat_col2 = st.columns(2)
        with stat_col1:
            # UNIQUE NEW ACCOUNT HITS RECORD
            st.metric(label="Unique Registered Accounts (New Hits)", value=users["meta_metrics"]["unique_registrations"])
        with stat_col2:
            # TOTAL CONSOLIDATED REVENUE POOL
            st.metric(label="Total Money Collected (Gross Intake)", value=f"{users['meta_metrics']['total_revenue_sar']} SAR")
            
        st.markdown("---")
        st.subheader("Incoming Account Upgrade Requests")
        
        fresh_users = load_users()
        pending_found = False
        
        for u_name, data in fresh_users.items():
            if u_name != "meta_metrics" and data.get("pending_tx", "") != "":
                pending_found = True
                row_col1, row_col2, row_col3, row_col4 = st.columns([1, 1.5, 1, 1])
                with row_col1:
                    st.write(f"User: `{u_name}`")
                with row_col2:
                    st.code(f"TX ID: {data['pending_tx']}", language="text")
                with row_col3:
                    if st.button(f"Approve 1 Month", key=f"app_{u_name}"):
                        expiry_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
                        users[u_name]["is_premium"] = True
                        users[u_name]["premium_until"] = expiry_date
                        users[u_name]["pending_tx"] = ""
                        
                        # LOG AUDIT: ACCUMULATE EXACTLY 75 SAR ON MANUAL APPROVAL INSIDE ACCOUNT BALANCE
                        users["meta_metrics"]["total_revenue_sar"] += 75
                        
                        save_users(users)
                        st.success(f"Activated {u_name.upper()}! +75 SAR Account Balance Generated.")
                        time.sleep(1)
                        st.rerun()
                with row_col4:
                    if st.button(f"Reject/Delete", key=f"del_{u_name}"):
                        users[u_name]["pending_tx"] = ""
                        save_users(users)
                        st.warning(f"Cleared record.")
                        time.sleep(1)
                        st.rerun()
                        
        if not pending_found:
            st.info("No incoming transaction verification queries found.")
        st.markdown("</div>", unsafe_allow_html=True)

    # ----------------------------------------------------
    # SCRAPER FRAME WORKSPACE
    # ----------------------------------------------------
    if "leads_df" not in st.session_state:
        st.session_state.leads_df = None
    if "search_executed" not in st.session_state:
        st.session_state.search_executed = False
    if "last_city" not in st.session_state:
        st.session_state.last_city = "Dammam"

    if not user_data["is_premium"] and user_data["searches_left"] <= 0:
        st.markdown("""
            <div style='background-color: #1A1A18; padding: 40px; border-radius: 8px; border: 1px solid #D4AF37; text-align: center; max-width:700px; margin: 40px auto;'>
                <h3 style='color: #D4AF37;'>Paywall Intercept</h3>
                <p>Your free trial scans are complete. Please upgrade your tier to continue searching.</p>
                <p>Cost: 75 SAR / Month | urpay Number: 0594967671</p>
            </div>
        """, unsafe_allow_html=True)
    else:
        col1, col2 = st.columns(2)
        with col1:
            business_type = st.text_input("Target Business Sector", placeholder="e.g., Cafes, Gyms")
        with col2:
            city_target = st.text_input("Target City/Location", placeholder="e.g., Dammam, New York, London")

        if st.button("Snipe Vulnerable Leads"):
            if not business_type or not city_target:
                st.error("Please fill out both fields.")
            else:
                search_query = f"{business_type} in {city_target}"
                st.session_state.last_city = city_target.strip().lower()
                if not user_data["is_premium"]:
                    users[current_user]["searches_left"] -= 1
                    save_users(users)
                    
                with st.spinner("Extracting targets..."):
                    st.session_state.leads_df = free_sniper_scraper(search_query, user_data["is_premium"])
                    st.session_state.search_executed = True
                st.rerun()

    # ----------------------------------------------------
    # DATA INTERFACE DISPLAY
    # ----------------------------------------------------
    if st.session_state.search_executed and st.session_state.leads_df is not None:
        df_results = st.session_state.leads_df
        if not df_results.empty:
            vulnerable_leads = df_results[df_results["Audit Status"] == "Vulnerable"]
            
            m1, m2, m3 = st.columns(3)
            with m1:
                st.markdown(f"<div class='metric-card'><strong>Total Scanned</strong><br><span style='font-size:24px;'>{len(df_results)}</span></div>", unsafe_allow_html=True)
            with m2:
                st.markdown(f"<div class='metric-card'><strong>Vulnerable Prospects</strong><br><span style='font-size:24px; color:#D4AF37;'>{len(vulnerable_leads)}</span></div>", unsafe_allow_html=True)
            with m3:
                density = (len(vulnerable_leads) / len(df_results)) * 100 if len(df_results) > 0 else 0
                st.markdown(f"<div class='metric-card'><strong>Opportunity Density</strong><br><span style='font-size:24px; color:#D4AF37;'>{density:.1f}%</span></div>", unsafe_allow_html=True)
            
            st.dataframe(
                df_results, 
                use_container_width=True,
                column_config={"Google Maps Link": st.column_config.LinkColumn("Google Maps Link", display_text="Open Location")}
            )
            
            csv = df_results.to_csv(index=False).encode('utf-8')
            st.download_button(label="Export Lead List (CSV)", data=csv, file_name="vectra_report.csv", mime='text/csv')
            
            # ----------------------------------------------------
            # GEOLOCATIONAL MULTI-CURRENCY CONVERTER PRICE ENGINE
            # ----------------------------------------------------
            # ----------------------------------------------------
            # DYNAMIC GLOBAL GEOLOCATIONAL PRICING STRATEGY ENGINE
            # ----------------------------------------------------
            st.markdown("---")
            st.write("### LOCALIZED TARGET OPPORTUNITY PRICING STRATEGY")
            selected_biz = st.selectbox("Choose Target Client Prospect", df_results["Business Name"].tolist())
            biz_row = df_results[df_results["Business Name"] == selected_biz].iloc[0]
            
            # Global Currency Data Matrix & Modifier Mapping (Covers all major regions dynamically)
            currency_map = {
                # Gulf & Middle East
                "sar": {"code": "SAR", "rate": 1.0},
                "dubai": {"code": "AED", "rate": 0.98}, "uae": {"code": "AED", "rate": 0.98}, "abu dhabi": {"code": "AED", "rate": 0.98},
                "kuwait": {"code": "KWD", "rate": 0.082}, "kwt": {"code": "KWD", "rate": 0.082},
                "qatar": {"code": "QAR", "rate": 0.97}, "doha": {"code": "QAR", "rate": 0.97},
                "bahrain": {"code": "BHD", "rate": 0.10}, "oman": {"code": "OMR", "rate": 0.10},
                "egypt": {"code": "EGP", "rate": 12.5}, "cairo": {"code": "EGP", "rate": 12.5},
                
                # North America
                "usa": {"code": "USD", "rate": 0.27}, "america": {"code": "USD", "rate": 0.27}, "york": {"code": "USD", "rate": 0.27}, "california": {"code": "USD", "rate": 0.27}, "texas": {"code": "USD", "rate": 0.27}, "miami": {"code": "USD", "rate": 0.27}, "los angeles": {"code": "USD", "rate": 0.27},
                "canada": {"code": "CAD", "rate": 0.37}, "toronto": {"code": "CAD", "rate": 0.37}, "vancouver": {"code": "CAD", "rate": 0.37},
                
                # Europe & UK
                "uk": {"code": "GBP", "rate": 0.21}, "london": {"code": "GBP", "rate": 0.21}, "birmingham": {"code": "GBP", "rate": 0.21}, "manchester": {"code": "GBP", "rate": 0.21}, "england": {"code": "GBP", "rate": 0.21},
                "europe": {"code": "EUR", "rate": 0.25}, "france": {"code": "EUR", "rate": 0.25}, "paris": {"code": "EUR", "rate": 0.25}, "germany": {"code": "EUR", "rate": 0.25}, "berlin": {"code": "EUR", "rate": 0.25}, "italy": {"code": "EUR", "rate": 0.25}, "rome": {"code": "EUR", "rate": 0.25}, "spain": {"code": "EUR", "rate": 0.25}, "madrid": {"code": "EUR", "rate": 0.25},
                
                # Asia & Oceania
                "australia": {"code": "AUD", "rate": 0.41}, "sydney": {"code": "AUD", "rate": 0.41}, "melbourne": {"code": "AUD", "rate": 0.41},
                "singapore": {"code": "SGD", "rate": 0.36},
                "india": {"code": "INR", "rate": 22.4}, "mumbai": {"code": "INR", "rate": 22.4}, "delhi": {"code": "INR", "rate": 22.4},
                "japan": {"code": "JPY", "rate": 42.1}, "tokyo": {"code": "JPY", "rate": 42.1}
            }

            # Global Fallback Engine: If a country/city is not in the list, default cleanly to global USD billing standard
            currency = "USD"
            base_modifier = 0.27
            
            target_clean = st.session_state.last_city.lower().strip()
            
            # Search the map array for any overlapping keyword matches
            for location_keyword, data in currency_map.items():
                if location_keyword in target_clean:
                    currency = data["code"]
                    base_modifier = data["rate"]
                    break

            st.markdown("<div class='pricing-box'>", unsafe_allow_html=True)
            st.write(f"#### Vulnerability Audit for: `{selected_biz.upper()}`")
            
            if "No Direct Messaging" in biz_row["Identified Flaw"]:
                price = int(1200 * base_modifier)
                st.markdown(f"**Identified Vulnerability:** {biz_row['Identified Flaw']}")
                st.markdown("**Recommended Solution:** AI-Driven Automatic Lead Capture Funnel Setup & Instant Message Automation.")
                st.markdown(f"**Suggested Execution Delivery Fee Pitch:** `{price:,} {currency}` flat-rate delivery retainer.")
            else:
                price = int(950 * base_modifier)
                st.markdown(f"**Identified Vulnerability:** {biz_row['Identified Flaw']}")
                st.markdown("**Recommended Solution:** Automated Reputation Management Campaign Strategy Plan.")
                st.markdown(f"**Suggested Execution Delivery Fee Pitch:** `{price:,} {currency}` single installation fee.")
            st.markdown("</div>", unsafe_allow_html=True)
            
        else:
            st.warning("No records found matching search parameters.")

# ----------------------------------------------------
# 4. ROUTING LOGIC CONTROLLER
# ----------------------------------------------------
if not st.session_state.logged_in:
    show_login_page()
else:
    show_main_workspace()