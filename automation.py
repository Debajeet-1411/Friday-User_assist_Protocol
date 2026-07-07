import os
import time
import platform
import subprocess
import ctypes
import cv2
import shutil
import socket
import psutil
import datetime
import threading
import pyautogui
from pathlib import Path
import asyncio
from livekit.agents import function_tool
from brain import ImportantFolders

from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL, CoInitialize
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# ───────────────────────────────
# SYSTEM CONTROL TOOLS
# ───────────────────────────────

@function_tool(name="shutdown_system")
async def shutdown_system() -> str:
    try:
        subprocess.run('shutdown /s /t 1', shell=True)
        return "System shutdown initiated."
    except Exception as e:
        return f"Failed to shutdown: {e}"

@function_tool(name="restart_system")
async def restart_system() -> str:
    try:
        subprocess.run('shutdown /r /t 1', shell=True)
        return "Restart system initiated."
    except Exception as e:
        return f"Failed to restart: {e}"

@function_tool(name="lock_screen")
async def lock_screen() -> str:
    try:
        subprocess.run('rundll32.exe user32.dll,LockWorkStation', shell=True)
        return "Screen locked."
    except Exception as e:
        return f"Failed to lock screen: {e}"

@function_tool(name="Unlock_screen")
async def unlock_screen() -> str:
    try:
        pyautogui.press('space')
        return "Spacebar pressed to unlock."
    except Exception as e:
        return f"Failed to unlock screen: {e}"

@function_tool(name="battery_status")
async def battery_status() -> str:
    try:
        battery = psutil.sensors_battery()
        if battery is None:
            return "No battery detected (desktop system)."
        status = "Charging" if battery.power_plugged else "Not charging"
        return f"Battery is at {battery.percent}% and {status}."
    except Exception as e:
        return f"Battery status check failed: {e}"

@function_tool(name="clean_temp_files")
async def clean_temp_files() -> str:
    try:
        temp = os.getenv("TEMP") or "/tmp"
        for f in os.listdir(temp):
            p = os.path.join(temp, f)
            try:
                if os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    os.remove(p)
            except:
                pass
        return "Temporary files cleaned."
    except Exception as e:
        return f"Cleanup failed: {e}"

# ─── Adjust Volume Tool ────────────────────────────────
@function_tool(name="adjust_volume")
async def adjust_volume(level: int) -> str:
    """
    Set system master volume to a given level (0–100)
    """
    try:
        level = max(0, min(level, 100))
        CoInitialize()
        devices = AudioUtilities.GetSpeakers()
        devices.EndpointVolume.SetMasterVolumeLevelScalar(level / 100.0, None)
        return f"[🔊] Volume set to {level}%"
    except Exception as e:
        return f"[❌] Failed to set volume: {e}"

# ─── Mute Toggle Tool ──────────────────────────────────
@function_tool(name="mute_volume")
async def mute_volume() -> str:
    """
    Mute the system volume
    """
    try:
        CoInitialize()
        devices = AudioUtilities.GetSpeakers()
        devices.EndpointVolume.SetMute(1, None)
        return "[🔇] Volume muted"
    except Exception as e:
        return f"[❌] Mute failed: {e}"

# ─── Unmute Toggle Tool ────────────────────────────────
@function_tool(name="unmute_volume")
async def unmute_volume() -> str:
    """
    Unmute the system volume
    """
    try:
        CoInitialize()
        devices = AudioUtilities.GetSpeakers()
        devices.EndpointVolume.SetMute(0, None)
        return "[🔊] Volume unmuted"
    except Exception as e:
        return f"[❌] Unmute failed: {e}"

@function_tool(name="mute_microphone")
async def mute_microphone() -> str:
    try:
        CoInitialize()
        mic = AudioUtilities.GetMicrophone()
        interface = mic.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        volume.SetMute(1, None)
        return "Microphone muted."
    except Exception as e:
        return f"Failed to mute mic: {e}"

@function_tool(name="unmute_microphone")
async def unmute_microphone() -> str:
    try:
        CoInitialize()
        mic = AudioUtilities.GetMicrophone()
        interface = mic.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        volume.SetMute(0, None)
        return "Microphone unmuted."
    except Exception as e:
        return f"Failed to unmute mic: {e}"

@function_tool(name="device_specs")
async def device_specs() -> str:
    try:
        ram = int(psutil.virtual_memory().total / (1024**3))
        details = (
            f"OS: {platform.system()}, Host: {socket.gethostname()}, "
            f"RAM: {ram} GB, Version: {platform.version()}"
        )
        return details
    except Exception as e:
        return f"Device specs check failed: {e}"

