import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse

# Input: list of websites
websites = [
    "https://www.ktr.com/us",
    "https://www.wojanis.com/"
    # Add more URLs here
]

# Regex patterns
email_regex = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
phone_regex = r"\+?\(?\d{2,4}\)?[\s.-]?\d{3}[\s.-]?\d{4}"

headers = {
    "User-Agent": "Mozilla/5.0"
}

# Helper: Check if a string looks like a US zip code
def is_probable_zip(s: str) -> bool:
    return bool(re.fullmatch(r"\d{5}(-\d{4})?", s.strip()))

# Extract emails and phones from a page
def extract_from_page(url):
    try:
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        text = soup.get_text(separator=' ')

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

        return list(emails), list(phones), soup
    except Exception as e:
        return [], [], None

# Get internal links to crawl deeper
def get_internal_links(soup, base_url):
    links = set()
    base_netloc = urlparse(base_url).netloc
    for tag in soup.find_all("a", href=True):
        href = urljoin(base_url, tag['href'])
        if urlparse(href).netloc == base_netloc:
            links.add(href)
    return links

# MAIN
for idx, site in enumerate(websites, start=1):
    print(f"\n[{idx}] Scanning: {site}")
    emails, phones, soup = extract_from_page(site)

    # If nothing found, crawl internal pages
    if not emails and not phones and soup:
        subpages = get_internal_links(soup, site)
        print(f"   🔁 No contacts found on homepage. Scanning {len(subpages)} subpages...")
        for sub_url in list(subpages)[:10]:  # Limit to 10 subpages
            sub_emails, sub_phones, _ = extract_from_page(sub_url)
            emails.extend(sub_emails)
            phones.extend(sub_phones)
            if sub_emails or sub_phones:
                break  # Stop at first match

    # Final cleanup
    emails = list(set(emails))
    phones = list(set(phones))

    print(f"   📧 Emails: {emails if emails else 'None found'}")
    print(f"   📞 Phones: {phones if phones else 'None found'}")
