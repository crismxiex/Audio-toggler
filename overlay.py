import tkinter as tk
from audio_switcher import set_default_device, get_current_default
from config import save_config


# Emoji labels for the two states
LABEL_A = "\U0001F50A"  # Speaker high volume
LABEL_B = "\U0001F3A7"  # Headphone


class OverlayButton:
    """Floating always-on-top toggle button."""

    def __init__(self, config, on_settings, on_exit):
        self.config = config
        self.on_settings = on_settings
        self.on_exit = on_exit

        # Track which device is currently active (True = A, False = B)
        self.is_device_a = self._detect_current()

        self.root = tk.Tk()
        self.root.title("AudioSwitcher")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.9)

        # Position from config
        x = self.config.get("button_x", 100)
        y = self.config.get("button_y", 100)
        self.root.geometry(f"50x50+{x}+{y}")

        # Make the window background transparent-ish
        self.root.configure(bg="#2d2d2d")

        # Canvas for a round-ish button
        self.canvas = tk.Canvas(
            self.root, width=50, height=50,
            bg="#2d2d2d", highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)

        # Draw circle background
        self.circle = self.canvas.create_oval(
            3, 3, 47, 47, fill="#444444", outline="#666666", width=2
        )

        # Label in center
        self.label = self.canvas.create_text(
            25, 25, text=self._current_label(),
            font=("Segoe UI Emoji", 16), fill="white",
        )

        # Bindings
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

        self._drag_start_x = 0
        self._drag_start_y = 0
        self._dragged = False

        # Context menu
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="Settings", command=self._open_settings)
        self.menu.add_separator()
        self.menu.add_command(label="Exit", command=self._exit)

        self.root.protocol("WM_DELETE_WINDOW", self._exit)

    def _detect_current(self):
        """Check which of the two configured devices is currently default."""
        current = get_current_default()
        if current == self.config.get("device_a_id"):
            return True
        return False

    def _current_label(self):
        return LABEL_A if self.is_device_a else LABEL_B

    def _update_label(self):
        self.canvas.itemconfigure(self.label, text=self._current_label())
        color = "#3a7ebf" if self.is_device_a else "#bf6a3a"
        self.canvas.itemconfigure(self.circle, fill=color)

    def _on_click(self, event):
        self._drag_start_x = event.x_root - self.root.winfo_x()
        self._drag_start_y = event.y_root - self.root.winfo_y()
        self._dragged = False

    def _on_drag(self, event):
        self._dragged = True
        x = event.x_root - self._drag_start_x
        y = event.y_root - self._drag_start_y
        self.root.geometry(f"+{x}+{y}")

    def _on_release(self, event):
        if self._dragged:
            # Save new position
            self.config["button_x"] = self.root.winfo_x()
            self.config["button_y"] = self.root.winfo_y()
            save_config(self.config)
        else:
            self._toggle()

    def _toggle(self):
        """Switch to the other device."""
        if self.is_device_a:
            target_id = self.config.get("device_b_id")
        else:
            target_id = self.config.get("device_a_id")

        if target_id:
            try:
                set_default_device(target_id)
                self.is_device_a = not self.is_device_a
                self._update_label()
            except Exception as e:
                print(f"Failed to switch device: {e}")

    def _on_right_click(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    def _open_settings(self):
        self.on_settings()

    def _exit(self):
        # Save position before exiting
        self.config["button_x"] = self.root.winfo_x()
        self.config["button_y"] = self.root.winfo_y()
        save_config(self.config)
        self.on_exit()
        self.root.destroy()

    def update_config(self, new_config):
        """Called after settings dialog updates the config."""
        self.config.update(new_config)
        self.is_device_a = self._detect_current()
        self._update_label()

    def run(self):
        self._update_label()
        self.root.mainloop()
