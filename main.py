import os
import sys
import time
import ctypes
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import messagebox

CREATE_NO_WINDOW = 0x08000000

def get_file_description(filepath):
    if not os.path.exists(filepath): return ""
    try:
        size = ctypes.windll.version.GetFileVersionInfoSizeW(filepath, None)
        if not size: return ""
        res = ctypes.create_string_buffer(size)
        ctypes.windll.version.GetFileVersionInfoW(filepath, 0, size, res)
        r = ctypes.c_void_p()
        l = ctypes.c_uint()
        ctypes.windll.version.VerQueryValueW(res, '\\VarFileInfo\\Translation', ctypes.byref(r), ctypes.byref(l))
        if not r.value: return ""
        trans = ctypes.cast(r, ctypes.POINTER(ctypes.c_uint16 * 2))
        lang = trans.contents[0]
        codepage = trans.contents[1]
        sub_block = '\\StringFileInfo\\%04x%04x\\FileDescription' % (lang, codepage)
        ctypes.windll.version.VerQueryValueW(res, sub_block, ctypes.byref(r), ctypes.byref(l))
        if l.value: return ctypes.wstring_at(r.value, l.value).rstrip('\x00')
    except Exception: pass
    return ""

class NikiLauncherUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Nikki 暖暖换服")
        self.root.geometry("450x320")
        self.root.configure(bg="#1E1E1E")
        self.root.resizable(False, False)
        
        self.root.withdraw()
        self.center_window()

        self.root_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        self.launcher_exe = os.path.join(self.root_dir, "launcher.exe")
        
        # 先尝试加载窗口图标（修复了参数错误）
        try:
            icon_path = self.get_resource_path("icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)  # 直接传路径，强制生效
        except Exception as e:
            print(f"图标加载失败: {e}")

        # 核心检测区
        if not os.path.exists(self.launcher_exe):
            self.launcher_desc = "未找到启动器文件"
            self.db_name = "InfinityNikki Launcher"
            self.target_dir_name = "InfinityNikki"
            self.launcher_ver_str = "请将工具放在游戏根目录"
            color = "#FF4444" # 红色警告
        else:
            self.launcher_desc = get_file_description(self.launcher_exe)
            if "Global" in self.launcher_desc:
                self.db_name = "InfinityNikkiGlobal Launcher"
                self.target_dir_name = "InfinityNikkiGlobal"
                self.launcher_ver_str = "外服启动器环境"
                color = "#FF69B4" # 粉色
            else:
                self.db_name = "InfinityNikki Launcher"
                self.target_dir_name = "InfinityNikki"
                self.launcher_ver_str = "国服启动器环境"
                color = "#00FF7F" # 绿色

        self.setup_ui(color)
        self.root.deiconify()

    def center_window(self):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"+{(sw-450)//2}+{(sh-320)//2}")

    def setup_ui(self, color):
        tk.Label(self.root, text="Infinity Nikki", font=("微软雅黑", 18, "bold"), bg="#1E1E1E", fg="#00BFFF").pack(pady=(20, 5))
        
        tk.Label(self.root, text=f"当前环境: {self.launcher_desc} ({self.launcher_ver_str})", font=("微软雅黑", 9), bg="#1E1E1E", fg=color).pack(pady=(0, 15))

        btn_frame = tk.Frame(self.root, bg="#1E1E1E")
        btn_frame.pack(fill="both", expand=True, padx=50)
        
        self.btn_cn = self.create_button(btn_frame, "切换并启动 国服 (  CN  )", lambda: self.start_thread("cn"))
        self.btn_cn.pack(fill="x", pady=8)
        
        self.btn_tw = self.create_button(btn_frame, "切换并启动 外服 (Global)", lambda: self.start_thread("tw"))
        self.btn_tw.pack(fill="x", pady=8)

        self.status_label = tk.Label(self.root, text="准备就绪", font=("微软雅黑", 9), bg="#1E1E1E", fg="#888888")
        self.status_label.pack(side="bottom", pady=10)

    def create_button(self, parent, text, command):
        btn = tk.Button(parent, text=text, font=("微软雅黑", 11), bg="#333333", fg="#FFFFFF",
                        relief="flat", cursor="hand2", pady=8, command=command)
        btn.bind("<Enter>", lambda e: btn.config(bg="#00BFFF"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#333333"))
        return btn

    def start_thread(self, region):
        self.btn_cn.config(state="disabled")
        self.btn_tw.config(state="disabled")
        self.status_label.config(text=f"正在准备切换至 {region.upper()} 服...")
        threading.Thread(target=self.run_flow, args=(region,), daemon=True).start()

    def get_resource_path(self, relative_path):
        if hasattr(sys, '_MEIPASS'):
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.join(os.path.abspath("."), relative_path)

    def run_flow(self, region):
        try:
            # 如果没有启动器，直接拦截并给出最清晰的提示
            if not os.path.exists(self.launcher_exe):
                messagebox.showerror("严重错误", 
                    f"未检测到 launcher.exe 文件！\n\n"
                    f"请将【{os.path.basename(sys.argv[0])}】放到以下目录中：\n"
                    f"I:\\InfinityNikki Launcher (国服)\n"
                    f"或者\n"
                    f"I:\\InfinityNikkiGlobal Launcher (外服)\n\n"
                    f"必须和 launcher.exe 放在同一个文件夹里才能运行！")
                self.reset_ui()
                return

            game_folder = os.path.join(self.root_dir, self.target_dir_name)

            if not os.path.exists(game_folder):
                messagebox.showerror("错误", f"未找到启动器对应的游戏目录：\n{game_folder}\n请确认客户端是否完整。")
                self.reset_ui()
                return

            target_exe = os.path.join(game_folder, "InfinityNikki.exe")
            db_path = os.path.join(game_folder, "product.db")

            source_exe = self.get_resource_path(os.path.join(region, "InfinityNikki.exe"))
            if not os.path.exists(source_exe):
                messagebox.showerror("错误", f"找不到内置的 {region.upper()} 服文件！")
                self.reset_ui()
                return

            self.status_label.config(text="正在关闭占用进程...")
            for proc in ["xstarter.exe", "launcher.exe"]:
                subprocess.run(["taskkill", "/f", "/t", "/im", proc], 
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, 
                               creationflags=CREATE_NO_WINDOW)

            self.status_label.config(text="正在替换游戏入口...")
            if os.path.exists(target_exe):
                os.chmod(target_exe, 0o777)
            shutil.copy2(source_exe, target_exe)

            self.status_label.config(text="正在修正启动器配置...")
            self.fix_db(db_path)

            self.status_label.config(text="正在启动游戏...")
            time.sleep(0.5)
            subprocess.Popen([self.launcher_exe], cwd=self.root_dir, creationflags=CREATE_NO_WINDOW)
            self.root.quit()
            
        except Exception as e:
            messagebox.showerror("错误", f"发生异常：\n{str(e)}")
            self.reset_ui()

    def fix_db(self, db_path):
        if not os.path.exists(db_path): return
        old_names = ["InfinityNikkiGlobal Launcher", "InfinityNikki Launcher"]
        try:
            with open(db_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            for old in old_names:
                content = content.replace(old, self.db_name)
            with open(db_path, "w", encoding="utf-8", errors="ignore") as f:
                f.write(content)
        except Exception:
            pass

    def reset_ui(self):
        self.btn_cn.config(state="normal")
        self.btn_tw.config(state="normal")
        self.status_label.config(text="准备就绪")

if __name__ == "__main__":
    if ctypes.windll.shell32.IsUserAnAdmin() == 0:
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 0)
        sys.exit()

    root = tk.Tk()
    app = NikiLauncherUI(root)
    root.mainloop()