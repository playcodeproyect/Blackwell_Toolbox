import os
import sys
import ctypes
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageDraw, ImageOps, ImageEnhance
import windnd
import time
from datetime import datetime
import blackwell_bridge 

# --- PROTOCOLO DE RUTA ÚNICA BLACKWELL ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTION_HUB = os.path.join(BASE_DIR, "Blackwell_Production")
os.makedirs(PRODUCTION_HUB, exist_ok=True)

class BlackwellSuite:
    def __init__(self, root):
        self.root = root
        self.root.title("BLACKWELL MASTER FACTORY v3.7")
        self.root.geometry("800x550")
        self.root.configure(bg="#050505")
        self.root.resizable(False, False)

        self.current_lang = "en" 
        self.translations = {
            "en": { "header": "MASTER FACTORY | CORE: RTX 5070", "main_drop": "DROP YOUR IMAGE HERE\n[A folder with cover and assets will be created]", "status": "FACTORY: {}", "finish": "Production Complete! Open the folder to see assets." },
            "es": { "header": "FÁBRICA MAESTRA | CORE: RTX 5070", "main_drop": "SUELTA TU IMAGEN AQUÍ\n[Se creará la carpeta con portada y todos los activos]", "status": "FÁBRICA: {}", "finish": "¡Producción Completa! Abre la carpeta para ver los archivos." }
        }

        self.setup_ui()
        windnd.hook_dropfiles(self.root, func=self.on_drop)

    def setup_ui(self):
        frame_lang = tk.Frame(self.root, bg="#050505")
        frame_lang.pack(side="top", fill="x", padx=20, pady=10)
        self.lang_var = tk.StringVar(value="en")
        cb_lang = ttk.Combobox(frame_lang, textvariable=self.lang_var, values=["en", "es"], state="readonly", width=5)
        cb_lang.pack(side="left")
        cb_lang.bind("<<ComboboxSelected>>", lambda e: self.update_lang())

        self.lbl_header = tk.Label(self.root, text="", fg="#00FF41", bg="#050505", font=("Consolas", 10, "bold"))
        self.lbl_header.pack(pady=10)

        self.lbl_main = tk.Label(self.root, text="", fg="#00D2FF", bg="#111", font=("Consolas", 14, "bold"), relief="groove", bd=2, width=60, height=12)
        self.lbl_main.pack(pady=20, padx=30)

        self.lbl_status = tk.Label(self.root, text="STATUS: READY", fg="#FFF", bg="#333", font=("Consolas", 9, "bold"))
        self.lbl_status.pack(side="bottom", fill="x")
        self.update_lang()

    def update_lang(self):
        self.current_lang = self.lang_var.get()
        T = self.translations[self.current_lang]
        self.lbl_header.config(text="===============================================================\n{}\n===============================================================".format(T["header"]))
        self.lbl_main.config(text="\n\n" + T["main_drop"] + "\n\n")

    def on_drop(self, files):
        for f in files:
            p = f.decode('utf-8') if isinstance(f, bytes) else f
            if p.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                self.run_master_factory(p)
                time.sleep(1)

    def run_master_factory(self, img_path):
        """Generación de Carpeta + Activos + Portada Estilizada"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            target_folder = os.path.join(PRODUCTION_HUB, f"Project_{timestamp}")
            os.makedirs(target_folder, exist_ok=True)
            
            self.lbl_status.config(text=self.translations[self.current_lang]["status"].format(timestamp), fg="#FFA500")
            self.root.update()

            # Rutas de archivos internos
            cover_ico = os.path.join(target_folder, "folder_cover.ico") # Para la estética de la carpeta
            user_ico = os.path.join(target_folder, "standalone_icon.ico") # Para uso del usuario

            with Image.open(img_path) as img:
                img = img.convert("RGBA")
                
                # 1. ICONO STANDALONE (Cuadrado normal para el usuario)
                icon_img = ImageOps.fit(img, (256, 256), Image.Resampling.LANCZOS)
                icon_img.save(user_ico, format='ICO', sizes=[(256, 256), (64, 64), (32, 32)])
                
                # 2. PORTADA DE CARPETA (Estilo "Folder Mask")
                mask = Image.new('L', (256, 256), 0)
                draw = ImageDraw.Draw(mask)
                draw.rounded_rectangle([15, 70, 110, 120], radius=15, fill=255)
                draw.rounded_rectangle([5, 110, 251, 216], radius=20, fill=255)
                
                folder_ico_img = ImageOps.fit(img, (256, 256), Image.Resampling.LANCZOS)
                folder_ico_img.putalpha(mask)
                folder_ico_img.save(cover_ico, format='ICO', sizes=[(256, 256)])
                
                # 3. OTROS ACTIVOS
                circ = ImageOps.fit(img, (512, 512), Image.Resampling.LANCZOS)
                c_mask = Image.new('L', (512, 512), 0)
                ImageDraw.Draw(c_mask).ellipse((0, 0, 512, 512), fill=255)
                circ.putalpha(c_mask)
                circ.save(os.path.join(target_folder, "logo_circular.png"), "PNG")
                
                ImageOps.fit(img, (1280, 720)).save(os.path.join(target_folder, "banner_16_9.png"))
                
                water = img.copy()
                alpha = ImageEnhance.Brightness(water.getchannel('A')).enhance(0.5)
                water.putalpha(alpha)
                water.save(os.path.join(target_folder, "watermark.png"))

            # --- INYECCIÓN DE PORTADA ---
            ini_path = os.path.join(target_folder, "desktop.ini")
            with open(ini_path, "w", encoding="cp1252") as f:
                f.write(f"[.ShellClassInfo]\r\nIconResource=folder_cover.ico,0\r\n")

            # Atributos: Ocultar archivos de sistema pero dejar visibles los activos del usuario
            ctypes.windll.kernel32.SetFileAttributesW(cover_ico, 0x02 | 0x04) 
            ctypes.windll.kernel32.SetFileAttributesW(ini_path, 0x02 | 0x04) 
            ctypes.windll.kernel32.SetFileAttributesW(target_folder, 128)
            time.sleep(0.2)
            ctypes.windll.kernel32.SetFileAttributesW(target_folder, 0x01) # READONLY para activar la portada
            
            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)

            self.lbl_status.config(text="DONE ✓", fg="#00FF41")
            os.startfile(PRODUCTION_HUB)
            
        except Exception as e:
            messagebox.showerror("FACTORY ERROR", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = BlackwellSuite(root)
    root.mainloop()