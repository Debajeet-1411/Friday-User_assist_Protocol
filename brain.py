# brain.py — FRIDAY Static Knowledge Base
# Only static dictionaries used by tools.py and automation.py

# ───────────────────────────────────────────────────────────────
# Known Websites
# ───────────────────────────────────────────────────────────────
KNOWN_SITES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "facebook": "https://www.facebook.com",
    "twitter": "https://twitter.com",
    "instagram": "https://www.instagram.com",
    "whatsapp": "https://web.whatsapp.com",
    "gmail": "https://mail.google.com",
    "reddit": "https://www.reddit.com",
    "aniwatch": "https://aniwave.at/",
    "anime": "https://aniwave.at/",
    "income tax": "https://www.incometax.gov.in/iec/foportal/",
    "election commission of india": "https://voters.eci.gov.in/",
    "wikipedia": "https://www.wikipedia.org",
    "amazon": "https://www.amazon.com",
    "flipkart": "https://www.flipkart.com",
    "snapdeal": "https://www.snapdeal.com",
    "linkedin": "https://www.linkedin.com",
    "quora": "https://www.quora.com",
    "netflix": "https://www.netflix.com",
    "hotstar": "https://www.hotstar.com",
    "prime video": "https://www.primevideo.com",
    "spotify": "https://open.spotify.com",
    "soundcloud": "https://soundcloud.com",
    "github": "https://github.com",
    "stackoverflow": "https://stackoverflow.com",
    "chatgpt": "https://chatgpt.com",
    "openai": "https://openai.com",
    "medium": "https://medium.com",
    "pinterest": "https://www.pinterest.com",
    "tumblr": "https://www.tumblr.com",
    "telegram": "https://web.telegram.org",
    "discord": "https://discord.com",
    "zoom": "https://zoom.us",
    "skype": "https://web.skype.com",
    "duckduckgo": "https://duckduckgo.com",
    "bing": "https://www.bing.com",
    "yahoo": "https://www.yahoo.com",
    "icloud": "https://www.icloud.com",
    "onedrive": "https://onedrive.live.com",
    "drive": "https://drive.google.com",
    "canva": "https://www.canva.com",
    "pixabay": "https://pixabay.com",
    "unsplash": "https://unsplash.com",
    "coursera": "https://www.coursera.org",
    "udemy": "https://www.udemy.com",
    "edx": "https://www.edx.org",
    "khan academy": "https://www.khanacademy.org",
    "zomato": "https://www.zomato.com",
    "swiggy": "https://www.swiggy.com",
    "bookmyshow": "https://in.bookmyshow.com",
    "irctc": "https://www.irctc.co.in",
    "paytm": "https://www.paytm.com",
    "github gist": "https://gist.github.com",
    "cloudflare": "https://www.cloudflare.com",
}

# ───────────────────────────────────────────────────────────────
# Common City → Timezone Mapping
# ───────────────────────────────────────────────────────────────
COMMON_CITIES = {
    "": "Asia/Kolkata",
    "new york": "America/New_York",
    "los angeles": "America/Los_Angeles",
    "chicago": "America/Chicago",
    "london": "Europe/London",
    "paris": "Europe/Paris",
    "berlin": "Europe/Berlin",
    "madrid": "Europe/Madrid",
    "rome": "Europe/Rome",
    "moscow": "Europe/Moscow",
    "tokyo": "Asia/Tokyo",
    "beijing": "Asia/Shanghai",
    "shanghai": "Asia/Shanghai",
    "hong kong": "Asia/Hong_Kong",
    "seoul": "Asia/Seoul",
    "singapore": "Asia/Singapore",
    "sydney": "Australia/Sydney",
    "melbourne": "Australia/Melbourne",
    "delhi": "Asia/Kolkata",
    "mumbai": "Asia/Kolkata",
    "kolkata": "Asia/Kolkata",
    "bangalore": "Asia/Kolkata",
    "chennai": "Asia/Kolkata",
    "hyderabad": "Asia/Kolkata",
    "karachi": "Asia/Karachi",
    "islamabad": "Asia/Karachi",
    "dhaka": "Asia/Dhaka",
    "jakarta": "Asia/Jakarta",
    "cairo": "Africa/Cairo",
    "nairobi": "Africa/Nairobi",
    "johannesburg": "Africa/Johannesburg",
    "buenos aires": "America/Argentina/Buenos_Aires",
    "sao paulo": "America/Sao_Paulo",
    "mexico city": "America/Mexico_City",
    "toronto": "America/Toronto",
    "vancouver": "America/Vancouver",
}

