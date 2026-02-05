import customtkinter as ctk
from tkinter import ttk
import tkinter as tk
import threading
from scanner_core import ScannerCore

# Set theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

class NetworkScannerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("NET.SCANNER // CYBERPUNK.EDITION")
        self.geometry("1000x700")
        self.scanner = ScannerCore()
        
        # Cyberpunk Palette
        self.bg_color = "#050505"
        self.frame_color = "#111111"
        self.neon_cyan = "#00f3ff"
        self.neon_pink = "#ff0055"
        self.neon_green = "#00ff9f"
        self.text_color = "#e0e0e0"
        
        # Fonts
        self.main_font = ("Consolas", 12)
        self.header_font = ("Consolas", 24, "bold")
        self.mono_font = ("Consolas", 11)

        self.configure(fg_color=self.bg_color)

        # Configure Grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color=self.frame_color, corner_radius=0, border_width=2, border_color=self.neon_cyan)
        self.header_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        self.title_label = ctk.CTkLabel(self.header_frame, 
                                      text=">> SYSTEM_READY // NETWORK_SCANNER_V1.0", 
                                      font=self.header_font,
                                      text_color=self.neon_cyan)
        self.title_label.pack(pady=15, padx=20, anchor="w")

        # Controls
        self.controls_frame = ctk.CTkFrame(self, fg_color=self.frame_color, corner_radius=0, border_width=1, border_color=self.neon_pink)
        self.controls_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        self.interfaces = self.scanner.get_interfaces()
        self.interface_names = [f"{iface['name']} ({iface['ip']})" for iface in self.interfaces]
        
        self.interface_var = ctk.StringVar(value=self.interface_names[0] if self.interface_names else "NO_INTERFACES_DETECTED")
        
        self.interface_menu = ctk.CTkOptionMenu(self.controls_frame, 
                                              values=self.interface_names, 
                                              variable=self.interface_var, 
                                              width=350,
                                              height=40,
                                              corner_radius=0,
                                              font=self.main_font,
                                              fg_color="#222222",
                                              text_color=self.neon_cyan,
                                              button_color="#333333",
                                              button_hover_color="#444444",
                                              dropdown_fg_color="#111111",
                                              dropdown_text_color=self.neon_cyan)
        self.interface_menu.pack(side="left", padx=25, pady=25)
        
        self.scan_button = ctk.CTkButton(self.controls_frame, 
                                       text="[ EXECUTE_SCAN ]", 
                                       command=self.start_scan,
                                       width=180,
                                       height=40,
                                       corner_radius=0,
                                       font=self.main_font,
                                       fg_color=self.neon_pink,
                                       hover_color="#cc0044",
                                       text_color="black")
        self.scan_button.pack(side="left", padx=10)
        
        self.progress_bar = ctk.CTkProgressBar(self.controls_frame, 
                                             width=250, 
                                             height=20,
                                             corner_radius=0,
                                             progress_color=self.neon_green,
                                             fg_color="#222222")
        self.progress_bar.set(0)
        self.progress_bar.pack(side="right", padx=25)
        
        self.status_label = ctk.CTkLabel(self.controls_frame, 
                                       text="STATUS: IDLE",
                                       font=self.main_font,
                                       text_color=self.neon_green)
        self.status_label.pack(side="right", padx=10)

        # Results Table
        self.results_frame = ctk.CTkFrame(self, fg_color=self.frame_color, corner_radius=0, border_width=1, border_color="#333333")
        self.results_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Treeview Style
        style = ttk.Style()
        style.theme_use("default")
        
        # Configure Treeview colors
        style.configure("Treeview", 
                        background="#0a0a0a",
                        foreground=self.neon_cyan,
                        rowheight=30, 
                        fieldbackground="#0a0a0a",
                        font=self.mono_font,
                        borderwidth=0)
        
        style.map('Treeview', 
                  background=[('selected', self.neon_pink)], 
                  foreground=[('selected', 'black')])
        
        style.configure("Treeview.Heading", 
                        background="#222222", 
                        foreground=self.neon_green, 
                        font=("Consolas", 11, "bold"),
                        relief="flat")
        
        columns = ("ip", "mac", "os", "ports")
        self.tree = ttk.Treeview(self.results_frame, columns=columns, show="headings", selectmode="browse")
        
        self.tree.heading("ip", text="IP_ADDRESS")
        self.tree.heading("mac", text="MAC_ADDRESS")
        self.tree.heading("os", text="OS_DETECTED")
        self.tree.heading("ports", text="OPEN_PORTS")
        
        self.tree.column("ip", width=180, anchor="center")
        self.tree.column("mac", width=180, anchor="center")
        self.tree.column("os", width=150, anchor="center")
        self.tree.column("ports", width=350, anchor="w")
        
        self.tree.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.results_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Footer
        self.footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.footer_frame.grid(row=3, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.copyright_label = ctk.CTkLabel(self.footer_frame, 
                                          text="DEV: BenD | LINK: www.nbphp.cn", 
                                          font=("Consolas", 10),
                                          text_color="#444444")
        self.copyright_label.pack(side="right")

    def start_scan(self):
        selected_text = self.interface_var.get()
        if not self.interfaces:
            return
            
        # Find selected interface object
        selected_iface = None
        for iface in self.interfaces:
            if f"{iface['name']} ({iface['ip']})" == selected_text:
                selected_iface = iface
                break
        
        if selected_iface:
            self.scan_button.configure(state="disabled", text="[ SCANNING... ]")
            self.progress_bar.set(0)
            self.tree.delete(*self.tree.get_children()) 
            self.status_label.configure(text="STATUS: SCAN_IN_PROGRESS")
            
            thread = threading.Thread(target=self.run_scan_thread, args=(selected_iface,))
            thread.daemon = True
            thread.start()

    def run_scan_thread(self, iface):
        def update_progress(percent, message):
            self.after(0, lambda: self.progress_bar.set(percent / 100))
            self.after(0, lambda: self.status_label.configure(text=f"STATUS: {message.upper()}"))

        try:
            results = self.scanner.full_scan(iface['ip'], iface['name'], update_progress)
            self.after(0, lambda: self.display_results(results))
        except Exception as e:
            self.after(0, lambda: self.status_label.configure(text=f"ERROR: {str(e)}", text_color="red"))
        finally:
            self.after(0, lambda: self.scan_button.configure(state="normal", text="[ EXECUTE_SCAN ]"))

    def display_results(self, results):
        for res in results:
            ports_str = ", ".join(map(str, res['ports'])) if res['ports'] else "NULL"
            self.tree.insert("", "end", values=(res['ip'], res['mac'], res['os'].upper(), ports_str))
        self.status_label.configure(text=f"STATUS: COMPLETE // HOSTS_FOUND: {len(results)}")

if __name__ == "__main__":
    app = NetworkScannerApp()
    app.mainloop()
