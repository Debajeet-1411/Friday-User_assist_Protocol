import os
import asyncio
import urllib.parse as _u
import requests as _r
import webbrowser as _wb
import csv
import re
import socket
import datetime as _dt
from pathlib import Path
from typing import List, Optional
import requests
import winreg
import json
import datetime
from datetime import datetime, timedelta
import platform
import subprocess
import random
import logging
import time
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import pyautogui
import pygetwindow as gw
import pythoncom
import win32com.client

from fpdf import FPDF
from tqdm import tqdm
from plyer import notification
import pytz

from livekit.agents import function_tool
from dotenv import load_dotenv

from brain import (
    KNOWN_SITES,
    COMMON_CITIES,
    IMP_CMD,
    WINDOWS_SETTINGS_URIS,
)
from automation import REGISTERED_AUTOMATION_TOOLS
from mob_automation import REGISTERED_MOB_AUTOMATION_TOOLS

load_dotenv()

# ────────────── PATHS / CONSTANTS ──────────────
HEADERS = {"User-Agent": "FridayAssistant/1.0"}
DOWNLOAD_PATH = Path.home() / "Downloads"
DOWNLOAD_PATH.mkdir(parents=True, exist_ok=True)
REMINDER_FILE = Path("D:/FRIDAY/.reminders.json")

# ────────────── HELPERS ──────────────
def _safe_filename(base: str, ext: str) -> str:
    safe = re.sub(r'[^a-zA-Z0-9_-]', '_', base.strip())[:40]
    timestamp = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{safe}_{timestamp}.{ext}"

def _write_pdf(lines: List[str], filepath: Path) -> str:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for line in lines:
        pdf.multi_cell(0, 10, line)
    pdf.output(str(filepath))
    return f"PDF file saved → {filepath}"


# ────────────── Weather ──────────────
def _sync_get_weather(city: str) -> str:
    url = f"https://wttr.in/{_u.quote(city)}?format=j1"
    resp = _r.get(url, timeout=6, headers={"User-Agent": "FridayAssistant/1.0"})
    if not resp.ok:
        raise Exception(f"Weather API error {resp.status_code}")
    data = resp.json()
    current = data.get("current_condition", [{}])[0]
    temp_c = current.get("temp_C", "?")
    desc = current.get("weatherDesc", [{}])[0].get("value", "unknown")
    wind = current.get("windspeedKmph", "?")
    humidity = current.get("humidity", "?")
    return (f"{city.title()}: {temp_c}°C, {desc.lower()}, "
            f"wind {wind} km/h, humidity {humidity}%")

@function_tool(name="get_weather")
async def get_weather(city: str) -> str:
    """Get the current weather for a given city."""
    try:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _sync_get_weather, city)
    except Exception as e:
        return f"Unable to fetch weather for {city}: {e}"


# ────────────── Local Time ──────────────
def _sync_get_local_time(place: str = "") -> str:
    try:
        now = _dt.datetime.now()
        if not place.strip():
            return f"Your current system time is {now.strftime('%Y-%m-%d %H:%M:%S')}."
        place_clean = place.strip().lower()
        if place_clean in COMMON_CITIES:
            tz_name = COMMON_CITIES[place_clean]
        else:
            matches = [z for z in pytz.all_timezones if place_clean in z.lower()]
            if not matches:
                return f"Sorry, no timezone found for '{place}'. Try a known city."
            tz_name = matches[0]
        tz = pytz.timezone(tz_name)
        now_tz = _dt.datetime.now(tz)
        return f"Time in {tz_name} is {now_tz.strftime('%Y-%m-%d %H:%M:%S')}."
    except Exception as e:
        return f"Time lookup failed for '{place}': {e}"

@function_tool(name="get_local_time")
async def get_local_time(place: str = "") -> str:
    """Get the current local time for a city or timezone."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_get_local_time, place)


# ────────────── Create File ──────────────
def _create_file(content: str, filetype: str = "txt", title: str = "file") -> str:
    try:
        filename = _safe_filename(title, filetype)
        path = DOWNLOAD_PATH / filename
        if filetype == "pdf":
            return _write_pdf(content.splitlines(), path)
        elif filetype == "txt":
            path.write_text(content, encoding="utf-8")
        elif filetype == "csv":
            with open(path, "w", newline='', encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerows([line.split(",") for line in content.splitlines()])
        else:
            return f"Unsupported file type: {filetype}"
        return f"{filetype.upper()} file saved → {path}"
    except Exception as e:
        return f"Failed to create file: {e}"

@function_tool(name="create_file")
async def create_file(content: str, filetype: str = "txt", title: str = "file") -> str:
    """Create a file (txt, pdf, or csv) and save it to Downloads."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _create_file, content, filetype, title)


