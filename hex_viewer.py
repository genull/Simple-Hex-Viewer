import os
import customtkinter as ctk
import tkinter.messagebox as messagebox

class HexViewerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Simple Hex Viewer")
        self.geometry("900x600")

        # Top interactive frame
        self.top_frame = ctk.CTkFrame(self, height=50)
        self.top_frame.pack(fill="x", padx=10, pady=10)

        self.open_btn = ctk.CTkButton(self.top_frame, text="Open File", command=self.open_file)
        self.open_btn.pack(side="left", padx=10, pady=10)

        self.file_label = ctk.CTkLabel(self.top_frame, text="No file selected", anchor="w")
        self.file_label.pack(side="left", padx=10, pady=10, fill="x", expand=True)

        # Main text box for hex dump
        # Using a monospaced font is critical for alignment in a hex viewer
        self.textbox = ctk.CTkTextbox(self, font=("Consolas", 14), wrap="none")
        self.textbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.textbox.configure(state="disabled")

    def open_file(self):
        filepath = ctk.filedialog.askopenfilename(title="Select a file to view")
        if not filepath:
            return

        self.file_label.configure(text=filepath)
        self.textbox.configure(state="normal")
        self.textbox.delete("0.0", "end")

        file_size = os.path.getsize(filepath)
        max_size = 1024 * 1024 # 1 MB

        if file_size > max_size:
            messagebox.showerror(
                "File Too Large", 
                f"File size ({file_size / (1024*1024):.2f} MB) exceeds the 1 MB limit.\n\n"
                "Please select a smaller file to avoid freezing the UI."
            )
            self.file_label.configure(text="No file selected")
            self.textbox.configure(state="disabled")
            return

        # Simple file reading (since it's max 1MB, we can reasonably do it synchronously here)
        self.load_hex(filepath)
        self.textbox.configure(state="disabled")

    def load_hex(self, filepath):
        self.textbox.insert("end", "Loading...\n")
        self.update() # Force UI refresh
        
        try:
            with open(filepath, "rb") as f:
                offset = 0
                lines = []
                while True:
                    chunk = f.read(16)
                    if not chunk:
                        break
                    
                    # 1. Format offset
                    offset_str = f"{offset:08X}"
                    
                    # 2. Format hex string (space separated)
                    hex_str = " ".join(f"{b:02X}" for b in chunk)
                    # Pad to 47 chars (16 * 2 + 15 spaces) so columns align even on short read
                    hex_str = f"{hex_str:<47}"
                    
                    # 3. Format ASCII representation. Replace unprintable chars with '.'
                    ascii_str = "".join(chr(b) if 32 <= b <= 126 else "." for b in chunk)
                    
                    # Combine the final line
                    line = f"{offset_str}  {hex_str}  {ascii_str}\n"
                    lines.append(line)
                    
                    offset += 16

                # Insert all lines efficiently
                self.textbox.delete("0.0", "end")
                self.textbox.insert("end", "".join(lines))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read file:\n{str(e)}")
            self.file_label.configure(text="No file selected")
            self.textbox.delete("0.0", "end")

if __name__ == "__main__":
    app = HexViewerApp()
    app.mainloop()
