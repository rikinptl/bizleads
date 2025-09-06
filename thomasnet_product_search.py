from seleniumbase import SB
import time
import pandas as pd
import json
import re
from urllib.parse import urljoin, urlparse

def verify_success(sb):
    """Verify that we're successfully logged in"""
    try:
        # Look for elements that indicate successful login
        success_selectors = [
            'a[href*="logout"]',
            'a[href*="profile"]',
            '.user-menu',
            '.dashboard',
            '[data-testid*="user"]',
            '.logged-in',
            'a:contains("Logout")',
            'a:contains("Profile")',
            'a:contains("Account")',
            'a:contains("My Account")'
        ]
        
        for selector in success_selectors:
            try:
                if sb.driver.find_element('css selector', selector).is_displayed():
                    print(f"✅ Success! Found: {selector}")
                    return True
            except:
                continue
        
        # Check if we're still on login page (failed)
        try:
            if sb.driver.find_element('css selector', 'input[placeholder*="Business Email"]').is_displayed():
                print("❌ Still on login page - login failed")
                return False
        except:
            pass
            
        print("⚠️ Could not verify success, but proceeding...")
        return True
        
    except Exception as e:
        print(f"⚠️ Verification error: {e}")
        return True

def login_thomasnet(sb):
    """Perform ThomasNet login"""
    try:
        print("🚀 Starting ThomasNet login...")
        
        # Navigate to ThomasNet
        sb.uc_open_with_reconnect("https://www.thomasnet.com/", 3)
        time.sleep(3)
        
        # Find and click login button - use direct element finding
        print("🔍 Looking for login button...")
        
        # Try to find login button using different methods
        login_clicked = False
        
        # Method 1: Direct XPath for button with "Login" text
        try:
            login_button = sb.driver.find_element('xpath', "//button[contains(text(), 'Login')]")
            if login_button.is_displayed() and login_button.is_enabled():
                login_button.click()
                print("✅ Login button clicked using XPath")
                login_clicked = True
        except:
            pass
        
        # Method 2: Look for any element with "Login" text
        if not login_clicked:
            try:
                login_elements = sb.driver.find_elements('xpath', "//*[contains(text(), 'Login')]")
                for elem in login_elements:
                    if elem.is_displayed() and elem.is_enabled():
                        elem.click()
                        print(f"✅ Login element clicked: {elem.tag_name} - '{elem.text}'")
                        login_clicked = True
                        break
            except:
                pass
        
        if not login_clicked:
            print("❌ Could not find login button")
            return False
        
        time.sleep(3)
        
        # Now we should be on the login page - enter email
        print("🔍 Looking for email field...")
        
        # Look for the Business Email field
        email_field = None
        try:
            # Try different selectors for the email field
            email_selectors = [
                'input[placeholder*="Business Email"]',
                'input[type="email"]',
                'input[name*="email"]',
                'input[name*="username"]',
                '#email',
                '#username'
            ]
            
            for selector in email_selectors:
                try:
                    email_field = sb.driver.find_element('css selector', selector)
                    if email_field.is_displayed():
                        print(f"✅ Found email field: {selector}")
                        break
                except:
                    continue
        except:
            pass
        
        if email_field:
            # Clear and enter email
            email_field.clear()
            email_field.send_keys("rknptl56@gmail.com")
            print("✅ Email entered")
            time.sleep(2)
            
            # Look for Continue button - try multiple approaches
            print("🔍 Looking for continue/submit button...")
            
            # Method 1: Try to find visible button with "Continue" text
            try:
                continue_button = sb.driver.find_element('xpath', "//button[contains(text(), 'Continue')]")
                if continue_button.is_displayed() and continue_button.is_enabled():
                    continue_button.click()
                    print("✅ Continue button clicked using XPath")
                else:
                    raise Exception("Button not clickable")
            except:
                # Method 2: Try JavaScript click
                try:
                    continue_button = sb.driver.find_element('xpath', "//button[contains(text(), 'Continue')]")
                    sb.driver.execute_script("arguments[0].click();", continue_button)
                    print("✅ Continue button clicked using JavaScript")
                except:
                    # Method 3: Try pressing Enter on email field
                    try:
                        email_field.send_keys('\n')
                        print("✅ Pressed Enter to submit email")
                    except:
                        # Method 4: Try to find any submit button
                        try:
                            submit_buttons = sb.driver.find_elements('css selector', 'button[type="submit"]')
                            for btn in submit_buttons:
                                if btn.is_displayed() and btn.is_enabled():
                                    btn.click()
                                    print("✅ Submit button clicked")
                                    break
                        except:
                            print("⚠️ Could not submit email, but continuing...")
            
            time.sleep(3)
            
            # Handle CAPTCHA if present
            print("🔍 Checking for CAPTCHA...")
            try:
                # Look for various CAPTCHA elements
                captcha_selectors = [
                    'input[value*="Verify"]',
                    'iframe[src*="recaptcha"]',
                    'iframe[src*="captcha"]',
                    '[data-sitekey]',
                    '.g-recaptcha',
                    '.h-captcha'
                ]
                
                captcha_found = False
                for selector in captcha_selectors:
                    try:
                        captcha_elem = sb.driver.find_element('css selector', selector)
                        if captcha_elem.is_displayed():
                            print(f"🔍 CAPTCHA detected: {selector}")
                            captcha_found = True
                            break
                    except:
                        continue
                
                if captcha_found:
                    print("🤖 Attempting to solve CAPTCHA...")
                    try:
                        sb.uc_gui_click_captcha()
                        print("✅ GUI CAPTCHA click performed")
                    except Exception as e:
                        print(f"⚠️ CAPTCHA solving failed: {e}")
                        print("⏳ Please solve the CAPTCHA manually and press Enter...")
                        input()
                else:
                    print("✅ No CAPTCHA detected")
                
                time.sleep(5)
            except Exception as e:
                print(f"⚠️ CAPTCHA handling error: {e}")
            
            # Look for password field
            print("🔍 Looking for password field...")
            password_field = None
            try:
                password_selectors = [
                    'input[type="password"]',
                    'input[name*="password"]',
                    'input[placeholder*="Password"]',
                    '#password'
                ]
                
                for selector in password_selectors:
                    try:
                        password_field = sb.driver.find_element('css selector', selector)
                        if password_field.is_displayed():
                            print(f"✅ Found password field: {selector}")
                            break
                    except:
                        continue
            except:
                pass
            
            if password_field:
                # Wait longer for the field to be interactable
                time.sleep(5)
                
                # Try multiple approaches to interact with password field
                password_entered = False
                
                # Method 1: Try direct interaction
                try:
                    sb.driver.execute_script("arguments[0].scrollIntoView();", password_field)
                    time.sleep(2)
                    password_field.clear()
                    password_field.send_keys("Rikinpatel@56")
                    print("✅ Password entered directly")
                    password_entered = True
                except Exception as e:
                    print(f"⚠️ Direct password entry failed: {e}")
                
                # Method 2: Try JavaScript to set the value
                if not password_entered:
                    try:
                        sb.driver.execute_script("arguments[0].value = 'Rikinpatel@56';", password_field)
                        print("✅ Password entered via JavaScript")
                        password_entered = True
                    except Exception as e:
                        print(f"⚠️ JavaScript password entry failed: {e}")
                
                # Method 3: Try clicking first, then typing
                if not password_entered:
                    try:
                        password_field.click()
                        time.sleep(1)
                        password_field.send_keys("Rikinpatel@56")
                        print("✅ Password entered after click")
                        password_entered = True
                    except Exception as e:
                        print(f"⚠️ Click then type failed: {e}")
                
                if not password_entered:
                    print("❌ Could not enter password")
                    return False
                
                time.sleep(2)
                
                # Submit password - try multiple approaches
                try:
                    # Method 1: Try to find submit button
                    submit_button = sb.driver.find_element('xpath', "//button[contains(text(), 'Sign In') or contains(text(), 'Login') or contains(text(), 'Submit')]")
                    if submit_button.is_displayed() and submit_button.is_enabled():
                        submit_button.click()
                        print("✅ Submit button clicked")
                    else:
                        raise Exception("Button not clickable")
                except:
                    # Method 2: Try JavaScript click
                    try:
                        submit_button = sb.driver.find_element('xpath', "//button[contains(text(), 'Sign In') or contains(text(), 'Login') or contains(text(), 'Submit')]")
                        sb.driver.execute_script("arguments[0].click();", submit_button)
                        print("✅ Submit button clicked using JavaScript")
                    except:
                        # Method 3: Press Enter
                        try:
                            password_field.send_keys('\n')
                            print("✅ Pressed Enter to submit password")
                        except:
                            print("⚠️ Could not submit password, but continuing...")
                
                time.sleep(5)
            else:
                print("❌ Could not find password field")
                return False
        else:
            print("❌ Could not find email field")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False

