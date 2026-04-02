import shutil
import hashlib
import logging
from os import path
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
# -------------------- Logging --------------------
logging.basicConfig(
    filename='App.log',
    level=logging.INFO,
    format = "%(asctime)s  [%(levelname)s] %(message)s", 
)
# -------------------- Helpers -------------------
def hash_file(path):
    hasher = hashlib.md5()
    with open(path, 'rb') as f:
        while chunk := f.read(1030 * 1024):
            hasher.update(chunk)
    return hasher.hexdigest()


def get_category(file_path):
    ext = file_path.suffix.lower()
    categories = {

        'Images': ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg'],
        'Videos': ['.mp4', '.mkv', '.avi'],
        'Documents': ['.pdf', '.docx', '.txt'],
        'Audio': ['.mp3', '.wav'],
        'Archives': ['.zip', '.rar', '.7z'],
        'Code': ['.py', '.js', '.html', '.css' , '.java', '.c' ]
    }
    for category, extensions in categories.items():
        if ext in extensions:
            return category
    return 'Others'
#-------------------- Fuctionality Core ----------------------
class GFOr:
    def __init__(self, source, destination, mode):
        self.source = Path(source)
        self.destination = Path(destination)
        self.mode = mode
        self.hashes = {}

    def organize(self, progress_callback=None):
        files = list(self.source.rglob('*'))
        total = len(files)

        for i, file in enumerate(files):
            if file.is_file():
                try:
                    self.process_file(file)
                except Exception as e:
                    logging.error(f"Error: {file} -> {e}")

            if progress_callback:
                progress_callback(i + 1, total)

    def process_file(self, file_path):
        file_hash = hash_file(file_path)

        if file_hash in self.hashes:
            dup_folder = self.destination / 'Duplicates'
            dup_folder.mkdir(parents=True, exist_ok=True)
            shutil.move(str(file_path), dup_folder / file_path.name)
            return
        else:
            self.hashes[file_hash] = file_path

        if self.mode == 'type':
            folder = get_category(file_path)
        elif self.mode == 'date':
            ts = datetime.fromtimestamp(file_path.stat().st_mtime)
            folder = f"{ts.year}/{ts.month:02d}"
        elif self.mode == 'size':
            size = file_path.stat().st_size  # size in bytes
            if size < 1_000_000:  # <1 MB
                folder = 'Tiny'
            elif size < 100_000_000:  # 1 MB - 100 MB
                folder = 'Small'
            elif size < 1_000_000_000:  # 100 MB - 1 GB
                folder = 'Medium'
            elif size < 10_000_000_000:  # 1 GB - 10 GB
                folder = 'Large'
            else:  # >10 GB
                folder = 'Huge'


        target_dir = self.destination / folder
        target_dir.mkdir(parents=True, exist_ok=True)

        shutil.move(str(file_path), target_dir / file_path.name)

# -------------------- GUI --------------------
#File Organizer GUI

#stands for FOG 

class GFO_GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("GFO")
        self.root.geometry("600x300")

        # General Source

        self.source = tk.StringVar()
        self.destination = tk.StringVar()
        self.mode = tk.StringVar(value='type')

        self.build_ui()

    def build_ui(self):  # FIXED INDENT
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Source Folder:").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.source).pack(fill="x")
        ttk.Button(frame,text="Browse",command=self.browse_source).pack()

        ttk.Label(frame, text="Destination Folder:").pack(anchor='w', pady=(10,0))
        ttk.Entry(frame, textvariable=self.destination).pack(fill='x')
        ttk.Button(frame, text="Browse", command=self.browse_destination).pack()

        ttk.Label(frame, text="Mode:").pack(anchor='w', pady=(10,0))
        ttk.Combobox(frame, textvariable=self.mode, values=['type','date','size']).pack(fill='x')

        self.progress = ttk.Progressbar(frame, length = 300)
        self.progress.pack(pady=10)
        ttk.Button(frame, text="Start Organizing", command=self.start).pack(pady=10)

    def browse_source(self):
        path = filedialog.askdirectory()
        if path:
            self.source.set(path)

    def browse_destination(self):
        path = filedialog.askdirectory()
        if path:
            self.destination.set(path)

    def update_progress(self, current, total):
        self.progress['value'] = (current / total) * 100
        self.root.update_idletasks()

    def start(self):
        if not self.source.get() or not self.destination.get():
            messagebox.showerror("Error", "Select both folders")
            return

        organizer = GFOr(  # FIXED WRONG CLASS
            self.source.get(),
            self.destination.get(),
            self.mode.get()
        )

        organizer.organize(self.update_progress)
        messagebox.showinfo("Done", "Files organized successfully")


if __name__ == '__main__':  # FIXED INDENT
    root = tk.Tk()
    app = GFO_GUI(root)
    root.mainloop()