# ────────────── Web Search ──────────────
from bs4 import BeautifulSoup

def _sync_search_web(query: str) -> str:
    headers = {"User-Agent": "FridayAssistant/1.0"}
    snippets = []

    try:
        resp = _r.get("https://api.duckduckgo.com/", params={
            "q": query, "format": "json", "no_redirect": 1, "no_html": 1
        }, headers=headers, timeout=6)
        data = resp.json()
        for key in ("AbstractText", "Answer", "Definition"):
            if data.get(key):
                snippets.append(data[key])
        for topic in data.get("RelatedTopics", []):
            if isinstance(topic, dict) and topic.get("Text"):
                snippets.append(topic["Text"])
    except:
        pass

    try:
        resp = _r.get("https://duckduckgo.com/html/", params={"q": query}, headers=headers, timeout=6)
        soup = BeautifulSoup(resp.text, "html.parser")
        snippets += [s.get_text(" ", strip=True) for s in soup.select(".result__snippet")[:5]]
    except:
        pass

    try:
        resp = _r.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{_u.quote(query)}", headers=headers, timeout=6)
        data = resp.json()
        if "extract" in data:
            snippets.append(data["extract"])
    except:
        pass

    if not snippets:
        return "Sorry, I couldn't find a good answer."

    return "\n\n".join(f"- {s}" for s in snippets if s.strip())

@function_tool(name="search_web")
async def search_web(query: str) -> str:
    """Search the web using DuckDuckGo and Wikipedia."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_search_web, query)


# ────────────── Open Website ──────────────
def _sync_open_website(query: str) -> str:
    name = query.lower().replace("open the website", "").replace("open website", "").replace("open", "").strip()

    for key, url in KNOWN_SITES.items():
        if key in name:
            _wb.open_new_tab(url)
            return f"Opening {url}"

    if "." in name and not name.startswith("http"):
        try:
            socket.gethostbyname(name)
            _wb.open_new_tab(f"https://{name}")
            return f"Opening https://{name}"
        except:
            pass

    fallback = f"https://www.google.com/search?q={_u.quote(name)}"
    _wb.open_new_tab(fallback)
    return f"Couldn't resolve '{name}', searching Google…"

@function_tool(name="open_website")
async def open_website(query: str) -> str:
    """Open a website by name or URL in the browser."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_open_website, query)


# ────────────── Play Music ──────────────
def _sync_play_music(query: str) -> str:
    music_dir = str(Path.home() / "Music")
    found_file = None
    for root, dirs, files in os.walk(music_dir):
        for f in files:
            if query.lower() in f.lower() and f.endswith(('.mp3', '.wav')):
                found_file = os.path.join(root, f)
                break
        if found_file:
            break
    if found_file:
        os.startfile(found_file)
        return f"Playing '{query}' from local music."
    else:
        spotify_url = f"https://open.spotify.com/search/{_u.quote(query)}"
        _wb.open_new_tab(spotify_url)
        return f"Couldn't find locally. Searching on Spotify."

@function_tool(name="play_music")
async def play_music(query: str) -> str:
    """Play music from local files or open Spotify search."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_play_music, query)


# ────────────── YouTube Search ──────────────
def _sync_search_youtube(query: str) -> str:
    search_url = f"https://www.youtube.com/results?search_query={_u.quote(query)}"
    try:
        resp = _r.get(search_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=6).text
        start = resp.find("/watch?v=")
        if start != -1:
            end = resp.find("\"", start)
            video_url = "https://www.youtube.com" + resp[start:end]
            _wb.open_new_tab(video_url)
            return f"Opening YouTube video for '{query}'..."
        return "No video found."
    except Exception as e:
        return f"YouTube search failed: {e}"

@function_tool(name="search_youtube")
async def search_youtube(query: str) -> str:
    """Search YouTube and open the top result."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_search_youtube, query)