def search_product_on_thomasnet(sb, product_name):
    """Search for a product on ThomasNet"""
    try:
        print(f"🔍 Searching for product: {product_name}")
        
        # Navigate to ThomasNet search
        sb.uc_open_with_reconnect("https://www.thomasnet.com/", 3)
        time.sleep(2)
        
        # Look for search box
        search_box = None
        try:
            search_selectors = [
                'input[placeholder*="By Category, Company or Brand"]',
                'input[placeholder*="search"]',
                'input[placeholder*="Search"]',
                'input[name*="search"]',
                'input[type="search"]',
                '#search',
                '.search-input'
            ]
            
            for selector in search_selectors:
                try:
                    search_box = sb.driver.find_element('css selector', selector)
                    if search_box.is_displayed():
                        print(f"✅ Found search box: {selector}")
                        break
                except:
                    continue
        except:
            pass
        
        if search_box:
            # Clear and enter product name
            search_box.clear()
            search_box.send_keys(product_name)
            print(f"✅ Entered search term: {product_name}")
            time.sleep(1)
            
            # Submit search - try multiple approaches
            try:
                # Method 1: Look for Search button
                search_button = sb.driver.find_element('xpath', "//button[contains(text(), 'Search')]")
                if search_button.is_displayed() and search_button.is_enabled():
                    search_button.click()
                    print("✅ Search button clicked")
                else:
                    raise Exception("Button not clickable")
            except:
                # Method 2: Try pressing Enter
                try:
                    search_box.send_keys('\n')
                    print("✅ Pressed Enter to submit search")
                except:
                    # Method 3: Try JavaScript click on search button
                    try:
                        search_button = sb.driver.find_element('xpath', "//button[contains(text(), 'Search')]")
                        sb.driver.execute_script("arguments[0].click();", search_button)
                        print("✅ Search button clicked via JavaScript")
                    except:
                        print("⚠️ Could not submit search, but continuing...")
            
            time.sleep(3)
            return True
        else:
            print("❌ Could not find search box")
            return False
            
    except Exception as e:
        print(f"❌ Search error: {e}")
        return False