# ───────────────────────────────
# MULTIMEDIA / UI / FOLDER TOOLS
# ───────────────────────────────
@function_tool(name="open_folder")
async def open_folder(folder_name: str) -> str:
    """
    Opens a folder using File Explorer based on the folder name.
    """
    try:
        key = folder_name.strip().lower()

        if key not in ImportantFolders:
            available = ", ".join(ImportantFolders.keys())
            return f"[❌] Unknown folder: '{key}'. Try one of: {available}"

        path = ImportantFolders[key]

        if not os.path.exists(path):
            return f"[❌] Folder path does not exist: {path}"

        subprocess.Popen(f'explorer "{path}"')
        return f"[📂] Opened '{key}' in File Explorer."

    except Exception as e:
        return f"[❌] Failed to open folder: {e}"

@function_tool(name="search_file")
async def search_file(filename: str) -> str:
    """
    Search for a file by name across the user's important folders (Documents, Downloads, Desktop, etc.) and D: drive.
    Returns the exact absolute path to the file.
    """
    def do_search(query):
        query = query.lower()
        results = []
        paths_to_search = list(ImportantFolders.values())
        if os.path.exists("D:\\"):
            paths_to_search.append("D:\\")
        
        for p in paths_to_search:
            if not os.path.exists(p): continue
            for root, dirs, files in os.walk(p):
                for file in files:
                    if query in file.lower():
                        results.append(os.path.join(root, file))
                        if len(results) >= 5: return results
        return results

    matches = await asyncio.to_thread(do_search, filename)
    
    if not matches:
        return f"[❌] Could not find any file matching '{filename}'."
    
    response = f"[🔍] Found matches:\n"
    for m in matches:
        response += f"- {m}\n"
    return response

@function_tool(name="open_file")
async def open_file(filepath: str) -> str:
    """
    Opens a specific file by its absolute path.
    """
    try:
        if not os.path.exists(filepath):
            return f"[❌] The file path does not exist: {filepath}"
        os.startfile(filepath)
        return f"[✅] Opened file: {filepath}"
    except Exception as e:
        return f"[❌] Failed to open file: {e}"

@function_tool(name="create_directory")
async def create_directory(dirpath: str) -> str:
    """
    Creates a new directory (folder) at the specified absolute path.
    Also creates any missing parent directories automatically.
    """
    try:
        os.makedirs(dirpath, exist_ok=True)
        return f"[✅] Successfully created directory: {dirpath}"
    except Exception as e:
        return f"[❌] Failed to create directory {dirpath}: {e}"

@function_tool(name="write_file")
async def write_file(filepath: str, content: str = "") -> str:
    """
    Creates a new file at the specified absolute filepath and writes the given content to it.
    It will automatically create any missing parent directories.
    Use this to generate project structures, code snippets, or documents like resumes.
    """
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"[✅] Successfully created and wrote to: {filepath}"
    except Exception as e:
        return f"[❌] Failed to create file {filepath}: {e}"

# ─── Globals ──────────────────────────────────────
camera_thread = None
camera_active = False
cap = None

# ─── Open Camera ──────────────────────────────────
@function_tool(name="open_camera")
async def open_camera() -> str:
    global camera_thread, camera_active, cap

    if camera_active:
        return "[📷] Camera is already running."

    def camera_loop():
        global cap
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("[❌] Camera failed.")
            return

        while camera_active:
            ret, frame = cap.read()
            if not ret:
                break
            cv2.imshow("FRIDAY Camera", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

    camera_active = True
    camera_thread = threading.Thread(target=camera_loop, daemon=True)
    camera_thread.start()

    return "[📷] Camera opened. Say 'snap photo' or 'close camera'."

# ─── Close Camera ─────────────────────────────────
@function_tool(name="close_camera")
async def close_camera() -> str:
    global camera_active

    if not camera_active:
        return "[📷] Camera isn't running."

    camera_active = False
    return "[✅] Camera closed."

# ─── Snap Photo ───────────────────────────────────
@function_tool(name="snap_photo")
async def snap_photo() -> str:
    global cap

    if cap is None or not cap.isOpened():
        return "[❌] Camera is not open."

    ret, frame = cap.read()
    if not ret:
        return "[❌] Failed to capture image."

    save_dir = r"C:\Pictures\Camera"
    os.makedirs(save_dir, exist_ok=True)

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"photo_{timestamp}.png"
    filepath = os.path.join(save_dir, filename)

    cv2.imwrite(filepath, frame)
    return f"[📸] Photo captured and saved: {filepath}"

REGISTERED_AUTOMATION_TOOLS = [
    shutdown_system,
    restart_system,
    lock_screen,
    unlock_screen,
    battery_status,
    clean_temp_files,
    adjust_volume,
    mute_volume,
    unmute_volume,
    mute_microphone,
    unmute_microphone,
    device_specs,
    open_camera,
    close_camera,
    snap_photo,
    open_folder,
    search_file,
    open_file,
    create_directory,
    write_file,
]