# ────────────── Open App ──────────────
known_apps = {
    "notepad": "notepad",
    "calculator": "calc",
    "explorer": "explorer",
    "vscode": r"C:\Users\ninja\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
}

known_app_directory = r"D:\APPSSHRT DIR"

@function_tool(name="open_app")
async def open_app(app_name: str) -> str:
    """Open an application by name."""
    try:
        app_name_lower = app_name.lower()

        for name, path in known_apps.items():
            if name in app_name_lower:
                subprocess.Popen(path, shell=True)
                return f"[✅] Launched {name.title()} from known list."

        for root, dirs, files in os.walk(known_app_directory):
            for file in files:
                if file.lower().endswith(".lnk") and app_name_lower in file.lower():
                    app_path = os.path.join(root, file)
                    os.startfile(app_path)
                    return f"[✅] Opened {file} from known app directory."

        pyautogui.press('win')
        pyautogui.write(app_name)
        pyautogui.press('enter')
        return f"[🧪] Tried launching {app_name} via start menu search."

    except Exception as e:
        return f"[❌] Failed to open {app_name}: {e}"


# ────────────── Close App ──────────────
@function_tool(name="close_app")
async def close_app(app_name: str) -> str:
    """Close an application by name."""
    try:
        if platform.system() != "Windows":
            return "[❌] This tool only works on Windows."

        app_name = app_name.strip().lower()

        windows = pyautogui.getWindowsWithTitle(app_name)
        if windows:
            for win in windows:
                if win.isActive == False:
                    win.activate()
                    time.sleep(0.5)
                pyautogui.hotkey('alt', 'f4')
                return f"[✅] Closed '{win.title}' using pyautogui."

        all_windows = gw.getWindowsWithTitle(app_name)
        if all_windows:
            win = all_windows[0]
            if not win.isActive:
                win.activate()
                time.sleep(0.5)
            pyautogui.hotkey('alt', 'f4')
            return f"[✅] Closed '{win.title}' using pygetwindow fallback."

        pyautogui.hotkey('alt', 'tab')
        time.sleep(1)
        pyautogui.hotkey('alt', 'f4')
        return f"[⚠️] Used blind fallback method (Alt+Tab + Alt+F4)."

    except Exception as e:
        return f"[❌] Failed to close '{app_name}': {e}"


# ────────────── Image Generation ──────────────
async def background_generate_image(prompt: str):
    try:
        cleaned_prompt = prompt.strip()
        if not cleaned_prompt:
            return

        print(f"[🧠] Starting image generation for: {cleaned_prompt}")

        url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(cleaned_prompt)}"
        try:
            response = requests.get(url, timeout=60)
        except requests.exceptions.ReadTimeout:
            print("[❌] Pollinations timed out.")
            return
        except requests.exceptions.ConnectionError:
            print("[❌] Could not connect to Pollinations.")
            return

        if response.status_code != 200 or not response.content:
            print(f"[❌] Pollinations failed: HTTP {response.status_code}")
            return

        safe_prompt = re.sub(r'[^a-zA-Z0-9_\- ]', '', cleaned_prompt.lower())
        safe_prompt = "_".join(safe_prompt.split()[:5])
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{safe_prompt}_{timestamp}_{random.randint(1000,9999)}.jpeg"
        filepath = Path.home() / "Downloads" / filename

        with open(filepath, "wb") as f:
            f.write(response.content)

        try:
            os.startfile(filepath)
        except Exception as open_err:
            print(f"[⚠️] Couldn't auto-open image: {open_err}")

        notification.notify(
            title="Image Ready!",
            message=f"Your image for '{prompt}' has been saved.",
            timeout=10
        )
        print(f"[✅] Image generated and saved: {filepath}")

    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"[❌] Image generation failed: {e}")

@function_tool(name="image_genrt")
async def start_generate_image(prompt: str) -> str:
    """Generate an image using AI and save it to Downloads."""
    try:
        asyncio.create_task(background_generate_image(prompt))
        return "[🖼️] I've started generating your image. It might take a little while. Feel free to ask me something else!"
    except Exception as e:
        return f"[❌] Failed to start image generation: {e}"