def click_all_button(sb):
    """Click the 'All' button to show all results"""
    try:
        print("🔍 Looking for 'All' button...")
        
        # Try to find the All button
        all_button = None
        try:
            all_button = sb.driver.find_element('xpath', "//button[@aria-controls='listbox' and contains(text(), 'All')]")
            if all_button.is_displayed() and all_button.is_enabled():
                all_button.click()
                print("✅ All button clicked")
                time.sleep(2)
                return True
        except:
            pass
        
        # Alternative: look for any button with "All" text
        try:
            all_buttons = sb.driver.find_elements('xpath', "//button[contains(text(), 'All')]")
            for btn in all_buttons:
                if btn.is_displayed() and btn.is_enabled():
                    btn.click()
                    print("✅ All button clicked (alternative)")
                    time.sleep(2)
                    return True
        except:
            pass
        
        print("⚠️ Could not find All button, continuing...")
        return False
        
    except Exception as e:
        print(f"⚠️ All button error: {e}")
        return False

def extract_business_info(type_revenue_text):
    """Extract business information from type_revenue_established field"""
    if not type_revenue_text or pd.isna(type_revenue_text):
        return {
            'business_type': '',
            'revenue_range': '',
            'established_year': '',
            'company_size': ''
        }
    
    text = str(type_revenue_text)
    
    # Extract business type
    business_type = ''
    if 'Manufacturer' in text:
        business_type = 'Manufacturer'
    elif 'Distributor' in text:
        business_type = 'Distributor'
    elif 'Service Company' in text:
        business_type = 'Service Company'
    elif 'Custom Manufacturer' in text:
        business_type = 'Custom Manufacturer'
    
    # Extract revenue range
    revenue_range = ''
    if '$250 Mil. and over' in text:
        revenue_range = '$250M+'
    elif '$100 - 249.9 Mil' in text:
        revenue_range = '$100-249.9M'
    elif '$50 - 99.9 Mil' in text:
        revenue_range = '$50-99.9M'
    elif '$25 - 49.9 Mil' in text:
        revenue_range = '$25-49.9M'
    elif '$10 - 24.9 Mil' in text:
        revenue_range = '$10-24.9M'
    elif '$5 - 9.9 Mil' in text:
        revenue_range = '$5-9.9M'
    elif '$1 - 4.9 Mil' in text:
        revenue_range = '$1-4.9M'
    elif 'Under $1 Mil' in text:
        revenue_range = 'Under $1M'
    elif 'N/A Revenue' in text:
        revenue_range = 'N/A'
    
    # Extract established year
    established_year = ''
    import re
    year_match = re.search(r'Est\.\s*(\d{4})', text)
    if year_match:
        established_year = year_match.group(1)
    
    # Determine company size
    company_size = ''
    if revenue_range == '$250M+' or revenue_range == '$100-249.9M':
        company_size = 'Large'
    elif revenue_range == '$50-99.9M' or revenue_range == '$25-49.9M':
        company_size = 'Medium-Large'
    elif revenue_range == '$10-24.9M' or revenue_range == '$5-9.9M':
        company_size = 'Medium'
    elif revenue_range == '$1-4.9M' or revenue_range == 'Under $1M':
        company_size = 'Small'
    elif revenue_range == 'N/A':
        company_size = 'Unknown'
    
    return {
        'business_type': business_type,
        'revenue_range': revenue_range,
        'established_year': established_year,
        'company_size': company_size
    }

