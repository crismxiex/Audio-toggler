import tkinter as tk
from tkinter import ttk, messagebox
from audio_switcher import get_output_devices


class SetupWindow:
    """Modal dialog to pick Device A and Device B."""

    def __init__(self, parent=None, current_config=None):
        self.result = None
        self.devices = get_output_devices()

        if not self.devices:
            messagebox.showerror("Error", "No audio output devices found.")
            return

        self.win = tk.Toplevel(parent) if parent else tk.Tk()
        self.win.title("Audio Switcher - Setup")
        self.win.resizable(False, False)
        self.win.attributes("-topmost", True)
        self.win.grab_set()

        device_names = [name for _, name in self.devices]

        # Device A
        frame_a = ttk.LabelFrame(self.win, text="Device A (e.g. Speakers)", padding=10)
        frame_a.pack(padx=15, pady=(15, 5), fill="x")
        self.combo_a = ttk.Combobox(frame_a, values=device_names, state="readonly", width=45)
        self.combo_a.pack()

        # Device B
        frame_b = ttk.LabelFrame(self.win, text="Device B (e.g. Headphones)", padding=10)
        frame_b.pack(padx=15, pady=5, fill="x")
        self.combo_b = ttk.Combobox(frame_b, values=device_names, state="readonly", width=45)
        self.combo_b.pack()

        # Pre-select from current config
        if current_config:
            self._preselect(self.combo_a, current_config.get("device_a_id"))
            self._preselect(self.combo_b, current_config.get("device_b_id"))

        # OK / Cancel buttons
        btn_frame = ttk.Frame(self.win)
        btn_frame.pack(padx=15, pady=15, fill="x")
        ttk.Button(btn_frame, text="OK", command=self._on_ok).pack(side="right", padx=(5, 0))
        ttk.Button(btn_frame, text="Cancel", command=self._on_cancel).pack(side="right")

        # Center window on screen
        self.win.update_idletasks()
        w = self.win.winfo_width()
        h = self.win.winfo_height()
        x = (self.win.winfo_screenwidth() // 2) - (w // 2)
        y = (self.win.winfo_screenheight() // 2) - (h // 2)
        self.win.geometry(f"+{x}+{y}")

        self.win.protocol("WM_DELETE_WINDOW", self._on_cancel)

    def _preselect(self, combo, device_id):
        if device_id is None:
            return
        for i, (did, _) in enumerate(self.devices):
            if did == device_id:
                combo.current(i)
                return

    def _on_ok(self):
        idx_a = self.combo_a.current()
        idx_b = self.combo_b.current()
        if idx_a < 0 or idx_b < 0:
            messagebox.showwarning("Warning", "Please select both devices.", parent=self.win)
            return
        if idx_a == idx_b:
            messagebox.showwarning("Warning", "Please select two different devices.", parent=self.win)
            return
        self.result = {
            "device_a_id": self.devices[idx_a][0],
            "device_a_name": self.devices[idx_a][1],
            "device_b_id": self.devices[idx_b][0],
            "device_b_name": self.devices[idx_b][1],
        }
        self.win.destroy()

    def _on_cancel(self):
        self.result = None
        self.win.destroy()

    def show(self):
        """Block until the user closes the dialog, then return the result."""
        self.win.wait_window()
        return self.result
