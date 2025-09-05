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
                    'type_revenue_established': '',
                    'website': '',
                    'bio': ''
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
                
                # Extract type/revenue/established - get from the corresponding index in all_type_elements
                if i < len(all_type_elements):
                    try:
                        type_text = all_type_elements[i].text.strip()
                        if type_text:
                            company_data['type_revenue_established'] = type_text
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
                    if company_data['type_revenue_established']:
                        print(f"    Type: {company_data['type_revenue_established'][:100]}...")
                    if company_data['bio']:
                        print(f"    Bio: {company_data['bio'][:100]}...")
                    if company_data['website']:
                        print(f"    Website: {company_data['website']}")
                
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

def load_catalog_products(catalog_file="catalog.json"):
    """Load products from catalog.json"""
    try:
        with open(catalog_file, 'r') as f:
            catalog = json.load(f)
        
        # Extract product names (adjust based on your JSON structure)
        products = []
        
        if isinstance(catalog, list):
            # If catalog is a list of products
            for item in catalog:
                if isinstance(item, dict):
                    # Look for common product name fields
                    for key in ['name', 'product', 'title', 'product_name']:
                        if key in item:
                            products.append(item[key])
                            break
                elif isinstance(item, str):
                    products.append(item)
        elif isinstance(catalog, dict):
            # If catalog is a dictionary
            if 'products' in catalog:
                products = catalog['products']
            elif 'items' in catalog:
                products = catalog['items']
            else:
                # Try to extract from any list-like values
                for value in catalog.values():
                    if isinstance(value, list):
                        products.extend(value)
        
        print(f"✅ Loaded {len(products)} products from catalog")
        return products
        
    except FileNotFoundError:
        print(f"❌ Catalog file {catalog_file} not found")
        # Return sample products for testing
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
                
                # Process each product
                all_results = []
                
                for i, product in enumerate(products, 1):
                    print(f"\n🎯 [{i}/{len(products)}] Processing product: {product}")
                    
                    # Search for product
                    if search_product_on_thomasnet(sb, product):
                        # Click All button to show all results
                        click_all_button(sb)
                        
                        # Process all pages for this product
                        companies = process_all_pages_for_product(sb, product)
                        all_results.extend(companies)
                        
                        print(f"  ✅ Found {len(companies)} companies for {product}")
                    else:
                        print(f"  ❌ Search failed for {product}")
                    
                    # Wait between products
                    time.sleep(3)
                
                # Save results to CSV (more reliable than Excel)
                if all_results:
                    results_df = pd.DataFrame(all_results)
                    
                    # Save as CSV (most reliable format)
                    csv_file = "thomasnet_product_results.csv"
                    results_df.to_csv(csv_file, index=False, encoding='utf-8')
                    print(f"\n✅ Results saved to {csv_file}")
                    print(f"📊 Total companies found: {len(all_results)}")
                    
                    # Also try to save as Excel with better error handling
                    try:
                        output_file = "thomasnet_product_results.xlsx"
                        # Use xlsxwriter engine which is more reliable
                        results_df.to_excel(output_file, index=False, engine='xlsxwriter')
                        print(f"✅ Results also saved to {output_file}")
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