# ────────────── Mouse / Keyboard Tools ──────────────
@function_tool(name="cursor_cordinate", description="Gets the coordinates of the cursor's position.")
async def cursor_cordinate(x: int, y: int) -> str:
    pos = pyautogui.position()
    screen_width, screen_height = pyautogui.size()
    return f"Cursor at ({pos.x}, {pos.y}). Screen size: {screen_width}x{screen_height}."


@function_tool(name="move_mouse",
               description="Moves the mouse to a screen position using coordinates, position names, or percentages.")
async def move_mouse(
    x: int = None,
    y: int = None,
    position: str = "",
    x_percent: float = None,
    y_percent: float = None
) -> str:
    """Move the mouse to a specific screen location."""
    try:
        screen_width, screen_height = pyautogui.size()
        if position:
            pos = position.lower().strip()
            match pos:
                case "top left" | "left top":     x, y = 0, 0
                case "top center" | "top middle":  x, y = screen_width // 2, 0
                case "top right" | "right top":    x, y = screen_width - 1, 0
                case "middle left" | "center left": x, y = 0, screen_height // 2
                case "center" | "middle":           x, y = screen_width // 2, screen_height // 2
                case "middle right" | "center right": x, y = screen_width - 1, screen_height // 2
                case "bottom left" | "left bottom":  x, y = 0, screen_height - 1
                case "bottom center" | "bottom middle": x, y = screen_width // 2, screen_height - 1
                case "bottom right" | "right bottom": x, y = screen_width - 1, screen_height - 1
                case _: return f"[❌] Unrecognized position: '{position}'"
        elif x_percent is not None and y_percent is not None:
            if not (0 <= x_percent <= 100 and 0 <= y_percent <= 100):
                return "[❌] Percentages must be between 0 and 100."
            x = int(screen_width * x_percent / 100)
            y = int(screen_height * y_percent / 100)
        elif x is not None and y is not None:
            if not (0 <= x <= screen_width and 0 <= y <= screen_height):
                return f"[❌] Coordinates ({x}, {y}) are outside screen bounds."
        else:
            return "[❌] Please specify either (x, y), a 'position', or (x_percent, y_percent)."

        pyautogui.moveTo(x, y, duration=0.3)
        return f"[🖱️] Mouse moved to ({x}, {y})."
    except Exception as e:
        return f"[❌] Error moving mouse: {e}"


@function_tool(name="click_mouse", description="Click the mouse at current position. Supports left, right, or middle.")
async def click_mouse(button: str = "left") -> str:
    """Click the mouse at current position."""
    try:
        button = button.lower().strip()
        if button not in ("left", "right", "middle"):
            return "[❌] Invalid button. Use 'left', 'right', or 'middle'."
        pyautogui.click(button=button)
        return f"[🖱️] {button.capitalize()} click performed at current cursor position."
    except Exception as e:
        return f"[❌] Failed to click: {e}"


@function_tool(name="type_text", description="Types the given text at the current cursor position.")
async def type_text(text: str) -> str:
    """Types a given string using keyboard simulation."""
    try:
        if not text.strip():
            return "[❌] Empty text. Please provide something to type."
        pyautogui.write(text, interval=0.04)
        return f"[⌨️] Typed text: {text}"
    except Exception as e:
        return f"[❌] Failed to type text: {e}"


@function_tool(name="press_keys", description="Press a key combo directly or by using a named OS command.")
async def press_keys(keys: str) -> str:
    """Press a key combination, e.g. press_keys('ctrl+c') or press_keys('copy')."""
    try:
        keys = keys.strip().lower()
        if keys in IMP_CMD:
            keys = IMP_CMD[keys]
        combo = [k.strip() for k in keys.split("+") if k.strip()]
        if not combo:
            return "[❌] No valid keys provided."
        pyautogui.hotkey(*combo)
        return f"[⌨️] Pressed keys: {' + '.join(combo).upper()}"
    except Exception as e:
        return f"[❌] Failed to press keys: {e}"


