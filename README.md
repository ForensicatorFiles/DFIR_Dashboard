# DFIR Dashboard

A modern, glassmorphic application launcher designed specifically for Digital Forensics and Incident Response (DFIR) professionals. 

DFIR Dashboard acts as a centralized hub for all your custom Python scripts and standalone forensic executables (like Eric Zimmerman tools). It dynamically discovers apps, aggressively manages isolated Python virtual environments to prevent dependency bleeding, and seamlessly bridges the gap between GUI tools and Command Line Utilities.

## 🚀 Features

*   **Plug-and-Play Discovery:** Drop a new tool's folder into the `Apps/` directory with an `app_manifest.json`, and it instantly appears in the dashboard. No hardcoded menus.
*   **Virtual Environment Isolation:** Automatically locates and uses the specific `.venv` for Python tools, stripping out parent environment variables so dependencies never conflict.
*   **Smart CLI Handling:** For command-line tools, the dashboard spawns a distinct `cmd.exe` window, runs the tool's `-h` menu, prompts for your arguments, executes, and pauses so you can read the output.
*   **Executable (.exe) Support:** Natively supports wrapping standard Windows binaries (like `PECmd.exe` or `MFTECmd.exe`).
*   **Modern UI:** Built on `CustomTkinter` with a dark-mode, glassmorphic aesthetic.

## 📂 Directory Structure

The dashboard relies on a strict directory structure to discover and launch apps:

```text
DFIR_Dashboard/
│── DFIR_Dashboard.py
└── Apps/
    ├── Custom_Python_GUI/
    │   ├── app_manifest.json
    │   ├── main.py
    │   ├── icon.png
    │   └── .venv/
    ├── Custom_Python_CLI/
    │   ├── app_manifest.json
    │   ├── compare.py
    │   └── .venv/
    └── EZ_PECmd/
        ├── app_manifest.json
        ├── PECmd.exe
        └── pecmd_icon.png
```

## ⚙️ Configuration (app_manifest.json)
Place an app_manifest.json inside each app's folder to tell the dashboard how to run it.

Example 1: A Python GUI Tool
```JSON
{
    "app_name": "Hash Ripper",
    "description": "A high-speed, thread-optimized forensic hashing utility built for maximum throughput. MD5 and SHA256. Hash verification with a vendor report.",
    "version": "1.0",
    "entry_point": "hash_ripper.py",
    "venv_python": ".venv/Scripts/python.exe",
    "icon": "hash_ripper.png"
}
```

Example 2: A Python CLI Tool
```JSON
{
    "app_name": "File Compare",
    "description": "Compare local and network directories.",
    "entry_point": "compare.py",
    "venv_python": "system",
    "is_cli": true,
    "icon": "icon.png"
}
```

Example 3: A Standalone Windows Binary
```JSON
{
    "app_name": "Prefetch Explorer",
    "description": "Eric Zimmerman's PECmd utility.",
    "entry_point": "PECmd.exe",
    "is_cli": true,
    "icon": "pecmd_icon.png"
}
```

## 🛠️ Installation & Requirements
 1. Clone the repository.
 2. Install the launcher requirements: `pip install customtkinter pillow`
 3. Create an Apps folder in the root directory.
 4. Run python DFIR_Dashboard.py.

## 🧪 Testing the Setup

This repository comes with a pre-configured dummy app called **Hello DFIR** to verify your setup. 

1. Launch `DFIR_Dashboard.py`. 
2. You will see the **Hello DFIR** card in the grid. Click **Launch**.
3. A separate Command Prompt will appear displaying the tool's `-h` menu.
4. When prompted, type `--target "C:\mock_evidence.bin"` and press Enter.
5. The script will simulate an artifact analysis and keep the window open so you can read the output.
