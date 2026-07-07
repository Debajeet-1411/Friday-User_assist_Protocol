import os
import platform
import subprocess
from livekit.agents import function_tool
import asyncio
from brain import KNOWN_MOBILE_APPS, KNOWN_NUMBERS
from urllib.parse import quote
from plyer import notification

# ───────────────────────────────
# Helper: Safe subprocess wrapper
# ───────────────────────────────
def safe_run_subprocess(cmd: list[str], timeout: int = 15) -> tuple[str, str, int]:
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            text=True
        )
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except subprocess.TimeoutExpired:
        return "", "[❌] Subprocess timed out", -1
    except Exception as e:
        return "", f"[❌] Subprocess error: {e}", -1

# ───────────────────────────────
# Tool: Unlock Phone
# ───────────────────────────────
BATCH_FILE_PATH = r"D:\ATOM\mob_automation_tools\screen_unlock.bat"

@function_tool(name="unlock_phone")
async def unlock_phone() -> str:
    if platform.system() != "Windows":
        return "[❌] Unlock script only works on Windows."

    if not os.path.exists(BATCH_FILE_PATH):
        return f"[❌] Batch file not found at: {BATCH_FILE_PATH}"

    try:
        process = await asyncio.create_subprocess_exec(
            "cmd.exe", "/c", BATCH_FILE_PATH,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        try:
            stdout_bytes, stderr_bytes = await asyncio.wait_for(process.communicate(), timeout=10)
        except asyncio.TimeoutError:
            process.kill()
            return "[⏱️] Unlock script timed out and was killed."

        stdout = stdout_bytes.decode(errors="ignore").strip()
        stderr = stderr_bytes.decode(errors="ignore").strip()

        if process.returncode == 0:
            return f"[🔓] Phone unlocked successfully.\n{stdout}"
        else:
            return f"[⚠️] Unlock failed (code {process.returncode}):\n{stderr}"

    except Exception as e:
        return f"[❌] Exception during phone unlock: {e}"

# ───────────────────────────────
# Tool: Open Mobile App
# ───────────────────────────────
@function_tool(name="open_mobile_app")
async def open_mobile_app(app_name: str) -> str:
    app_key = app_name.strip().lower()
    package = KNOWN_MOBILE_APPS.get(app_key, app_key)

    stdout, stderr, code = safe_run_subprocess([
        "adb", "shell", "monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1"
    ])

    if code == 0:
        return f"[📱] Opened mobile app: {app_name} ({package})"
    else:
        return f"[⚠️] Failed to open app '{app_name}' ({package}):\n{stderr}"

# ───────────────────────────────
# Tool: Close Mobile App
# ───────────────────────────────
@function_tool(name="close_mobile_app")
async def close_mobile_app(app_name: str) -> str:
    app_key = app_name.strip().lower()
    package = KNOWN_MOBILE_APPS.get(app_key, app_key)

    stdout, stderr, code = safe_run_subprocess(["adb", "shell", "am", "force-stop", package])

    if code == 0:
        return f"[🛑] Closed mobile app: {app_name} ({package})"
    else:
        return f"[⚠️] Failed to close app '{app_name}' ({package}):\n{stderr}"

# ───────────────────────────────
# Tool: Auto Dial Contact
# ───────────────────────────────
@function_tool(name="auto_dial_contact")
async def auto_dial_contact(name_or_number: str) -> str:
    key = name_or_number.strip().lower()
    number = KNOWN_NUMBERS.get(key, key)

    if not any(char.isdigit() for char in number):
        return f"[❌] Invalid number or contact name: '{name_or_number}'"

    stdout, stderr, code = safe_run_subprocess([
        "adb", "shell", "am", "start", "-a", "android.intent.action.CALL", "-d", f"tel:{number}"
    ])

    if code == 0:
        return f"[📞] Calling {name_or_number} ({number})..."
    else:
        return f"[⚠️] Failed to initiate call to {name_or_number}:\n{stderr}"

# ───────────────────────────────
# Tool: Send WhatsApp Message
# ───────────────────────────────
@function_tool(name="send_whatsapp_message")
async def send_whatsapp_message(recipient: str, message: str) -> str:
    key = recipient.strip().lower()
    number = KNOWN_NUMBERS.get(key, key)

    if not number.startswith("+") and not number.isdigit():
        return f"[❌] Invalid phone number or contact name: '{recipient}'"

    encoded_message = quote(message.strip())
    wa_url = f"https://wa.me/{number}?text={encoded_message}"

    # 1. Open WhatsApp intent
    stdout, stderr, code = safe_run_subprocess([
        "adb", "shell", "am", "start",
        "-a", "android.intent.action.VIEW",
        "-d", wa_url
    ])

    if code != 0:
        return f"[❌] Failed to open WhatsApp:\n{stderr}"

    # 2. Wait for WhatsApp to load
    await asyncio.sleep(1.6)

    # 3. Tap "Send" assuming keyboard NOT open (bottom button)
    safe_run_subprocess(["adb", "shell", "input", "tap", "986", "2314"])

    # 4. Wait and try again at keyboard-visible location (fallback)
    await asyncio.sleep(0.6)
    safe_run_subprocess(["adb", "shell", "input", "tap", "988", "1427"])

    # 5. Wait before exit
    await asyncio.sleep(0.5)
    safe_run_subprocess(["adb", "shell", "am", "force-stop", "com.whatsapp"])
    safe_run_subprocess(["adb", "shell", "input", "keyevent", "3"])

    return f"[📨] WhatsApp message sent to {recipient} ({number}) and app closed."

# ───────────────────────────────
# Tool: Check Lock State
# ───────────────────────────────
@function_tool(name="get_screen_lock_state")
async def get_screen_lock_state() -> str:
    stdout, stderr, code = safe_run_subprocess(["adb", "shell", "dumpsys", "window", "policy"])

    if "mshowinglockscreen=true" in stdout.lower() or "isstatusbarkeyguard=true" in stdout.lower():
        return "[🔒] Phone screen is currently *locked*."
    else:
        return "[🔓] Phone screen is currently *unlocked*."


# ───────────────────────────────
# Tool Registry
# ───────────────────────────────
REGISTERED_MOB_AUTOMATION_TOOLS = [
    function_tool(unlock_phone, name="unlock_phone"),
    function_tool(open_mobile_app, name="open_mobile_app"),
    function_tool(close_mobile_app, name="close_mobile_app"),
    function_tool(auto_dial_contact, name="auto_dial_contact"),
    function_tool(send_whatsapp_message, name="send_whatsapp_message"),
    function_tool(get_screen_lock_state, name="get_screen_lock_state"),
]