def extract_company_info(sb, product_name):
    """Extract company information from current page"""
    try:
        print("📋 Extracting company information...")
        
        companies = []
        
        # Find all company cards/containers - use the correct selector
        company_containers = sb.driver.find_elements('xpath', "//div[contains(@class, 'search-result-supplier_supplierHeaderItem')]")
        
        if not company_containers:
            # Try alternative selectors
            company_containers = sb.driver.find_elements('xpath', "//div[contains(@class, 'company') or contains(@class, 'supplier') or contains(@class, 'result')]")
        
        print(f"Found {len(company_containers)} potential company containers")
        
        # Get all type/revenue data from the page
        all_type_elements = sb.driver.find_elements('xpath', "//span[@data-sentry-component='transformEncodedTextToHtml']")
        all_bio_elements = sb.driver.find_elements('xpath', "//p[contains(@class, 'txt-clamp')]")
        
        print(f"Found {len(all_type_elements)} type elements, {len(all_bio_elements)} bio elements")
        
        for i, container in enumerate(company_containers[:10]):  # Limit to first 10 for testing
            try:
                company_data = {
                    'product': product_name,
                    'company_name': '',
                    'location': '',
                    'business_type': '',
                    'revenue_range': '',
                    'established_year': '',
                    'company_size': '',
                    'website': '',
                    'bio': '',
                    'type_revenue_established': ''  # Keep original for reference
                }
                
                # Extract company name - use the correct selector
                try:
                    name_elements = container.find_elements('xpath', ".//button[contains(@class, 'txt-darkblue-90')]")
                    for name_elem in name_elements:
                        if name_elem.text.strip():
                            company_data['company_name'] = name_elem.text.strip()
                            break
                except:
                    pass
                
                # Extract location - look for location icon and text below company name
                try:
                    # Method 1: Look for location icon with l-icon name="location-dot" and get following text
                    location_icons = container.find_elements('xpath', ".//l-icon[@name='location-dot']")
                    for icon in location_icons:
                        try:
                            # Get the parent element that contains both icon and text
                            parent_element = icon.find_element('xpath', "..")
                            parent_text = parent_element.text.strip()
                            
                            # Split by newlines and find the location text
                            lines = parent_text.split('\n')
                            for j, line in enumerate(lines):
                                line = line.strip()
                                # Skip empty lines and company name
                                if line and line != company_data['company_name']:
                                    # This is likely the location
                                    company_data['location'] = line
                                    print(f"    📍 Found location (method 1): {company_data['location']}")
                                    break
                            if company_data['location']:
                                break
                        except:
                            continue
                    
                    # Method 2: Look for location elements that follow the location icon
                    if not company_data['location']:
                        location_elements = container.find_elements('xpath', ".//l-icon[@name='location-dot']/following-sibling::*")
                        for loc_elem in location_elements:
                            if loc_elem.text.strip():
                                company_data['location'] = loc_elem.text.strip()
                                print(f"    📍 Found location (method 2): {company_data['location']}")
                                break
                    
                    # Method 3: Look for location in the same container as the icon
                    if not company_data['location']:
                        # Find all text elements that might contain location
                        all_text_elements = container.find_elements('xpath', ".//*[text()]")
                        for elem in all_text_elements:
                            text = elem.text.strip()
                            if (text and 
                                text != company_data['company_name'] and
                                len(text) > 0 and
                                len(text) < 100 and  # Locations are usually short
                                (',' in text or 
                                 any(word in text.lower() for word in ['inc', 'llc', 'corp', 'ltd', 'usa', 'us', 'ca', 'ny', 'tx', 'fl', 'pa', 'il', 'oh', 'mi', 'ga', 'nc', 'va', 'wa', 'or', 'az', 'co', 'ut', 'nv', 'id', 'mt', 'wy', 'nd', 'sd', 'ne', 'ks', 'ok', 'ar', 'la', 'ms', 'al', 'tn', 'ky', 'in', 'wi', 'mn', 'ia', 'mo', 'ct', 'ri', 'nh', 'vt', 'me', 'ak', 'hi']) or
                                 len(text.split()) <= 4)):  # Short text is often location
                                company_data['location'] = text
                                print(f"    📍 Found location (method 3): {company_data['location']}")
                                break
                    
                    # Method 4: Look for common location patterns in the container text
                    if not company_data['location']:
                        container_text = container.text
                        lines = container_text.split('\n')
                        for line in lines:
                            line = line.strip()
                            # Look for location patterns (city, state, country, etc.)
                            if (line and 
                                line != company_data['company_name'] and
                                len(line) > 0 and
                                len(line) < 100 and
                                (',' in line or 
                                 any(word in line.lower() for word in ['inc', 'llc', 'corp', 'ltd', 'usa', 'us', 'ca', 'ny', 'tx', 'fl', 'pa', 'il', 'oh', 'mi', 'ga', 'nc', 'va', 'wa', 'or', 'az', 'co', 'ut', 'nv', 'id', 'mt', 'wy', 'nd', 'sd', 'ne', 'ks', 'ok', 'ar', 'la', 'ms', 'al', 'tn', 'ky', 'in', 'wi', 'mn', 'ia', 'mo', 'ct', 'ri', 'nh', 'vt', 'me', 'ak', 'hi']) or
                                 len(line.split()) <= 4)):  # Short lines are often locations
                                company_data['location'] = line
                                print(f"    📍 Found location (method 4): {company_data['location']}")
                                break
                
                except Exception as e:
                    print(f"    ⚠️ Location extraction error: {e}")
                    pass
                
                # Extract type/revenue/established - get from the corresponding index in all_type_elements
                if i < len(all_type_elements):
                    try:
                        type_text = all_type_elements[i].text.strip()
                        if type_text:
                            company_data['type_revenue_established'] = type_text
                            
                            # Extract organized business information
                            business_info = extract_business_info(type_text)
                            company_data['business_type'] = business_info['business_type']
                            company_data['revenue_range'] = business_info['revenue_range']
                            company_data['established_year'] = business_info['established_year']
                            company_data['company_size'] = business_info['company_size']
                    except:
                        pass
                
                # Extract bio - get from the corresponding index in all_bio_elements
                if i < len(all_bio_elements):
                    try:
                        bio_text = all_bio_elements[i].text.strip()
                        if bio_text:
                            company_data['bio'] = bio_text
                    except:
                        pass
                
                # Look for "Show More" button using the specific XPath pattern
                try:
                    # Use the specific XPath pattern you provided, but adapt it for each container
                    more_button_xpath = f"//*[@id=\"__next\"]/div/main/div/div/main/div[3]/l-panel[{i+1}]/div[2]/div[2]/button"
                    more_buttons = sb.driver.find_elements('xpath', more_button_xpath)
                    
                    for more_btn in more_buttons:
                        if more_btn.is_displayed() and more_btn.is_enabled():
                            print(f"✅ Clicking Show More button for {company_data['company_name']}")
                            more_btn.click()
                            time.sleep(3)  # Wait longer for content to load
                            
                            # Now look for website links specifically for this company
                            try:
                                # First, try to find website links within the expanded content of this specific company
                                # Look for links that appear after clicking Show More for this specific company
                                company_website_found = False
                                
                                # Method 1: Look for links within the same l-panel as the company
                                panel_xpath = f"//*[@id=\"__next\"]/div/main/div/div/main/div[3]/l-panel[{i+1}]"
                                try:
                                    panel_links = sb.driver.find_elements('xpath', f"{panel_xpath}//a[@href]")
                                    for link in panel_links:
                                        href = link.get_attribute('href')
                                        text = link.text.strip()
                                        
                                        # Filter for external company websites
                                        if (href and 
                                            'thomasnet.com' not in href and 
                                            'smartadserver.com' not in href and
                                            'linkedin.com' not in href and
                                            'youtube.com' not in href and
                                            'instagram.com' not in href and
                                            'xometry.com' not in href and
                                            len(text) > 0 and
                                            ('www.' in href or 'http' in href) and
                                            not any(ad_domain in href for ad_domain in ['google.com', 'facebook.com', 'twitter.com'])):
                                            
                                            company_data['website'] = href
                                            print(f"    ✅ Found website in panel: {href}")
                                            company_website_found = True
                                            break
                                except:
                                    pass
                                
                                # Method 2: If no website found in panel, look for the most recently appeared external link
                                if not company_website_found:
                                    # Look for all external links that might have appeared after clicking Show More
                                    all_external_links = sb.driver.find_elements('xpath', "//a[@href and @target='_blank']")
                                    for link in all_external_links:
                                        href = link.get_attribute('href')
                                        text = link.text.strip()
                                        
                                        if (href and 
                                            'thomasnet.com' not in href and 
                                            'smartadserver.com' not in href and
                                            'linkedin.com' not in href and
                                            'youtube.com' not in href and
                                            'instagram.com' not in href and
                                            'xometry.com' not in href and
                                            len(text) > 0 and
                                            ('www.' in href or 'http' in href) and
                                            not any(ad_domain in href for ad_domain in ['google.com', 'facebook.com', 'twitter.com'])):
                                            
                                            # Check if this link has the specific class pattern for company websites
                                            link_class = link.get_attribute('class')
                                            if 'pad-t-1' in link_class or 'pad-b-1' in link_class:
                                                company_data['website'] = href
                                                print(f"    ✅ Found website with class: {href}")
                                                break
                                
                                # Method 3: Look for any link with website-like text that appeared after Show More
                                if not company_website_found:
                                    website_text_elements = sb.driver.find_elements('xpath', "//a[contains(text(), 'www.') or contains(text(), 'http')]")
                                    for elem in website_text_elements:
                                        href = elem.get_attribute('href')
                                        text = elem.text.strip()
                                        
                                        if (href and 
                                            'thomasnet.com' not in href and 
                                            'smartadserver.com' not in href and
                                            len(text) > 0 and
                                            ('www.' in href or 'http' in href)):
                                            
                                            company_data['website'] = href
                                            print(f"    ✅ Found website by text: {href}")
                                            break
                                            
                            except Exception as e:
                                print(f"    ⚠️ Website extraction error: {e}")
                            break
                except Exception as e:
                    print(f"  ⚠️ Show More button error for {company_data['company_name']}: {e}")
                
                # Only add if we have at least a company name
                if company_data['company_name']:
                    companies.append(company_data)
                    print(f"  ✅ Extracted: {company_data['company_name']}")
                    if company_data['location']:
                        print(f"    📍 Location: {company_data['location']}")
                    if company_data['business_type']:
                        print(f"    🏭 Business Type: {company_data['business_type']}")
                    if company_data['revenue_range']:
                        print(f"    💰 Revenue: {company_data['revenue_range']}")
                    if company_data['established_year']:
                        print(f"    📅 Established: {company_data['established_year']}")
                    if company_data['company_size']:
                        print(f"    📊 Size: {company_data['company_size']}")
                    if company_data['website']:
                        print(f"    🌐 Website: {company_data['website']}")
                    if company_data['bio']:
                        print(f"    📝 Bio: {company_data['bio'][:100]}...")
                
            except Exception as e:
                print(f"  ⚠️ Error extracting company {i}: {e}")
                continue
        
        print(f"✅ Extracted {len(companies)} companies")
        return companies
        
    except Exception as e:
        print(f"❌ Company extraction error: {e}")
        return []

