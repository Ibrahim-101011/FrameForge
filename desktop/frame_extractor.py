import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import cv2
from PIL import Image

# Configure Modern Dark Theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def format_seconds(seconds: float) -> str:
    mins, secs = divmod(int(seconds), 60)
    hrs, mins = divmod(mins, 60)
    if hrs > 0:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


class FrameForgePro(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("FrameForge Studio — Video Snapshot Extractor")
        self.geometry("880x560")
        self.minsize(820, 520)
        self.configure(fg_color="#0f172a")  # Slate-900 background

        # State Variables
        self.video_path = ""
        self.output_dir = tk.StringVar()
        self.interval_var = tk.StringVar(value="1.0")
        self.start_time_var = tk.StringVar(value="0.0")
        self.end_time_var = tk.StringVar(value="0.0")
        self.format_var = tk.StringVar(value="JPG")
        self.quality_var = tk.IntVar(value=92)
        self.prefix_var = tk.StringVar(value="frame")

        self.video_duration = 0.0
        self.video_fps = 0.0
        self.video_res = "0x0"
        self.is_extracting = False

        self.build_ui()

    def build_ui(self):
        # Grid Layout: Left Sidebar (Controls) + Right Main Panel (Preview & Progress)
        self.grid_columnconfigure(0, weight=0, minsize=340)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ================= LEFT SIDEBAR =================
        sidebar = ctk.CTkFrame(self, fg_color="#1e293b", corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        # App Header
        header = ctk.CTkFrame(sidebar, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 15))

        ctk.CTkLabel(
            header, text="FRAMEFORGE", font=ctk.CTkFont(size=20, weight="bold"), text_color="#38bdf8"
        ).pack(anchor="w")
        ctk.CTkLabel(
            header, text="Precision Video Frame Studio", font=ctk.CTkFont(size=12), text_color="#94a3b8"
        ).pack(anchor="w")

        # Section 1: Interval & Trim
        sec_timing = ctk.CTkFrame(sidebar, fg_color="#0f172a", corner_radius=10)
        sec_timing.pack(fill="x", padx=16, pady=6)

        ctk.CTkLabel(
            sec_timing, text="CAPTURE TIMING", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748b"
        ).pack(anchor="w", padx=14, pady=(10, 6))

        # Interval Row
        row_int = ctk.CTkFrame(sec_timing, fg_color="transparent")
        row_int.pack(fill="x", padx=14, pady=4)
        ctk.CTkLabel(row_int, text="Interval (sec):", font=ctk.CTkFont(size=13)).pack(side="left")
        ctk.CTkEntry(
            row_int, textvariable=self.interval_var, width=90, fg_color="#1e293b", border_color="#334155"
        ).pack(side="right")

        # Start / End Trim Row
        row_trim = ctk.CTkFrame(sec_timing, fg_color="transparent")
        row_trim.pack(fill="x", padx=14, pady=(6, 12))

        ctk.CTkLabel(row_trim, text="Start (s):", font=ctk.CTkFont(size=12), text_color="#cbd5e1").pack(side="left")
        ctk.CTkEntry(
            row_trim, textvariable=self.start_time_var, width=65, fg_color="#1e293b", border_color="#334155"
        ).pack(side="left", padx=(6, 12))

        ctk.CTkLabel(row_trim, text="End (s):", font=ctk.CTkFont(size=12), text_color="#cbd5e1").pack(side="left")
        ctk.CTkEntry(
            row_trim, textvariable=self.end_time_var, width=65, fg_color="#1e293b", border_color="#334155"
        ).pack(side="right")

        # Section 2: Export Settings
        sec_export = ctk.CTkFrame(sidebar, fg_color="#0f172a", corner_radius=10)
        sec_export.pack(fill="x", padx=16, pady=8)

        ctk.CTkLabel(
            sec_export, text="EXPORT SETTINGS", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748b"
        ).pack(anchor="w", padx=14, pady=(10, 6))

        # Format Segmented Button
        row_fmt = ctk.CTkFrame(sec_export, fg_color="transparent")
        row_fmt.pack(fill="x", padx=14, pady=4)
        ctk.CTkLabel(row_fmt, text="Image Format:", font=ctk.CTkFont(size=13)).pack(side="left")
        ctk.CTkSegmentedButton(
            row_fmt, values=["JPG", "PNG"], variable=self.format_var, width=110,
            selected_color="#2563eb", selected_hover_color="#1d4ed8"
        ).pack(side="right")

        # Prefix Row
        row_pre = ctk.CTkFrame(sec_export, fg_color="transparent")
        row_pre.pack(fill="x", padx=14, pady=4)
        ctk.CTkLabel(row_pre, text="File Prefix:", font=ctk.CTkFont(size=13)).pack(side="left")
        ctk.CTkEntry(
            row_pre, textvariable=self.prefix_var, width=110, fg_color="#1e293b", border_color="#334155"
        ).pack(side="right")

        # Quality Slider
        row_qual = ctk.CTkFrame(sec_export, fg_color="transparent")
        row_qual.pack(fill="x", padx=14, pady=(4, 12))
        self.qual_label = ctk.CTkLabel(row_qual, text="JPG Quality: 92%", font=ctk.CTkFont(size=12), text_color="#cbd5e1")
        self.qual_label.pack(anchor="w")
        ctk.CTkSlider(
            row_qual, from_=50, to=100, variable=self.quality_var,
            command=lambda v: self.qual_label.configure(text=f"JPG Quality: {int(v)}%"),
            progress_color="#38bdf8", button_color="#38bdf8"
        ).pack(fill="x", pady=(4, 0))

        # Output Folder Selector
        sec_out = ctk.CTkFrame(sidebar, fg_color="#0f172a", corner_radius=10)
        sec_out.pack(fill="x", padx=16, pady=6)

        ctk.CTkLabel(
            sec_out, text="DESTINATION FOLDER", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748b"
        ).pack(anchor="w", padx=14, pady=(10, 4))

        row_dir = ctk.CTkFrame(sec_out, fg_color="transparent")
        row_dir.pack(fill="x", padx=14, pady=(0, 12))
        ctk.CTkEntry(
            row_dir, textvariable=self.output_dir, placeholder_text="Choose folder...",
            fg_color="#1e293b", border_color="#334155", state="readonly"
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(
            row_dir, text="Browse", width=65, fg_color="#334155", hover_color="#475569", command=self.select_output
        ).pack(side="right")

        # Primary Extract CTA Button
        self.btn_extract = ctk.CTkButton(
            sidebar, text="Extract Snapshots", height=44, font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2563eb", hover_color="#1d4ed8", corner_radius=8, command=self.start_extraction
        )
        self.btn_extract.pack(fill="x", padx=16, pady=(14, 16), side="bottom")

        # ================= RIGHT MAIN WORKSPACE =================
        workspace = ctk.CTkFrame(self, fg_color="transparent")
        workspace.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        workspace.grid_rowconfigure(1, weight=1)
        workspace.grid_columnconfigure(0, weight=1)

        # Top Bar: Load Video Button + File Name
        top_bar = ctk.CTkFrame(workspace, fg_color="#1e293b", corner_radius=10)
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 14))

        ctk.CTkButton(
            top_bar, text="+ Select Video File", height=36, font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#0284c7", hover_color="#0369a1", command=self.select_video
        ).pack(side="left", padx=12, pady=10)

        self.lbl_filename = ctk.CTkLabel(
            top_bar, text="No video loaded", font=ctk.CTkFont(size=13), text_color="#94a3b8"
        )
        self.lbl_filename.pack(side="left", padx=6)

        # Center Video Preview Stage
        preview_card = ctk.CTkFrame(workspace, fg_color="#020617", corner_radius=12, border_width=1, border_color="#1e293b")
        preview_card.grid(row=1, column=0, sticky="nsew")
        preview_card.grid_propagate(False)

        self.preview_label = ctk.CTkLabel(
            preview_card,
            text="Click '+ Select Video File' to load a video\n(MP4, MKV, AVI, MOV, WEBM)",
            font=ctk.CTkFont(size=14), text_color="#475569"
        )
        self.preview_label.place(relx=0.5, rely=0.5, anchor="center")

        # Metadata Strip Below Preview
        meta_bar = ctk.CTkFrame(workspace, fg_color="#1e293b", corner_radius=10)
        meta_bar.grid(row=2, column=0, sticky="ew", pady=(14, 0))

        self.lbl_meta = ctk.CTkLabel(
            meta_bar, text="Resolution: —   |   FPS: —   |   Duration: —",
            font=ctk.CTkFont(size=12), text_color="#94a3b8"
        )
        self.lbl_meta.pack(side="left", padx=14, pady=10)

        self.btn_open_folder = ctk.CTkButton(
            meta_bar, text="Open Output Folder", height=28, font=ctk.CTkFont(size=12),
            fg_color="#334155", hover_color="#475569", state="disabled", command=self.open_output_folder
        )
        self.btn_open_folder.pack(side="right", padx=12, pady=8)

        # Bottom Progress Card
        prog_card = ctk.CTkFrame(workspace, fg_color="#1e293b", corner_radius=10)
        prog_card.grid(row=3, column=0, sticky="ew", pady=(12, 0))

        prog_top = ctk.CTkFrame(prog_card, fg_color="transparent")
        prog_top.pack(fill="x", padx=14, pady=(10, 4))

        self.lbl_status = ctk.CTkLabel(
            prog_top, text="Ready to extract", font=ctk.CTkFont(size=12, weight="bold"), text_color="#e2e8f0"
        )
        self.lbl_status.pack(side="left")

        self.lbl_percent = ctk.CTkLabel(
            prog_top, text="0%", font=ctk.CTkFont(size=12, weight="bold"), text_color="#38bdf8"
        )
        self.lbl_percent.pack(side="right")

        self.progress_bar = ctk.CTkProgressBar(prog_card, height=10, progress_color="#38bdf8", fg_color="#0f172a")
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", padx=14, pady=(0, 12))

    def select_video(self):
        path = filedialog.askopenfilename(
            filetypes=[("Video Files", "*.mp4 *.avi *.mov *.mkv *.webm"), ("All Files", "*.*")]
        )
        if not path:
            return

        cap = cv2.VideoCapture(path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        if fps <= 0 or total_frames <= 0:
            cap.release()
            messagebox.showerror("Invalid Video", "Could not read video properties.")
            return

        self.video_path = path
        self.video_fps = fps
        self.video_duration = total_frames / fps
        self.video_res = f"{width}x{height}"

        # Grab a preview frame at 10% into the video
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(total_frames * 0.1))
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = cap.read()
        cap.release()

        if ret:
            self.display_preview_frame(frame)

        # Update UI labels & default folder
        short_name = os.path.basename(path)
        if len(short_name) > 42:
            short_name = short_name[:39] + "..."
        self.lbl_filename.configure(text=short_name, text_color="#f8fafc")
        self.lbl_meta.configure(
            text=f"Resolution: {self.video_res}   |   FPS: {self.video_fps:.2f}   |   Duration: {format_seconds(self.video_duration)}"
        )

        self.start_time_var.set("0.0")
        self.end_time_var.set(f"{self.video_duration:.1f}")

        if not self.output_dir.get():
            base_name = os.path.splitext(os.path.basename(path))[0]
            default_out = os.path.join(os.path.dirname(path), f"{base_name}_snapshots")
            self.output_dir.set(default_out)

    def display_preview_frame(self, bgr_frame):
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)

        # Fit cleanly inside 460x260 preview box preserving aspect ratio
        max_w, max_h = 460, 260
        pil_img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)

        ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
        self.preview_label.configure(image=ctk_img, text="")
        self.preview_label.image = ctk_img

    def select_output(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_dir.set(folder)

    def open_output_folder(self):
        folder = self.output_dir.get()
        if folder and os.path.exists(folder):
            os.startfile(folder)

    def start_extraction(self):
        if self.is_extracting:
            return
        if not self.video_path or not self.output_dir.get():
            messagebox.showwarning("Missing Information", "Please select a video file and an output folder first.")
            return

        try:
            interval = float(self.interval_var.get())
            start_t = max(0.0, float(self.start_time_var.get()))
            end_t = min(self.video_duration, float(self.end_time_var.get()))
        except ValueError:
            messagebox.showerror("Invalid Input", "Interval, Start, and End times must be valid numbers.")
            return

        if interval <= 0:
            messagebox.showwarning("Invalid Interval", "Interval must be greater than 0 seconds.")
            return
        if start_t >= end_t:
            messagebox.showwarning("Invalid Range", "Start time must be less than End time.")
            return

        self.is_extracting = True
        self.btn_extract.configure(state="disabled", text="Extracting...")
        self.btn_open_folder.configure(state="disabled")
        threading.Thread(
            target=self.run_extraction, args=(interval, start_t, end_t), daemon=True
        ).start()

    def run_extraction(self, interval: float, start_t: float, end_t: float):
        try:
            out_dir = self.output_dir.get()
            os.makedirs(out_dir, exist_ok=True)

            ext = self.format_var.get().lower()
            quality = int(self.quality_var.get())
            prefix = self.prefix_var.get().strip() or "frame"

            cap = cv2.VideoCapture(self.video_path)
            total_span = end_t - start_t
            current_t = start_t
            saved_count = 0

            while current_t <= end_t:
                cap.set(cv2.CAP_PROP_POS_MSEC, current_t * 1000.0)
                ret, frame = cap.read()
                if not ret:
                    break

                filename = os.path.join(out_dir, f"{prefix}_{saved_count + 1:04d}_{current_t:.2f}s.{ext}")
                if ext == "jpg":
                    cv2.imwrite(filename, frame, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
                else:
                    cv2.imwrite(filename, frame)

                saved_count += 1
                progress = min(1.0, (current_t - start_t) / total_span) if total_span > 0 else 1.0

                # Update live preview every 5 frames so extraction stays fast
                if saved_count == 1 or saved_count % 5 == 0:
                    self.after(0, self.display_preview_frame, frame.copy())

                self.after(0, self.update_progress_ui, progress, f"Captured {saved_count} snapshots...")
                current_t += interval

            cap.release()
            self.after(0, self.finish_extraction, saved_count, out_dir)

        except Exception as err:
            self.after(0, lambda: messagebox.showerror("Extraction Error", str(err)))
            self.after(0, self.reset_controls)

    def update_progress_ui(self, progress: float, status_text: str):
        self.progress_bar.set(progress)
        self.lbl_percent.configure(text=f"{int(progress * 100)}%")
        self.lbl_status.configure(text=status_text)

    def finish_extraction(self, count: int, out_dir: str):
        self.progress_bar.set(1.0)
        self.lbl_percent.configure(text="100%")
        self.lbl_status.configure(text=f"Complete! Saved {count} snapshots.")
        self.btn_open_folder.configure(state="normal")
        self.reset_controls()
        messagebox.showinfo("Extraction Complete", f"Successfully saved {count} snapshots to:\n{out_dir}")

    def reset_controls(self):
        self.is_extracting = False
        self.btn_extract.configure(state="normal", text="Extract Snapshots")


if __name__ == "__main__":
    app = FrameForgePro()
    app.mainloop()