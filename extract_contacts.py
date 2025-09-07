#!/usr/bin/env python3
"""Contact Information Extractor - Integrates fetch.py functionality to extract emails and phones from company websites"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import time
import os
from urllib.parse import urljoin, urlparse

# Import the fetch functionality
def is_probable_zip(s: str) -> bool:
    """Check if a string looks like a US zip code"""
    return bool(re.fullmatch(r"\d{5}(-\d{4})?", s.strip()))

def extract_from_page(url):
    """Extract emails and phones from a page - improved version based on fetch.py"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        text = soup.get_text(separator=' ')

        # Email and phone regex patterns (same as fetch.py)
        email_regex = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        phone_regex = r"\+?\(?\d{2,4}\)?[\s.-]?\d{3}[\s.-]?\d{4}"

        # From visible text
        emails = set(re.findall(email_regex, text))
        phones = set(re.findall(phone_regex, text))

        # Also from <a href="mailto:..."> and <a href="tel:...">
        for tag in soup.find_all("a", href=True):
            href = tag['href']
            if href.startswith("mailto:"):
                emails.add(href.replace("mailto:", "").strip())
            elif href.startswith("tel:"):
                phones.add(href.replace("tel:", "").strip())

        # Remove any zip code-looking strings from phones
        phones = {p for p in phones if not is_probable_zip(p)}

        # Clean up emails - remove URL encoded characters and duplicates
        cleaned_emails = set()
        for email in emails:
            # Remove URL encoding like %20
            cleaned_email = email.replace('%20', '').replace('%40', '@').strip()
            # Basic validation
            if '@' in cleaned_email and '.' in cleaned_email.split('@')[1]:
                cleaned_emails.add(cleaned_email)
        
        # Clean up phones - remove invalid formats
        cleaned_phones = set()
        for phone in phones:
            # Remove common prefixes and clean up
            cleaned_phone = phone.strip()
            # Remove leading slashes, dots, or other artifacts
            cleaned_phone = re.sub(r'^[\/\\.]+', '', cleaned_phone)
            # Remove phone numbers that are too short or too long
            digits_only = re.sub(r'[^\d]', '', cleaned_phone)
            if 7 <= len(digits_only) <= 15:  # Valid phone number length
                cleaned_phones.add(cleaned_phone)

        return list(cleaned_emails), list(cleaned_phones), soup
    except Exception as e:
        print(f"    ⚠️ Error extracting from {url}: {e}")
        return [], [], None

def get_internal_links(soup, base_url):
    """Get internal links to crawl deeper - adapted from fetch.py"""
    links = set()
    base_netloc = urlparse(base_url).netloc
    for tag in soup.find_all("a", href=True):
        href = urljoin(base_url, tag['href'])
        if urlparse(href).netloc == base_netloc:
            links.add(href)
    return links

def extract_contact_info_from_website(website_url, company_name):
    """Extract contact information from a company website"""
    if not website_url or pd.isna(website_url):
        return [], []
    
    print(f"  🌐 Extracting contacts from: {website_url}")
    
    try:
        # Extract from main page
        emails, phones, soup = extract_from_page(website_url)
        
        # If nothing found, try internal pages (same logic as fetch.py)
        if not emails and not phones and soup:
            internal_links = get_internal_links(soup, website_url)
            print(f"    🔍 No contacts on homepage, checking {min(len(internal_links), 10)} internal pages...")
            
            for sub_url in list(internal_links)[:10]:  # Limit to 10 internal pages like fetch.py
                sub_emails, sub_phones, _ = extract_from_page(sub_url)
                emails.extend(sub_emails)
                phones.extend(sub_phones)
                if sub_emails or sub_phones:
                    print(f"    ✅ Found contacts on: {sub_url}")
                    break  # Stop at first match like fetch.py
        
        # Final cleanup (same as fetch.py)
        emails = list(set(emails))
        phones = list(set(phones))
        
        if emails:
            print(f"    📧 Emails found: {emails}")
        if phones:
            print(f"    📞 Phones found: {phones}")
        
        if not emails and not phones:
            print(f"    ⚠️ No contacts found for {company_name}")
        
        return emails, phones
        
    except Exception as e:
        print(f"    ❌ Error processing {website_url}: {e}")
        return [], []

