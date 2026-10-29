import json
import subprocess
import os
import sys
import shlex
from pathlib import Path
import customtkinter as ctk
from PIL import Image

# Initialize the UI theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class DFIRDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("DFIR Dashboard")
        self.geometry("950x750")
        
        # Paths
        self.root_dir = Path(__file__).parent
        self.apps_dir = self.root_dir / "Apps"
        self.recent_file = self.root_dir / "recent_apps.json"

        # State tracking
        self.recent_apps = self.load_recent_data()
        self.all_apps = {}  # Store loaded manifests to easily rebuild the Recent tab

        # Header
        self.header = ctk.CTkLabel(
            self, 
            text="DFIR Dashboard", 
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold")
        )
        self.header.pack(padx=25, pady=(20, 10), anchor="w")

        # Tabview for Categories
        self.tabview = ctk.CTkTabview(self, corner_radius=10)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Track tabs and grid positions
        self.tabs = {}
        self.tab_grids = {}

        # Always build the Recent tab first so it sits on the far left
        self.get_or_create_tab("Recent")

        self.load_apps()
        self.build_recent_tab()

    def load_recent_data(self):
        """Loads the history of recently launched apps from a local JSON file."""
        if self.recent_file.exists():
            try:
                with open(self.recent_file, "r") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return []
        return []

    def update_recent_data(self, app_folder_name):
        """Moves the launched app to the front of the list and saves it."""
        if app_folder_name in self.recent_apps:
            self.recent_apps.remove(app_folder_name)
        
        self.recent_apps.insert(0, app_folder_name)
        self.recent_apps = self.recent_apps[:6]  # Keep only the last 6 apps
        
        with open(self.recent_file, "w") as f:
            json.dump(self.recent_apps, f)
            
        # Live update the UI so it shows up in Recent immediately
        self.build_recent_tab()

    def get_or_create_tab(self, category_name):
        if category_name in self.tabs:
            return self.tabs[category_name]

        self.tabview.add(category_name)
        tab_base = self.tabview.tab(category_name)
        
        scroll_frame = ctk.CTkScrollableFrame(tab_base, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=5, pady=5)
        scroll_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.tabs[category_name] = scroll_frame
        self.tab_grids[category_name] = {"row": 0, "col": 0}

        return scroll_frame

    def load_apps(self):
        if not self.apps_dir.exists():
            self.apps_dir.mkdir()
            print(f"Created {self.apps_dir}. Drop app folders here.")
            return

        apps_to_load = []
        found_categories = set()

        # Pass 1: Scan all folders, load manifests, and collect unique categories
        for app_folder in self.apps_dir.iterdir():
            if app_folder.is_dir():
                manifest_path = app_folder / "app_manifest.json"
                if manifest_path.exists():
                    try:
                        with open(manifest_path, "r") as f:
                            manifest = json.load(f)
                    except json.JSONDecodeError:
                        print(f"Error reading manifest in {app_folder.name}")
                        continue
                    
                    category = manifest.get("category", "Uncategorized")
                    found_categories.add(category)
                    
                    # Store globally so we can reference it for the Recent tab
                    self.all_apps[app_folder.name] = {"folder": app_folder, "manifest": manifest}
                    apps_to_load.append((app_folder, manifest, category))

        # Pass 2: Sort categories alphabetically, pushing "Uncategorized" to the end
        sorted_categories = sorted(list(found_categories))
        if "Uncategorized" in sorted_categories:
            sorted_categories.remove("Uncategorized")
            sorted_categories.append("Uncategorized")

        # Build the ordered tabs (Recent is already built in __init__)
        for cat in sorted_categories:
            if cat != "Recent": # Prevent collision if an app is manually categorized as "Recent"
                self.get_or_create_tab(cat)

        # Pass 3: Populate the ordered tabs with their respective apps
        for app_folder, manifest, category in apps_to_load:
            target_frame = self.get_or_create_tab(category)
            
            row = self.tab_grids[category]["row"]
            col = self.tab_grids[category]["col"]

            self.create_app_card(app_folder, manifest, target_frame, row, col)
            
            # Update grid position for this specific tab
            col += 1
            if col > 2:  # Max 3 columns
                col = 0
                row += 1
            
            self.tab_grids[category]["row"] = row
            self.tab_grids[category]["col"] = col

    def build_recent_tab(self):
        """Clears and rebuilds the Recent tab based on the latest launch data."""
        recent_frame = self.tabs["Recent"]
        
        # Destroy existing cards in the Recent tab for a clean refresh
        for widget in recent_frame.winfo_children():
            widget.destroy()
            
        row, col = 0, 0
        
        if not self.recent_apps:
            placeholder = ctk.CTkLabel(recent_frame, text="No recently launched apps yet.", text_color="gray")
            placeholder.grid(row=0, column=0, columnspan=3, pady=50)
            return

        for folder_name in self.recent_apps:
            if folder_name in self.all_apps:
                app_data = self.all_apps[folder_name]
                self.create_app_card(app_data["folder"], app_data["manifest"], recent_frame, row, col)
                
                col += 1
                if col > 2:
                    col = 0
                    row += 1

    def create_app_card(self, app_folder, manifest, parent_frame, row, col):
        app_name = manifest.get("app_name", app_folder.name)
        desc = manifest.get("description", "")
        icon_name = manifest.get("icon", "")
        
        card = ctk.CTkFrame(parent_frame, corner_radius=15, fg_color=["gray86", "gray17"])
        card.grid(row=row, column=col, padx=12, pady=12, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(2, weight=1)

        icon_image = None
        if icon_name:
            icon_path = app_folder / icon_name
            if icon_path.exists():
                try:
                    pil_img = Image.open(icon_path)
                    icon_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(64, 64))
                except Exception as e:
                    print(f"Could not load icon {icon_name}: {e}")

        if icon_image:
            icon_label = ctk.CTkLabel(card, image=icon_image, text="")
            icon_label.grid(row=0, column=0, pady=(20, 10))

        title_label = ctk.CTkLabel(card, text=app_name, font=ctk.CTkFont(size=16, weight="bold"))
        title_label.grid(row=1, column=0, padx=15, pady=(5, 5))

        desc_label = ctk.CTkLabel(card, text=desc, font=ctk.CTkFont(size=12), text_color="gray", wraplength=200)
        desc_label.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="n")

        launch_btn = ctk.CTkButton(
            card, text="Launch", font=ctk.CTkFont(weight="bold"), 
            command=lambda m=manifest, p=app_folder: self.launch_subprocess(m, p)
        )
        launch_btn.grid(row=3, column=0, padx=25, pady=(10, 20), sticky="ew")

    def launch_subprocess(self, manifest, app_folder):
        args = manifest.get("arguments", [])
        
        if manifest.get("prompt_arguments", False):
            default_msg = f"Enter arguments for {manifest.get('app_name')}:"
            prompt_text = manifest.get("argument_instructions", default_msg)
            
            dialog = ctk.CTkInputDialog(text=prompt_text, title=f"{manifest.get('app_name')} Setup")
            user_input = dialog.get_input()
            
            if user_input is None:
                return 
                
            if user_input.strip():
                args = shlex.split(user_input, posix=False)
            else:
                args = []
        elif isinstance(args, str):
            args = [args]

        entry_script = app_folder / manifest.get("entry_point", "main.py")
        if not entry_script.exists():
            print(f"Error: Could not find entry point at {entry_script}")
            return

        is_exe = entry_script.suffix.lower() == ".exe"
        is_cli = manifest.get("is_cli", False)
        env = os.environ.copy()

        if not is_exe:
            venv_config = manifest.get("venv_python", ".venv/Scripts/python.exe")
            
            if venv_config.lower() == "system":
                python_exe = sys.executable
            else:
                python_exe = app_folder / venv_config
                if not python_exe.exists():
                    print(f"Error: Could not find virtual environment at {python_exe}")
                    return
            
            if venv_config.lower() != "system":
                env.pop("VIRTUAL_ENV", None)
                env.pop("PYTHONHOME", None)
                env.pop("PYTHONPATH", None)
                env["VIRTUAL_ENV"] = str(app_folder / ".venv")
                app_scripts = str(app_folder / ".venv" / "Scripts")
                env["PATH"] = app_scripts + os.pathsep + env.get("PATH", "")

        try:
            if is_cli:
                if is_exe:
                    cmd_string = f'title {manifest.get("app_name")} & "{entry_script}" -h & echo. & set /p user_args="Enter arguments: " & "{entry_script}" !user_args! & echo. & pause'
                else:
                    cmd_string = f'title {manifest.get("app_name")} & "{python_exe}" "{entry_script}" -h & echo. & set /p user_args="Enter arguments: " & "{python_exe}" "{entry_script}" !user_args! & echo. & pause'
                
                full_command = f'cmd.exe /v:on /c "{cmd_string}"'
                subprocess.Popen(full_command, cwd=str(app_folder), env=env, creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                if is_exe:
                    cmd = [str(entry_script)] + args
                else:
                    cmd = [str(python_exe), str(entry_script)] + args
                    
                subprocess.Popen(cmd, cwd=str(app_folder), env=env)
            
            # --- Trigger the Recent Tab Update ---
            self.update_recent_data(app_folder.name)
                
        except Exception as e:
            print(f"Failed to launch {manifest.get('app_name')}: {e}")

if __name__ == "__main__":
    # Change the terminal window title (Windows specific)
    if os.name == 'nt':
        os.system("title DFIR Dashboard - Core Process")
        
    # Print a visible warning banner to the background console
    print("\n" + "="*55)
    print(" "*15 + "DFIR DASHBOARD ACTIVE")
    print("="*55)
    print("[!] The dashboard GUI is currently running.")
    print("[!] Do NOT close this window. Closing it will kill the app.")
    print("[*] Waiting for app launches...\n")

    # Launch the GUI
    app = DFIRDashboard()
    app.mainloop()