@function_tool(name="scroll_mouse", description="Scrolls the screen vertically in a specified direction.")
async def scroll_mouse(
    direction: str = "down",
    units: int = 3,
    repetitions: int = 1,
    x: int = None,
    y: int = None
) -> str:
    """Scroll the screen up or down."""
    try:
        direction = direction.lower().strip()
        if direction not in ("up", "down"):
            return "[❌] Invalid direction. Use 'up' or 'down'."
        scroll_value = units * 120
        scroll_value = -abs(scroll_value) if direction == "down" else abs(scroll_value)
        if x is not None and y is not None:
            screen_width, screen_height = pyautogui.size()
            if not (0 <= x <= screen_width and 0 <= y <= screen_height):
                return f"[❌] Coordinates ({x}, {y}) are outside screen bounds."
            pyautogui.moveTo(x, y, duration=0.2)
        for _ in range(repetitions):
            pyautogui.scroll(scroll_value)
            await asyncio.sleep(0.1)
        return f"[🖱️] Scrolled {direction} {units * repetitions} unit(s)."
    except Exception as e:
        return f"[❌] Failed to scroll: {e}"


@function_tool(name="manage_window_state", description="Manage window state: maximize, minimize, or restore.")
async def manage_window_state(action: str, window_hint: str = "") -> str:
    """Maximize, minimize, or restore a window by name."""
    try:
        action = action.lower().strip()
        if action not in ("maximize", "minimize", "restore"):
            return "[❌] Invalid action. Use 'maximize', 'minimize', or 'restore'."
        all_windows = gw.getAllWindows()
        visible_windows = [w for w in all_windows if w.title and not w.title.isspace()]
        matching = [w for w in visible_windows if window_hint.lower() in w.title.lower()] if window_hint else visible_windows
        if not matching:
            return f"[❌] No window found matching '{window_hint}'."
        if len(matching) > 1:
            choices = "\n".join(f"- {w.title}" for w in matching[:5])
            return f"[🤔] Multiple windows match:\n{choices}\nPlease be more specific."
        window = matching[0]
        if not window.isActive:
            window.activate()
            time.sleep(0.5)
        if action == "maximize":
            if window.isMaximized:
                return f"[ℹ️] '{window.title}' is already maximized."
            window.maximize()
            return f"[🪟] Maximized: {window.title}"
        elif action == "minimize":
            if window.isMinimized:
                return f"[ℹ️] '{window.title}' is already minimized."
            window.minimize()
            return f"[🪟] Minimized: {window.title}"
        elif action == "restore":
            if not window.isMaximized and not window.isMinimized:
                return f"[ℹ️] '{window.title}' is already in normal state."
            window.restore()
            return f"[🪟] Restored: {window.title}"
    except Exception as e:
        return f"[❌] Failed to manage window: {e}"


@function_tool(name="open_settings_page", description="Opens a specific Windows Settings page like 'display', 'bluetooth', etc.")
async def open_settings_page(page: str) -> str:
    """Open a specific Windows Settings page."""
    try:
        page_key = page.strip().lower()
        uri = WINDOWS_SETTINGS_URIS.get(page_key)
        if not uri:
            matches = [k for k in WINDOWS_SETTINGS_URIS if page_key in k]
            if matches:
                uri = WINDOWS_SETTINGS_URIS[matches[0]]
            else:
                return f"[❌] Unknown settings page: '{page}'. Try 'display', 'bluetooth', 'privacy', etc."
        subprocess.Popen(["start", uri], shell=True)
        return f"[⚙️] Opening settings → {page_key.capitalize()}"
    except Exception as e:
        return f"[❌] Failed to open settings: {e}"


@function_tool(name="press_or_click", description="Press a specific key or mouse button, with optional hold time.")
async def press_or_click(target: str, duration: float = 0.0) -> str:
    """Press or click a key/mouse button, optionally holding for a duration."""
    try:
        target = target.strip().lower()
        is_mouse = target.endswith("_mouse")
        duration = float(duration)
        if is_mouse:
            button_map = {"left_mouse": "left", "right_mouse": "right", "middle_mouse": "middle"}
            button = button_map.get(target)
            if not button:
                return f"[❌] Unknown mouse button: {target}"
            if duration > 0:
                pyautogui.mouseDown(button=button)
                time.sleep(duration)
                pyautogui.mouseUp(button=button)
                return f"[🖱️] Held {button} click for {duration:.1f} seconds."
            else:
                pyautogui.click(button=button)
                return f"[🖱️] Clicked {button} mouse button."
        else:
            if duration > 0:
                pyautogui.keyDown(target)
                time.sleep(duration)
                pyautogui.keyUp(target)
                return f"[⌨️] Held key '{target}' for {duration:.1f} seconds."
            else:
                pyautogui.press(target)
                return f"[⌨️] Pressed key '{target}'."
    except Exception as e:
        return f"[❌] Failed to press/click: {e}"


