import json
import os
import subprocess
from pathlib import Path
import customtkinter as ctk
from PIL import Image

# Initialize the UI theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class PythonLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Python Launcher")
        self.geometry("800x600")
        
        # Paths
        self.root_dir = Path(__file__).parent
        self.apps_dir = self.root_dir / "Apps"

        # UI Setup
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        self.header = ctk.CTkLabel(self, text="Application Launcher", font=ctk.CTkFont(size=24, weight="bold"))
        self.header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        # Scrollable frame for the app grid
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.scroll_frame.grid_columnconfigure((0, 1, 2), weight=1) # 3 columns

        self.load_apps()

    def load_apps(self):
        if not self.apps_dir.exists():
            self.apps_dir.mkdir()
            print(f"Created {self.apps_dir}. Drop app folders here.")
            return

        row, col = 0, 0
        
        # Scan for manifests
        for app_folder in self.apps_dir.iterdir():
            if app_folder.is_dir():
                manifest_path = app_folder / "app_manifest.json"
                if manifest_path.exists():
                    self.create_app_card(app_folder, manifest_path, row, col)
                    
                    col += 1
                    if col > 2:  # Max 3 columns
                        col = 0
                        row += 1

    def create_app_card(self, app_folder, manifest_path, row, col):
        with open(manifest_path, "r") as f:
            try:
                manifest = json.load(f)
            except json.JSONDecodeError:
                print(f"Error reading manifest in {app_folder.name}")
                return

        app_name = manifest.get("app_name", app_folder.name)
        desc = manifest.get("description", "No description provided.")
        icon_name = manifest.get("icon", "")
        
        # Card Frame
        card = ctk.CTkFrame(self.scroll_frame, corner_radius=15)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)

        # Load Icon
        icon_image = None
        if icon_name:
            icon_path = app_folder / icon_name
            if icon_path.exists():
                pil_img = Image.open(icon_path)
                icon_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(64, 64))

        if icon_image:
            icon_label = ctk.CTkLabel(card, image=icon_image, text="")
            icon_label.grid(row=0, column=0, pady=(15, 5))

        # Title
        title_label = ctk.CTkLabel(card, text=app_name, font=ctk.CTkFont(size=16, weight="bold"))
        title_label.grid(row=1, column=0, padx=10, pady=(5, 0))

        # Description (wrapped)
        desc_label = ctk.CTkLabel(card, text=desc, font=ctk.CTkFont(size=12), text_color="gray", wraplength=200)
        desc_label.grid(row=2, column=0, padx=10, pady=5)

        # Launch Button
        launch_btn = ctk.CTkButton(card, text="Launch", 
                                   command=lambda m=manifest, p=app_folder: self.launch_subprocess(m, p))
        launch_btn.grid(row=3, column=0, padx=20, pady=(10, 15))

    def launch_subprocess(self, manifest, app_folder):
        import os
        import sys
        import shlex
        import subprocess
        
        # 1. Handle Command Line Arguments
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

        # 2. Identify the Target Script/Executable
        entry_script = app_folder / manifest.get("entry_point", "main.py")
        if not entry_script.exists():
            print(f"Error: Could not find entry point at {entry_script}")
            return

        is_exe = entry_script.suffix.lower() == ".exe"
        is_cli = manifest.get("is_cli", False)
        env = os.environ.copy()

        # 3. Python Environment Handling (Skip for .exe)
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

        # 4. Build and Execute the Command
        try:
            if is_cli:
                if is_exe:
                    # Run the .exe directly
                    cmd_string = f'title {manifest.get("app_name")} & "{entry_script}" -h & echo. & set /p user_args="Enter arguments: " & "{entry_script}" !user_args! & echo. & pause'
                else:
                    # Run via Python
                    cmd_string = f'title {manifest.get("app_name")} & "{python_exe}" "{entry_script}" -h & echo. & set /p user_args="Enter arguments: " & "{python_exe}" "{entry_script}" !user_args! & echo. & pause'
                
                full_command = f'cmd.exe /v:on /c "{cmd_string}"'
                subprocess.Popen(full_command, cwd=str(app_folder), env=env, creationflags=subprocess.CREATE_NEW_CONSOLE)
                print(f"Launched {manifest.get('app_name')} (CLI mode).")
                
            else:
                if is_exe:
                    # GUI .exe launch (e.g., Autopsy, Arsenal Image Mounter)
                    cmd = [str(entry_script)] + args
                else:
                    # GUI Python launch
                    cmd = [str(python_exe), str(entry_script)] + args
                    
                subprocess.Popen(cmd, cwd=str(app_folder), env=env)
                print(f"Launched {manifest.get('app_name')} (Background mode).")
                
        except Exception as e:
            print(f"Failed to launch {manifest.get('app_name')}: {e}")

if __name__ == "__main__":
    app = PythonLauncher()
    app.mainloop()