def add_contact_info_to_excel(input_file="thomasnet_product_results.csv", output_file="thomasnet_with_contacts.csv"):
    """Add contact information to the existing Excel/CSV data"""
    
    print("🔄 Loading company data...")
    
    # Load the existing data
    if input_file.endswith('.xlsx'):
        df = pd.read_excel(input_file)
    else:
        df = pd.read_csv(input_file)
    
    print(f"✅ Loaded {len(df)} companies")
    
    # Add new columns for contact information
    df['emails'] = ''
    df['phone_numbers'] = ''
    df['contact_extraction_status'] = ''
    
    # Process each company
    successful_extractions = 0
    failed_extractions = 0
    
    print(f"\n🚀 Starting contact extraction for {len(df)} companies...")
    print("=" * 60)
    
    for index, row in df.iterrows():
        company_name = row['company_name']
        website_url = row['website']
        
        print(f"\n[{index + 1}/{len(df)}] Processing: {company_name}")
        print("-" * 40)
        
        if not website_url or pd.isna(website_url):
            print(f"  ⚠️ No website URL for {company_name}")
            df.at[index, 'contact_extraction_status'] = 'No Website'
            failed_extractions += 1
            continue
        
        try:
            # Extract contact information
            emails, phones = extract_contact_info_from_website(website_url, company_name)
            
            # Update the dataframe
            df.at[index, 'emails'] = ', '.join(emails) if emails else ''
            df.at[index, 'phone_numbers'] = ', '.join(phones) if phones else ''
            
            if emails or phones:
                df.at[index, 'contact_extraction_status'] = 'Success'
                successful_extractions += 1
                print(f"  ✅ Successfully extracted contacts for {company_name}")
            else:
                df.at[index, 'contact_extraction_status'] = 'No Contacts Found'
                failed_extractions += 1
                print(f"  ⚠️ No contacts found for {company_name}")
            
            # Add delay to be respectful to websites
            time.sleep(2)
            
        except Exception as e:
            print(f"  ❌ Error processing {company_name}: {e}")
            df.at[index, 'contact_extraction_status'] = 'Error'
            failed_extractions += 1
    
    # Save the enhanced data
    print(f"\n💾 Saving enhanced data...")
    
    # Save as CSV
    df.to_csv(output_file, index=False, encoding='utf-8')
    print(f"✅ Enhanced data saved to {output_file}")
    
    # Also save as Excel
    excel_file = output_file.replace('.csv', '.xlsx')
    try:
        df.to_excel(excel_file, index=False, engine='xlsxwriter')
        print(f"✅ Enhanced data also saved to {excel_file}")
    except Exception as e:
        print(f"⚠️ Excel save failed: {e}")
    
    # Print summary
    print(f"\n📊 CONTACT EXTRACTION SUMMARY:")
    print(f"  📋 Total companies processed: {len(df)}")
    print(f"  ✅ Successful extractions: {successful_extractions}")
    print(f"  ❌ Failed extractions: {failed_extractions}")
    print(f"  📧 Companies with emails: {df['emails'].str.len().gt(0).sum()}")
    print(f"  📞 Companies with phones: {df['phone_numbers'].str.len().gt(0).sum()}")
    
    # Show sample of successful extractions
    successful_companies = df[df['contact_extraction_status'] == 'Success']
    if len(successful_companies) > 0:
        print(f"\n🎯 Sample of successful extractions:")
        for i, (_, company) in enumerate(successful_companies.head(3).iterrows()):
            print(f"  {i+1}. {company['company_name']}")
            if company['emails']:
                print(f"     📧 Emails: {company['emails']}")
            if company['phone_numbers']:
                print(f"     📞 Phones: {company['phone_numbers']}")
    
    return df

def main():
    """Main function to run contact extraction"""
    print("🔍 CONTACT INFORMATION EXTRACTOR")
    print("=" * 50)
    print("This script will extract emails and phone numbers from company websites")
    print("and add them to your existing ThomasNet data.")
    print()
    
    # Check if input file exists
    input_file = "thomasnet_product_results.csv"
    if not os.path.exists(input_file):
        print(f"❌ Input file '{input_file}' not found!")
        print("Please make sure you have run the ThomasNet extraction first.")
        return
    
    # Ask for confirmation
    print(f"📁 Input file: {input_file}")
    print(f"📁 Output file: thomasnet_with_contacts.csv")
    print()
    
    confirm = input("🚀 Start contact extraction? (y/n): ").lower().strip()
    if confirm != 'y':
        print("❌ Contact extraction cancelled.")
        return
    
    # Run the extraction
    try:
        enhanced_df = add_contact_info_to_excel(input_file)
        print(f"\n🎉 Contact extraction completed successfully!")
        print(f"📄 Check 'thomasnet_with_contacts.csv' for the enhanced data.")
        
    except KeyboardInterrupt:
        print(f"\n⚠️ Contact extraction interrupted by user.")
    except Exception as e:
        print(f"\n❌ Contact extraction failed: {e}")

if __name__ == "__main__":
    main()
