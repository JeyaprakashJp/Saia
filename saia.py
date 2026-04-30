from playwright.sync_api import sync_playwright, TimeoutError
import random
import time,re , json
from audio import audio_file_to_text
import os,re,pyautogui,socket,platform,subprocess


def random_sleep(min,max):
    time.sleep(random.uniform(min,max))

def human_delay(min=0.5, max=2.0):
    time.sleep(random.uniform(min, max))


def human_type(locator, text):
    for char in text:
        locator.type(char, delay=random.randint(50, 150))
    human_delay(0.5, 1.5)

special_keys = {
    " ": "space",
    "\n": "return",
    "\t": "tab"
}

def human_type_(text):
    for ch in text:
        if ch in special_keys:
            pyautogui.press(special_keys[ch])
        else:
            pyautogui.typewrite(ch, interval=random.uniform(0.08, 0.18))

        time.sleep(random.uniform(0.08, 0.18))


def human_mouse_move(page):
    x = random.randint(100, 800)
    y = random.randint(100, 600)
    page.mouse.move(x, y, steps=random.randint(10, 30))

def click_image(img):
    boxes = list(pyautogui.locateAllOnScreen(img, confidence=0.8))

    if not boxes:
        print("Not found")
        return

    box = boxes[0]

    x, y = pyautogui.center(box)

    pyautogui.moveTo(x, y, duration=random.uniform(0.2, 0.5))
    time.sleep(0.3)
    pyautogui.click(x, y)
    return x,y

def handle_captcha(page):
    try:
        print(" Checking for CAPTCHA...")
        page.wait_for_timeout(3000)

        anchor_frame = None

        # Step 1: Find checkbox frame
        for frame in page.frames:
            if "api2/anchor" in frame.url:
                checkbox = frame.locator("#recaptcha-anchor")
                if checkbox.is_visible():
                    anchor_frame = frame
                    break

        if not anchor_frame:
            print(" No CAPTCHA detected")
            return

        print("CAPTCHA detected")

        checkbox = anchor_frame.locator("#recaptcha-anchor")
        checkbox.scroll_into_view_if_needed()

        human_delay(0.5, 1.5)

        # Click checkbox like human
        box = checkbox.bounding_box()
        if box:
            page.mouse.move(
                box["x"] + box["width"] / 2,
                box["y"] + box["height"] / 2,
                steps=30
            )
            human_delay(0.5, 1)

        page.mouse.down()
        human_delay(0.05, 0.2)
        page.mouse.up()

        human_delay(3, 5)

        checked = checkbox.get_attribute("aria-checked")
        if checked == "true":
            print("CAPTCHA auto-solved")
            return

        print(" Challenge appeared → switching to audio")

        challenge_frame = None
        for frame in page.frames:
            if "api2/bframe" in frame.url:
                try:
                    audio_btn = frame.locator("#recaptcha-audio-button")
                    if audio_btn.is_visible():
                        challenge_frame = frame
                        break
                except:
                    continue

        if not challenge_frame:
            print(" Challenge frame not found")
            page.pause()
            return

        audio_btn = challenge_frame.locator("#recaptcha-audio-button")

        audio_btn.scroll_into_view_if_needed()
        human_delay(1, 2)

        box = audio_btn.bounding_box()
        if box:
            page.mouse.move(
                box["x"] + box["width"] / 2,
                box["y"] + box["height"] / 2,
                steps=25
            )
            human_delay(0.5, 1)

        page.mouse.click(
            box["x"] + box["width"] / 2,
            box["y"] + box["height"] / 2
        )

        print(" Audio CAPTCHA clicked")

        audio = challenge_frame.locator("#audio-source")
        audio.wait_for(state="attached", timeout=10000)

        audio_src = audio.get_attribute("src")
        print(" Audio URL:", audio_src)
        if audio_src:
            print(" Audio CAPTCHA URL found:")
            print(audio_src)
            response = page.context.request.get(audio_src)
            if response.status != 200:
                raise Exception(f"Audio fetch failed: {response.status}")

            audio_bytes = response.body()
            with open("captcha.mp3", "wb") as f:
                f.write(audio_bytes)
            numbers_string = audio_file_to_text("captcha.mp3")
            print(numbers_string)
    
            random_sleep(2,3)
                        
            audio_input = challenge_frame.locator("#audio-response")
            audio_input.click()
            random_sleep(2,3)
            human_type_(numbers_string)
            
            time.sleep(random.uniform(2,3))

            btn = challenge_frame.locator("#recaptcha-verify-button")
            btn.wait_for(state="visible", timeout=10000)
            btn.click()
            random_sleep(5,7)

            return audio_src
        else:
            print(" Audio src not found")
            return None

        page.pause()

    except Exception as e:
        print(f" CAPTCHA error: {e}")


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=50, args=["--start-maximized"])

        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
            viewport=None
        )

        page = context.new_page()
        client = page.context.new_cdp_session(page)

        max_retries = 3
        attempt = 0

        while attempt < max_retries:
            try:
                print(f"Attempt {attempt + 1}...")

                page.goto("https://www.saia.com/track", timeout=60000)
                window_id = client.send("Browser.getWindowForTarget")["windowId"]
                client.send("Browser.setWindowBounds", {
                    "windowId": window_id,
                    "bounds": {"windowState": "fullscreen"}
                })

                human_delay(2, 4)
                human_mouse_move(page)

                # --- Fill form ---
                dropdown = page.get_by_label("Search By")
                dropdown.click()
                human_delay()
                dropdown.select_option("Purchase Order Number")

                human_delay()

                po_box = page.get_by_role("textbox", name="Enter Purchase Order Number*")
                po_box.click()
                human_type(po_box, "P11182")

                human_delay(1, 2)

                zip_box = page.get_by_role("textbox", name="Enter Origin or Destination")
                zip_box.click()
                human_type(zip_box, "68117")

                human_delay(2, 4)

                # --- CAPTCHA ---
                handle_captcha(page)

                # --- Submit ---
                try:
                    button = page.get_by_role("button", name="Track your shipment now")
                    button.hover()
                    human_delay(0.5, 1.5)
                    button.click()
                except:
                    print(" Button click failed")

                # --- Waiting for results ---
                try:
                    page.wait_for_selector("table", timeout=15000)
                except TimeoutError:
                    raise Exception("Tracking results did not load")

                headers = ["Pro Number", "Status", "Pickup Date", "Estimated Delivery Date", "Date Delivered", "Delivery Window", "Consignee", "Receive Notifications"]

                rows = page.locator("table tbody tr")
                results = []

                for i in range(rows.count()):
                    cols = rows.nth(i).locator("td")
                    values = [cols.nth(j).inner_text().strip() for j in range(cols.count())]
                    if values:
                        results.append(dict(zip(headers, values)))

                with open("results.json", "w") as f:
                    json.dump(results, f, indent=4)
                print(results)
                break 

            except Exception as e:
                print(f" Attempt {attempt + 1} failed: {e}")
                attempt += 1
                if attempt < max_retries:
                    print(f"Retrying in 5 seconds...")
                    time.sleep(5)
                else:
                    print("All attempts failed")

        random_sleep(9.8, 11.3)
        browser.close()

run()
