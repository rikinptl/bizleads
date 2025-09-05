# ThomasNet Login Automation

This repository contains multiple approaches to automate ThomasNet login while handling CAPTCHA challenges.

## Files Overview

### 1. `thomas_sb_simple.py` - SeleniumBase with Undetected Chrome (RECOMMENDED)
- Uses SeleniumBase with undetected Chrome for maximum stealth
- Automatic CAPTCHA detection and solving
- Based on proven Cloudflare bypass pattern
- **Best for: Most effective CAPTCHA bypass**

### 2. `thomas_seleniumbase.py` - Full SeleniumBase Implementation
- Comprehensive SeleniumBase implementation
- Multiple fallback strategies
- Detailed error handling and reporting
- **Best for: Production use with detailed logging**

### 3. `thomas.py` - Enhanced Manual CAPTCHA Handling
- Uses undetected-chromedriver for better anti-detection
- Multiple CAPTCHA bypass strategies
- Fallback to manual intervention
- **Best for: Users who want automated attempts with manual fallback**

### 4. `thomas_2captcha.py` - Automated CAPTCHA Solving
- Uses 2captcha.com service for automatic CAPTCHA solving
- Requires API key from 2captcha.com
- Most reliable but costs money (~$0.003 per CAPTCHA)
- **Best for: Production use with budget for CAPTCHA solving**

### 5. `thomas_simple.py` - Simple Manual CAPTCHA Handling
- Better CAPTCHA detection and reporting
- Clear instructions for manual solving
- Most user-friendly approach
- **Best for: Beginners or when you prefer manual CAPTCHA solving**

## Setup Instructions

### Prerequisites
```bash
pip install seleniumbase selenium undetected-chromedriver requests
```

### For 2captcha approach:
1. Sign up at https://2captcha.com/
2. Get your API key
3. Replace `YOUR_2CAPTCHA_API_KEY` in `thomas_2captcha.py`

## Usage

### Option 1: SeleniumBase Simple (RECOMMENDED)
```bash
python thomas_sb_simple.py
```

### Option 2: SeleniumBase Full
```bash
python thomas_seleniumbase.py
```

### Option 3: Enhanced Manual
```bash
python thomas.py
```

### Option 4: Automated with 2captcha
```bash
python thomas_2captcha.py
```

### Option 5: Simple Manual
```bash
python thomas_simple.py
```

## CAPTCHA Bypass Strategies

### 1. Anti-Detection Measures
- Undetected Chrome driver
- Random user agents
- WebDriver property removal
- Disabled automation flags

### 2. Multiple CAPTCHA Detection Methods
- reCAPTCHA iframe detection
- Site key extraction
- Audio challenge detection
- Manual intervention fallback

### 3. Human-like Behavior
- Random delays between actions
- Character-by-character typing
- Natural mouse movements
- Realistic timing patterns

## Troubleshooting

### Common Issues:

1. **"CAPTCHA interaction failed"**
   - Try the simple version (`thomas_simple.py`)
   - Use manual intervention when prompted

2. **"Could not find login button"**
   - The site structure may have changed
   - Check the console output for available buttons

3. **"Failed to create undetected driver"**
   - Falls back to regular Chrome driver
   - May be less effective against detection

### Tips for Success:

1. **Use the simple version first** - It provides the best feedback
2. **Solve CAPTCHA manually** when prompted - This is often the most reliable method
3. **Check browser console** for any error messages
4. **Try different times** - CAPTCHA difficulty may vary

## Cost Considerations

- **Manual solving**: Free but requires human intervention
- **2captcha service**: ~$0.003 per CAPTCHA (very affordable for occasional use)
- **Other services**: Various pricing models available

## Legal and Ethical Notes

- Only use automation for legitimate purposes
- Respect website terms of service
- Consider rate limiting to avoid overwhelming servers
- Use responsibly and ethically

## Support

If you encounter issues:
1. Check the console output for error messages
2. Try the simple version first
3. Ensure all dependencies are installed
4. Verify your Chrome browser version is compatible
