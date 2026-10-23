# DFIR Dashboard

A modern, CustomTkinter-based application launcher for DFIR professionals to manage isolated Python scripts, virtual environments, and standalone forensic binaries from a single centralized hub.

DFIR Dashboard acts as an "App Store" for your forensic toolkit. It dynamically discovers apps, automatically sorts them into category tabs, aggressively manages isolated Python virtual environments to prevent dependency bleeding, and seamlessly bridges the gap between background GUI tools and interactive Command Line utilities.

## 🚀 Core Features

*   **Live Search & Filtering:** Instantly filter your tools across all categories by name or description using the persistent top search bar.
*   **Dynamic Category Tabs:** Automatically generates and alphabetically sorts tabs based on the `"category"` defined in your app manifests.
*   **Recent History Tracking:** Remembers the last 6 tools you launched and pins them to a dedicated "Recent" tab at the front of the dashboard.
*   **Plug-and-Play Discovery:** Drop a new tool's folder into the `Apps/` directory with an `app_manifest.json`, and it instantly appears in the dashboard.
*   **Virtual Environment Isolation:** Automatically locates and uses the specific `.venv` for Python tools, stripping out parent environment variables so package dependencies never conflict.
*   **Smart CLI Handling:** For command-line tools, the dashboard spawns a distinct `cmd.exe` window, runs the tool's `-h` menu, prompts for your arguments, executes, and pauses so you can read the output.
*   **Executable (.exe) Support:** Natively supports wrapping standard Windows binaries (like `PECmd.exe` or `MFTECmd.exe`).

## 📂 Directory Structure

The dashboard relies on a strict directory structure to discover and launch apps:

```text
DFIR_Dashboard/
│── DFIR_Dashboard.py
│── recent_apps.json          <-- Auto-generated history file
└── Apps/
    ├── Hash_GUI/
    │   ├── app_manifest.json
    │   ├── Hash_GUI_v3.py
    │   ├── icon.png
    │   └── .venv/
    ├── Directory_Compare/
    │   ├── app_manifest.json
    │   ├── compare.py
    │   └── .venv/
    └── EZ_PECmd/
        ├── app_manifest.json
        ├── PECmd.exe
        └── pecmd_icon.png
```

## ⚙️ Configuration (`app_manifest.json`)

Place an `app_manifest.json` inside each app's folder to tell the dashboard how to run and categorize it.

**Example 1: A Python GUI Tool (e.g., Hash_GUI)**
```json
{
    "app_name": "Hash Ripper",
    "description": "Rapidly calculate and verify file hashes with PDF report comparison.",
    "category": "Utilities",
    "version": "3.0",
    "entry_point": "hash_ripper.py",
    "venv_python": ".venv/Scripts/python.exe",
    "icon": "icon.png"
}
```

**Example 2: A Python CLI Tool**
```json
{
    "app_name": "File Compare",
    "description": "Compare local and network directories.",
    "category": "Parsing",
    "entry_point": "compare.py",
    "venv_python": "system",
    "is_cli": true,
    "icon": "icon.png"
}
```

**Example 3: A Standalone Windows Binary**
```json
{
    "app_name": "Prefetch Explorer",
    "description": "Eric Zimmerman's PECmd utility.",
    "category": "Artifact Extraction",
    "entry_point": "PECmd.exe",
    "is_cli": true,
    "icon": "pecmd_icon.png"
}
```

## 🛠️ Installation & Usage

1. Clone or download this repository.
2. Install the required UI dependencies:
   ```cmd
   pip install customtkinter pillow
   ```
3. Create an `Apps` folder in the root directory and drop your tool folders inside.
4. Run `python DFIR_Dashboard.py`.
