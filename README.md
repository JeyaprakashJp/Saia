# SAIA Tracking Automation

Automated tracking script for Saia Logistics using Playwright and speech recognition to handle reCAPTCHA.

## How It Works

### Workflow Overview

1. **Browser Launch**
   - Launches Chromium browser in non-headless mode with slow_mo=50 for human-like interaction
   - Sets up custom user agent and fullscreen window

2. **Form Navigation & Input**
   - Navigates to `https://www.saia.com/track`
   - Selects "Purchase Order Number" from dropdown
   - Types PO number (e.g., "**P11182**") with human-like delays
   - Enters ZIP code (e.g., "**68117**")

3. **reCAPTCHA Handling**
   - Detects reCAPTCHA checkbox frame
   - Attempts to click checkbox (may auto-solve if score is high)
   - If challenge appears, switches to audio challenge mode
   - Downloads audio CAPTCHA from `api2/bframe`
   - Extracts audio file as `captcha.mp3`
   - Converts MP3 to WAV using pydub
   - Uses Google Speech Recognition to convert audio to text
   - Submits audio response

4. **Form Submission & Results**
   - Clicks "Track your shipment now" button
   - Waits for results table to load
   - Extracts tracking data: Pro Number, Status, Pickup Date, Estimated Delivery Date, Date Delivered, Delivery Window, Consignee, Receive Notifications
   - Saves results to `results.json`

### Key Functions

| Function | Description |
|----------|-------------|
| `random_sleep(min, max)` | Random sleep for natural delays |
| `human_delay(min, max)` | Human-like delay between actions |
| `human_type(locator, text)` | Type text with random delays per character |
| `human_type_(text)` | Type using pyautogui with special key handling |
| `human_mouse_move(page)` | Random mouse movement to simulate human behavior |
| `click_image(img)` | Click image on screen using pyautogui |
| `handle_captcha(page)` | Main CAPTCHA handling routine |
| `run()` | Main execution function |

---

## Installation

### 1. Install Python Dependencies

```bash
pip install playwright pyautogui speech_recognition pydub
```

### 2. Install Playwright Browsers

```bash
playwright install chromium
```

### 3. Install System Dependencies

**Windows:**
- Install FFmpeg for audio conversion (required by pydub)
- Download from: https://ffmpeg.org/download.html
- Add FFmpeg to system PATH

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install ffmpeg
```

### 4. Install pyautogui Dependencies

**Windows:** Usually works out of the box with PyAutoGUI

**macOS:**
```bash
pip install pyobjc-core pyobjc
```

**Linux:**
```bash
sudo apt-get install python3-tk python3-scm
```

---

## How to Run

### Basic Usage

```bash
python saia.py
```
**This will run the script completely**

The script will:
1. Open a browser window
2. Navigate to Saia tracking page
3. Fill in the form with hardcoded values (PO: P11182, ZIP: 68117)
4. Handle any CAPTCHA that appears
5. Save results to `results.json`

### Customizing the Tracking Data

To change the PO number or ZIP code, edit these lines in `saia.py`:

```python
# Change PO number
po_box = page.get_by_role("textbox", name="Enter Purchase Order Number*")
po_box.click()
human_type(po_box, "YOUR_PO_NUMBER")  # Change this

# Change ZIP code
zip_box = page.get_by_role("textbox", name="Enter Origin or Destination")
zip_box.click()
human_type(zip_box, "YOUR_ZIP_CODE")  # Change this
```

---

## Issues & Troubleshooting

### 1. reCAPTCHA "Try Again" Error

**Problem:** The CAPTCHA shows "Try again" message after solving.

**Cause:** Too many network requests from the same IP address, triggering reCAPTCHA's bot detection.

**Solution:**
- The script includes retry logic; simply run it again
- Add retry delays between runs
- Consider using a VPN or proxy to change IP address
- Use residential proxies for better success rates
- Changing the network resolves the issue mostly 
- **Adding a PROXY will resolve most of these issues and make the script more reliable (currently its running without a proxy)**
---

### 2. CAPTCHA Auto-Solves (Good Case!)

**Problem:** Sometimes the CAPTCHA is automatically solved without needing audio challenge.

**This is ideal!** The script will:
1. Detect the checkbox
2. Click it
3. Check if `aria-checked` is "true"
4. If successful, continue without audio challenge

This happens when the browser has a good reputation score.

---

### 3. Audio Recognition Fails

**Problem:** "Could not understand audio" or "API error"

**Solutions:**
- Ensure FFmpeg is properly installed and in PATH
- Check audio quality - clearer audio = better recognition
- The audio might have background noise; manual intervention may be needed
- Try running again - network issues can be temporary

---

### 4. Browser Not Opening

**Problem:** Browser doesn't launch or crashes

**Solutions:**
```bash
# Reinstall Playwright browsers
playwright install --force chromium

# Or install all browsers
playwright install
```

---

### 5. pyautogui Issues

**Problem:** `pyautogui` functions fail

**Solutions:**
- On macOS: Go to System Preferences > Security & Privacy > Accessibility > allow Python
- On Linux: Ensure tkinter is installed (`sudo apt-get install python3-tk`)

---

### 6. Network Timeout

**Problem:** Page load timeout or network errors

**Solutions:**
- Check internet connection
- Increase timeout values in the script
- The default pagegoto timeout is 60000ms (60 seconds)

---

## Output

### results.json

The script saves tracking results in JSON format:

```json
[
    {
        "Pro Number": "123456789",
        "Status": "In Transit",
        "Pickup Date": "01/15/2024",
        "Estimated Delivery Date": "01/18/2024",
        "Date Delivered": "",
        "Delivery Window": "9AM - 5PM",
        "Consignee": "Company Name",
        "Receive Notifications": "Yes"
    }
]
```

---

## File Structure

```
Saia/
├── saia.py           # Main tracking script
├── audio.py          # Audio to text conversion
├── audio.mp3         # Downloaded CAPTCHA audio (temporary)
├── results.json     # Output results
├── input_box.png    # Reference image for input box (if needed)
└── README.md        # This file
```

---

