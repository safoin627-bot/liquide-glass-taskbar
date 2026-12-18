import ctypes
import tkinter as tk
from tkinter import ttk

user32 = ctypes.windll.user32

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
LWA_ALPHA = 0x02


def set_taskbar_alpha(alpha: int) -> tuple[bool, str]:
    """Attempt to apply layered alpha to Windows Shell_TrayWnd (TranslucentTB concept)."""
    hwnd = user32.FindWindowW("Shell_TrayWnd", None)
    if not hwnd:
        return False, "Shell_TrayWnd not found."

    alpha = max(20, min(255, int(alpha)))
    ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)

    if alpha >= 254:
        # Restore normal taskbar state
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style & ~WS_EX_LAYERED)
        user32.RedrawWindow(hwnd, None, None, 0x0485)
        return True, "Taskbar reset to default."

    if not (ex_style & WS_EX_LAYERED):
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style | WS_EX_LAYERED)

    ok = user32.SetLayeredWindowAttributes(hwnd, 0, alpha, LWA_ALPHA)
    if ok:
        return True, f"Taskbar alpha set to {alpha}/255."
    return False, "Windows blocked layered alpha on this taskbar build."


class LiquidGlassApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Liquid Glass Taskbar (Concept)")
        self.root.geometry("460x270")
        self.root.configure(bg="#0b1020")
        self.root.attributes("-topmost", True)

        # Liquid-glass styled preview card
        card = tk.Canvas(
            root, bg="#0b1020", highlightthickness=0, height=110
        )
        card.pack(fill="x", padx=16, pady=(16, 10))
        self.card = card

        self.glass_alpha = 0.28
        self.card.bind("<Configure>", lambda _e: self._draw_glass_preview())

        # Preset buttons (TranslucentTB-style modes)
        preset_frame = tk.Frame(root, bg="#0b1020")
        preset_frame.pack(fill="x", padx=16, pady=4)

        presets = [
            ("Clear", 95, 0.14),
            ("Liquid Glass", 165, 0.28),
            ("Frosted", 215, 0.48),
            ("Reset", 255, 0.85),
        ]
        for label, alpha, preview_a in presets:
            tk.Button(
                preset_frame,
                text=label,
                bg="#162238",
                fg="#e2e8f0",
                activebackground="#2563eb",
                activeforeground="#ffffff",
                relief="flat",
                padx=10,
                pady=6,
                command=lambda a=alpha, pa=preview_a: self._apply_preset(a, pa),
            ).pack(side="left", expand=True, fill="x", padx=3)

        # Slider
        slider_row = tk.Frame(root, bg="#0b1020")
        slider_row.pack(fill="x", padx=16, pady=(10, 4))

        tk.Label(
            slider_row, text="Opacity", bg="#0b1020", fg="#94a3b8"
        ).pack(side="left")

        self.scale = ttk.Scale(
            slider_row, from_=40, to=255, value=165, command=self._on_slider
        )
        self.scale.pack(side="left", fill="x", expand=True, padx=10)

        self.status = tk.Label(
            root,
            text="Ready. Click a preset to test taskbar alpha + glass preview.",
            bg="#0b1020",
            fg="#38bdf8",
            wraplength=420,
            justify="left",
        )
        self.status.pack(fill="x", padx=16, pady=(6, 12))

        self._draw_glass_preview()

    def _draw_glass_preview(self) -> None:
        w = max(120, self.card.winfo_width())
        h = max(80, self.card.winfo_height())
        self.card.delete("all")

        # Background gradient-like bands
        self.card.create_rectangle(0, 0, w, h, fill="#1d4ed8", outline="")
        self.card.create_oval(-30, -20, w * 0.55, h * 1.4, fill="#06b6d4", outline="")
        self.card.create_oval(w * 0.45, -30, w + 40, h * 1.2, fill="#7c3aed", outline="")

        # Glass pill bar
        pad_x, pad_y = 18, 22
        x1, y1, x2, y2 = pad_x, pad_y, w - pad_x, h - pad_y
        fill_hex = "#cbd5e1" if self.glass_alpha > 0.4 else "#93c5fd"
        self.card.create_rectangle(
            x1, y1, x2, y2, fill=fill_hex, stipple="gray50", outline="#e0f2fe", width=2
        )
        self.card.create_text(
            (x1 + x2) / 2,
            (y1 + y2) / 2,
            text="TRANSLUCENT LIQUID GLASS BAR",
            fill="#ffffff",
            font=("Segoe UI", 11, "bold"),
        )

    def _apply_preset(self, alpha: int, preview_alpha: float) -> None:
        self.scale.set(alpha)
        self.glass_alpha = preview_alpha
        self._draw_glass_preview()
        ok, msg = set_taskbar_alpha(alpha)
        self.status.config(text=msg, fg="#38bdf8" if ok else "#f59e0b")

    def _on_slider(self, value: str) -> None:
        alpha = int(float(value))
        self.glass_alpha = max(0.12, min(0.9, alpha / 255.0))
        self._draw_glass_preview()
        ok, msg = set_taskbar_alpha(alpha)
        self.status.config(text=msg, fg="#38bdf8" if ok else "#f59e0b")


def main() -> None:
    root = tk.Tk()
    LiquidGlassApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