# ───────────────────────────────────────────────────────────────
# Important Local Folders
# ───────────────────────────────────────────────────────────────
ImportantFolders = {
    "documents": r"C:\Users\ninja\Documents",
    "downloads": r"C:\Users\ninja\Downloads",
    "pictures": r"C:\Users\ninja\Pictures",
    "desktop": r"C:\Users\ninja\Desktop",
    "videos": r"C:\Users\ninja\Videos",
    "music": r"C:\Users\ninja\Music",
    "friday": r"D:\FRIDAY",
}

# ───────────────────────────────────────────────────────────────
# Windows Settings URIs
# ───────────────────────────────────────────────────────────────
WINDOWS_SETTINGS_URIS = {
    "display": "ms-settings:display",
    "bluetooth": "ms-settings:bluetooth",
    "network": "ms-settings:network",
    "wifi": "ms-settings:network-wifi",
    "ethernet": "ms-settings:network-ethernet",
    "sound": "ms-settings:sound",
    "privacy": "ms-settings:privacy",
    "system": "ms-settings:about",
    "storage": "ms-settings:storagesense",
    "power": "ms-settings:powersleep",
    "battery": "ms-settings:batterysaver",
    "update": "ms-settings:windowsupdate",
    "notifications": "ms-settings:notifications",
    "apps": "ms-settings:appsfeatures",
    "keyboard": "ms-settings:easeofaccess-keyboard",
    "mouse": "ms-settings:mousetouchpad",
    "time": "ms-settings:dateandtime",
    "language": "ms-settings:regionlanguage",
    "vpn": "ms-settings:network-vpn",
    "camera": "ms-settings:privacy-webcam",
    "microphone": "ms-settings:privacy-microphone",
}

# ───────────────────────────────────────────────────────────────
# Important Keyboard Shortcuts / Commands
# ───────────────────────────────────────────────────────────────
IMP_CMD = {
    # Clipboard
    "copy": "ctrl+c",
    "paste": "ctrl+v",
    "cut": "ctrl+x",
    "undo": "ctrl+z",
    "redo": "ctrl+y",
    "select_all": "ctrl+a",

    # File Explorer
    "new_folder": "ctrl+shift+n",
    "rename": "f2",
    "delete": "del",

    # Window/Tab Control
    "new_tab": "ctrl+t",
    "close_tab": "ctrl+w",
    "reopen_closed_tab": "ctrl+shift+t",
    "reload_page": "ctrl+r",

    # Browser Navigation
    "open_dev_tools": "ctrl+shift+i",
    "open_downloads": "ctrl+j",
    "find": "ctrl+f",

    # Search & Navigation
    "windows_search": "win+s",
    "open_run": "win+r",
    "open_file_explorer": "win+e",

    # Zoom/Text Size
    "zoom_in": "ctrl+plus",
    "zoom_out": "ctrl+minus",
    "reset_zoom": "ctrl+0",

    # Screenshot tools
    "snip_tool": "win+shift+s",
    "print_screen": "prtSc",

    # System Management
    "task_manager": "ctrl+shift+esc",
    "open_settings": "win+i",
    "open_action_center": "win+a",

    # Emoji picker / special symbols
    "emoji_picker": "win+.",
}

# ───────────────────────────────────────────────────────────────
# Known Mobile Apps (ADB package names)
# ───────────────────────────────────────────────────────────────
KNOWN_MOBILE_APPS = {
    "whatsapp": "com.whatsapp",
    "instagram": "com.instagram.android",
    "telegram": "org.telegram.messenger",
    "youtube": "com.google.android.youtube",
    "youtube music": "com.google.android.apps.youtube.music",
    "facebook": "com.facebook.katana",
    "chrome": "com.android.chrome",
    "spotify": "com.spotify.music",
    "vlc media player": "org.videolan.vlc",
    "google maps": "com.google.android.apps.maps",
    "gmail": "com.google.android.gm",
    "google drive": "com.google.android.apps.docs",
    "photos": "com.google.android.apps.photos",
    "truecaller": "com.truecaller",
    "flipkart": "com.flipkart.android",
    "amazon": "in.amazon.mShop.android.shopping",
    "paytm": "net.one97.paytm",
    "swiggy": "in.swiggy.android",
    "termux": "com.termux",
    "chatgpt": "com.openai.chatgpt",
}

# ───────────────────────────────────────────────────────────────
# Known Phone Contacts
# ───────────────────────────────────────────────────────────────
KNOWN_NUMBERS = {
    "mom": "+919362314161",
    "kuheli": "+919362314161",
    "mother": "+919362314161",
    "dad": "+919436722290",
    "father": "+919436722290",
    "tapas": "+919436722290",
    "brother": "+919641420043",
    "arpit": "+919863384957",
    "nikhil": "+918837054359",
}