@function_tool(name="monitor_app_focus", description="Returns the currently focused (active) window.")
async def monitor_app_focus() -> str:
    """Get the currently focused/active window."""
    try:
        active_window = gw.getActiveWindow()
        if not active_window or not active_window.title:
            return "[🧐] No active window detected."
        title = active_window.title.strip()
        width, height = active_window.width, active_window.height
        return f"[🔎] Current focused window: '{title}' ({width}x{height})"
    except Exception as e:
        return f"[❌] Failed to get active window: {e}"


@function_tool(name="switch_window", description="Switches to a specific window by name.")
async def switch_window(window_hint: str = "") -> str:
    """Switch focus to a window by partial title match."""
    try:
        if not window_hint.strip():
            return "[❌] Please specify a window name to switch to."
        window_hint = window_hint.strip().lower()
        all_windows = gw.getAllWindows()
        visible_windows = [w for w in all_windows if w.title and not w.title.isspace()]
        matching = [w for w in visible_windows if window_hint in w.title.lower()]
        if not matching:
            pyautogui.hotkey('alt', 'tab')
            return f"[⚠️] No exact match for '{window_hint}'. Fallback: Alt+Tab triggered."
        best = sorted(matching, key=lambda w: len(w.title))[0] if len(matching) > 1 else matching[0]
        if best.isActive:
            return f"[🪟] '{best.title}' is already focused."
        best.activate()
        time.sleep(0.3)
        return f"[✅] Switched to window: {best.title}"
    except Exception as e:
        return f"[❌] Failed to switch window: {e}"


@function_tool(name="set_dark_mode", description="Sets or toggles Windows dark/light mode.")
async def set_dark_mode(mode: str = "toggle") -> str:
    """Change Windows theme to dark, light, or toggle between them."""
    try:
        reg_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path, 0, winreg.KEY_ALL_ACCESS)
        apps_use_light, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        if mode == "toggle":
            new_value = 0 if apps_use_light else 1
        elif mode == "dark":
            new_value = 0
        elif mode == "light":
            new_value = 1
        else:
            return "[❌] Invalid mode. Use 'dark', 'light', or 'toggle'."
        winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, new_value)
        winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, new_value)
        winreg.CloseKey(key)
        subprocess.run("RUNDLL32.EXE user32.dll,UpdatePerUserSystemParameters", shell=True)
        mode_set = "Dark" if new_value == 0 else "Light"
        return f"[🖼️] Theme set to {mode_set} mode successfully."
    except Exception as e:
        return f"[❌] Failed to change theme: {e}"


# ────────────── Reminders ──────────────
@function_tool(name="add_reminder", description="Sets a voice reminder after a delay or at a specific time.")
async def add_reminder(
    message: str = "Reminder",
    time: str = None,
    repeat_daily: bool = False,
    after_minutes: int = None
) -> str:
    """Set a reminder by time string (HH:MM) or minutes from now."""
    try:
        now = datetime.now()
        if time:
            hour, minute = map(int, time.split(":"))
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if target < now:
                target += timedelta(days=1)
        elif after_minutes:
            target = now + timedelta(minutes=after_minutes)
        else:
            return "[❌] You must specify 'time' or 'after_minutes'."

        reminder = {
            "message": message,
            "time": target.strftime("%Y-%m-%d %H:%M:%S"),
            "repeat_daily": repeat_daily
        }
        REMINDER_FILE.parent.mkdir(parents=True, exist_ok=True)
        if REMINDER_FILE.exists():
            try:
                with open(REMINDER_FILE, "r", encoding="utf-8") as f:
                    existing = json.load(f)
            except:
                existing = []
        else:
            existing = []
        existing.append(reminder)
        with open(REMINDER_FILE, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=2)
        return f"[⏰] Reminder set for {target.strftime('%H:%M')} — {message}"
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"[❌] add_reminder failed: {e}"