def check_next_page(sb):
    """Check if there's a next page and navigate to it"""
    try:
        # Look for next page button
        next_buttons = sb.driver.find_elements('xpath', "//button[contains(text(), 'Next') or contains(@aria-label, 'Next')]")
        
        for next_btn in next_buttons:
            if next_btn.is_displayed() and next_btn.is_enabled():
                next_btn.click()
                print("✅ Navigated to next page")
                time.sleep(3)
                return True
        
        # Alternative: look for pagination
        try:
            current_page = sb.driver.find_element('xpath', "//*[contains(@class, 'current') or contains(@aria-current, 'true')]")
            next_page = current_page.find_element('xpath', "following-sibling::*[1]")
            if next_page.is_displayed() and next_page.is_enabled():
                next_page.click()
                print("✅ Navigated to next page (pagination)")
                time.sleep(3)
                return True
        except:
            pass
        
        print("⚠️ No next page found")
        return False
        
    except Exception as e:
        print(f"⚠️ Next page error: {e}")
        return False

def process_all_pages_for_product(sb, product_name):
    """Process all pages for a given product"""
    all_companies = []
    page_num = 1
    
    print(f"📄 Processing all pages for product: {product_name}")
    
    while True:
        print(f"  📄 Page {page_num}")
        
        # Extract companies from current page
        companies = extract_company_info(sb, product_name)
        all_companies.extend(companies)
        
        # Check for next page
        if not check_next_page(sb):
            break
        
        page_num += 1
        
        # Safety limit
        if page_num > 10:
            print("⚠️ Reached page limit (10), stopping")
            break
    
    print(f"✅ Total companies found for {product_name}: {len(all_companies)}")
    return all_companies

