import sys
import tkinter as tk
from config import load_config, save_config
from setup_window import SetupWindow
from overlay import OverlayButton
from audio_switcher import get_output_devices


def device_exists(device_id):
    """Check if a device ID is still present in the system."""
    if device_id is None:
        return False
    for did, _ in get_output_devices():
        if did == device_id:
            return True
    return False


def needs_setup(config):
    """Return True if setup is needed (missing or invalid device config)."""
    a = config.get("device_a_id")
    b = config.get("device_b_id")
    if not a or not b:
        return True
    if not device_exists(a) or not device_exists(b):
        return True
    return False


def run_setup(parent, config):
    """Show setup dialog and update config. Returns True if user completed setup."""
    setup = SetupWindow(parent=parent, current_config=config)
    result = setup.show()
    if result is None:
        return False
    config["device_a_id"] = result["device_a_id"]
    config["device_b_id"] = result["device_b_id"]
    save_config(config)
    return True


def main():
    config = load_config()

    if needs_setup(config):
        # Show setup as standalone window
        root = tk.Tk()
        root.withdraw()
        if not run_setup(root, config):
            sys.exit(0)
        root.destroy()

    overlay = None

    def on_settings():
        """Re-open settings from the overlay context menu."""
        if overlay:
            run_setup(overlay.root, config)
            overlay.update_config(config)

    def on_exit():
        pass  # cleanup if needed

    overlay = OverlayButton(config, on_settings=on_settings, on_exit=on_exit)
    overlay.run()


if __name__ == "__main__":
    main()