@function_tool(name="get_due_reminders", description="Check for any due reminders.")
async def get_due_reminders() -> str:
    """Return any reminders that are currently due."""
    if not REMINDER_FILE.exists():
        return "[📭] No reminders scheduled."
    try:
        with open(REMINDER_FILE, "r", encoding="utf-8") as f:
            reminders = json.load(f)
    except:
        return "[❌] Failed to read reminders file."

    now = datetime.now()
    updated = []
    due = []
    for r in reminders:
        try:
            scheduled = datetime.strptime(r["time"], "%Y-%m-%d %H:%M:%S")
            if now >= scheduled:
                due.append(f"Reminder: {r['message']}")
                if r.get("repeat_daily"):
                    r["time"] = (scheduled + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
                    updated.append(r)
            else:
                updated.append(r)
        except:
            continue

    with open(REMINDER_FILE, "w", encoding="utf-8") as f:
        json.dump(updated, f, indent=2)

    return "\n".join(due) if due else "[✅] No reminders due right now."


# ────────────── Content Generation ──────────────
API_KEY = os.getenv("OPENROUTER_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_NAME = "openai/gpt-3.5-turbo"

@function_tool(name="generate_content")
async def generate_content(prompt: str) -> str:
    """Generate written content using an LLM via OpenRouter."""
    try:
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": MODEL_NAME,
            "messages": [{"role": "user", "content": prompt}]
        }
        response = requests.post(API_URL, headers=headers, json=payload, timeout=20)
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except Exception as e:
        return f"[❌] Content generation failed: {e}"


# ────────────── Email ──────────────
@function_tool(name="send_email")
async def send_email(
    to_email: str,
    subject: str,
    message: str,
    cc_email: Optional[str] = None
) -> str:
    """Send an email through Gmail."""
    try:
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        gmail_user = os.getenv("GMAIL_USER")
        gmail_password = os.getenv("GMAIL_APP_PASSWORD")
        if not gmail_user or not gmail_password:
            return "Email sending failed: Gmail credentials not configured."
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject
        recipients = [to_email]
        if cc_email:
            msg['Cc'] = cc_email
            recipients.append(cc_email)
        msg.attach(MIMEText(message, 'plain'))
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(gmail_user, gmail_password)
        server.sendmail(gmail_user, recipients, msg.as_string())
        server.quit()
        return f"Email sent successfully to {to_email}"
    except smtplib.SMTPAuthenticationError:
        return "Email sending failed: Authentication error. Please check your Gmail credentials."
    except Exception as e:
        return f"An error occurred while sending email: {str(e)}"


# ───────────────────────────────────────────────────────────────
# TOOL REGISTRATION
# ───────────────────────────────────────────────────────────────
REGISTERED_TOOLS = [
    function_tool(get_weather, name="get_weather"),
    function_tool(search_web, name="search_web"),
    function_tool(get_local_time, name="get_local_time"),
    function_tool(play_music, name="play_music"),
    function_tool(open_website, name="open_website"),
    function_tool(search_youtube, name="search_youtube"),
    function_tool(create_file, name="create_file"),
    function_tool(open_app, name="open_app"),
    function_tool(set_dark_mode, name="set_dark_mode"),
    function_tool(start_generate_image, name="image_genrt"),
    function_tool(move_mouse, name="move_mouse"),
    function_tool(click_mouse, name="click_mouse"),
    function_tool(cursor_cordinate, name="cursor_cordinate"),
    function_tool(type_text, name="type_text"),
    function_tool(press_keys, name="press_keys"),
    function_tool(scroll_mouse, name="scroll_mouse"),
    function_tool(manage_window_state, name="manage_window_state"),
    function_tool(open_settings_page, name="open_settings_page"),
    function_tool(press_or_click, name="press_or_click"),
    function_tool(monitor_app_focus, name="monitor_app_focus"),
    function_tool(switch_window, name="switch_window"),
    function_tool(add_reminder, name="add_reminder"),
    function_tool(generate_content, name="generate_content"),
    function_tool(get_due_reminders, name="get_due_reminders"), 
] + REGISTERED_AUTOMATION_TOOLS + REGISTERED_MOB_AUTOMATION_TOOLS