def save_progress(products, current_index, results, progress_file="search_progress.json"):
    """Save current progress to resume later if needed"""
    try:
        progress_data = {
            "products": products,
            "current_index": current_index,
            "completed_products": products[:current_index],
            "remaining_products": products[current_index:],
            "results_count": len(results),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        with open(progress_file, 'w', encoding='utf-8') as f:
            json.dump(progress_data, f, indent=2)
        
        print(f"💾 Progress saved to {progress_file}")
        return True
    except Exception as e:
        print(f"⚠️ Failed to save progress: {e}")
        return False

def clean_data_for_excel(data):
    """Clean data to remove unwanted characters that cause issues in Excel"""
    if isinstance(data, str):
        # Remove black dots and other problematic characters
        cleaned = data.replace('⚫', ' • ')  # Replace black dot with bullet
        cleaned = cleaned.replace('•', ' • ')  # Ensure consistent bullet formatting
        cleaned = cleaned.replace('  ', ' ')  # Remove double spaces
        cleaned = cleaned.strip()  # Remove leading/trailing whitespace
        return cleaned
    return data

def clean_results_for_excel(results):
    """Clean all results data for Excel compatibility"""
    cleaned_results = []
    for result in results:
        cleaned_result = {}
        for key, value in result.items():
            cleaned_result[key] = clean_data_for_excel(value)
        cleaned_results.append(cleaned_result)
    return cleaned_results

def load_progress(progress_file="search_progress.json"):
    """Load previous progress if available"""
    try:
        if os.path.exists(progress_file):
            with open(progress_file, 'r', encoding='utf-8') as f:
                progress_data = json.load(f)
            
            print(f"📂 Found previous progress from {progress_data.get('timestamp', 'unknown time')}")
            print(f"  📋 {len(progress_data.get('completed_products', []))} products already completed")
            print(f"  🔄 {len(progress_data.get('remaining_products', []))} products remaining")
            
            return progress_data
    except Exception as e:
        print(f"⚠️ Error loading progress: {e}")
    
    return None

def load_catalog_products(catalog_file="catalog.json"):
    """Load product names from catalog.json - simple format"""
    try:
        print(f"📚 Loading products from {catalog_file}...")
        with open(catalog_file, 'r', encoding='utf-8') as f:
            catalog = json.load(f)
        
        # Extract product names from simple format
        products = []
        
        if isinstance(catalog, dict) and 'products' in catalog:
            print("📋 Processing simple catalog format...")
            products = catalog['products']
            
            # Ensure all items are strings
            products = [str(product).strip() for product in products if product]
            
            print(f"  ✅ Loaded {len(products)} products:")
            for i, product in enumerate(products, 1):
                print(f"    {i}. {product}")
        
        elif isinstance(catalog, list):
            print("📋 Processing catalog as list format...")
            products = [str(item).strip() for item in catalog if item]
            
            print(f"  ✅ Loaded {len(products)} products:")
            for i, product in enumerate(products, 1):
                print(f"    {i}. {product}")
        
        else:
            print("⚠️ Unexpected catalog format")
            products = ['ball valves', 'pumps', 'motors']
        
        if not products:
            print("⚠️ No products found in catalog, using default products")
            products = ['ball valves', 'pumps', 'motors']
        
        print(f"✅ Successfully loaded {len(products)} products from catalog")
        return products
        
    except FileNotFoundError:
        print(f"❌ Catalog file '{catalog_file}' not found")
        print("💡 Creating sample catalog.json file...")
        # Create a simple sample catalog file
        sample_catalog = {
            "products": [
                "ball valves",
                "pumps", 
                "motors",
                "bearings",
                "conveyors"
            ]
        }
        try:
            with open(catalog_file, 'w', encoding='utf-8') as f:
                json.dump(sample_catalog, f, indent=2)
            print(f"✅ Created sample {catalog_file} file")
            return load_catalog_products(catalog_file)  # Recursive call to load the new file
        except Exception as create_error:
            print(f"❌ Failed to create sample catalog: {create_error}")
            return ['ball valves', 'pumps', 'motors']
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON format in {catalog_file}: {e}")
        return ['ball valves', 'pumps', 'motors']
    except Exception as e:
        print(f"❌ Error loading catalog: {e}")
        return ['ball valves', 'pumps', 'motors']

def main():
    """Main function - login and process all products"""
    try:
        with SB(uc=True) as sb:
            # Login to ThomasNet
            if login_thomasnet(sb):
                try:
                    verify_success(sb)
                except Exception:
                    # If verification fails, try CAPTCHA solving
                    try:
                        sb.uc_gui_click_captcha()
                        print("✅ GUI CAPTCHA click performed")
                    except:
                        print("⚠️ Manual intervention needed")
                        input("Please solve any remaining CAPTCHA and press Enter...")
                    
                    time.sleep(5)
                    
                    try:
                        verify_success(sb)
                    except Exception:
                        print("⚠️ Login verification failed, but continuing...")
                
                # Load products from catalog
                print("\n📚 Loading products from catalog...")
                products = load_catalog_products()
                
                # Check for previous progress
                progress_data = load_progress()
                start_index = 0
                
                if progress_data:
                    resume = input("🔄 Resume previous search? (y/n): ").lower().strip()
                    if resume == 'y':
                        products = progress_data.get('remaining_products', products)
                        start_index = 0  # Start from beginning of remaining products
                        print(f"🔄 Resuming search with {len(products)} remaining products")
                    else:
                        print("🆕 Starting fresh search")
                
                # Process each product one by one
                all_results = []
                successful_searches = 0
                failed_searches = 0
                
                print(f"\n🚀 Starting to process {len(products)} products from catalog...")
                print("=" * 60)
                
                for i, product in enumerate(products, 1):
                    print(f"\n🎯 [{i}/{len(products)}] Processing product: '{product}'")
                    print("-" * 40)
                    
                    try:
                        # Search for product
                        if search_product_on_thomasnet(sb, product):
                            print(f"  ✅ Search successful for '{product}'")
                            
                            # Click All button to show all results
                            if click_all_button(sb):
                                print(f"  ✅ 'All' button clicked for '{product}'")
                            else:
                                print(f"  ⚠️ 'All' button not found for '{product}', continuing...")
                            
                            # Process all pages for this product
                            print(f"  🔍 Extracting company information for '{product}'...")
                            companies = process_all_pages_for_product(sb, product)
                            
                            if companies:
                                all_results.extend(companies)
                                successful_searches += 1
                                print(f"  ✅ Found {len(companies)} companies for '{product}'")
                                
                                # Show sample of found companies with organized data
                                for j, company in enumerate(companies[:3], 1):
                                    company_name = company.get('company_name', 'Unknown')
                                    location = company.get('location', 'No location')
                                    business_type = company.get('business_type', 'Unknown')
                                    revenue_range = company.get('revenue_range', 'Unknown')
                                    website = company.get('website', 'No website')
                                    print(f"    {j}. {company_name}")
                                    print(f"       📍 Location: {location}")
                                    print(f"       🏭 Type: {business_type}")
                                    print(f"       💰 Revenue: {revenue_range}")
                                    if website != 'No website':
                                        print(f"       🌐 Website: {website}")
                                if len(companies) > 3:
                                    print(f"    ... and {len(companies) - 3} more companies")
                            else:
                                print(f"  ⚠️ No companies found for '{product}'")
                        else:
                            failed_searches += 1
                            print(f"  ❌ Search failed for '{product}'")
                    
                    except Exception as e:
                        failed_searches += 1
                        print(f"  ❌ Error processing '{product}': {e}")
                    
                    # Progress update
                    print(f"  📊 Progress: {successful_searches} successful, {failed_searches} failed")
                    
                    # Save progress after each product
                    save_progress(products, i, all_results)
                    
                    # Wait between products to avoid overwhelming the server
                    if i < len(products):  # Don't wait after the last product
                        print(f"  ⏳ Waiting 5 seconds before next product...")
                        time.sleep(5)
                
                print("\n" + "=" * 60)
                print(f"📊 FINAL RESULTS:")
                print(f"  ✅ Successful searches: {successful_searches}")
                print(f"  ❌ Failed searches: {failed_searches}")
                print(f"  📋 Total products processed: {len(products)}")
                print(f"  🏢 Total companies found: {len(all_results)}")
                
                # Save results to CSV and Excel with data cleaning
                if all_results:
                    # Clean the data to remove problematic characters
                    print("🧹 Cleaning data for Excel compatibility...")
                    cleaned_results = clean_results_for_excel(all_results)
                    
                    # Save as CSV (most reliable format)
                    csv_file = "thomasnet_product_results.csv"
                    results_df = pd.DataFrame(cleaned_results)
                    results_df.to_csv(csv_file, index=False, encoding='utf-8')
                    print(f"\n✅ Results saved to {csv_file}")
                    print(f"📊 Total companies found: {len(all_results)}")
                    
                    # Save as Excel with cleaned data
                    try:
                        output_file = "thomasnet_product_results.xlsx"
                        # Use xlsxwriter engine which is more reliable
                        results_df.to_excel(output_file, index=False, engine='xlsxwriter')
                        print(f"✅ Results also saved to {output_file} (cleaned)")
                        print("🧹 Removed black dots (⚫) and cleaned formatting for Excel")
                    except Exception as excel_error:
                        print(f"⚠️ Excel save failed: {excel_error}")
                        print(f"📄 CSV file is available at: {csv_file}")
                        print("💡 You can open the CSV file in Excel or any spreadsheet program")
                else:
                    print("\n❌ No results found")
            else:
                print("❌ Login failed, cannot process products")
            
            print("✅ Process completed! Keeping browser open for 30 seconds...")
            time.sleep(30)
            
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
