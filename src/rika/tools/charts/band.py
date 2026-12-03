from PIL import Image
from tkinter import font
import ctypes
import io
import sys
import threading
import tkinter as tk
from rika.compat.win32 import IS_WINDOWS
from rika.compat.win32 import win32api
from rika.compat.win32 import win32clipboard
from rika.compat.win32 import win32con
from rika.compat.win32 import win32gui
from rika.compat.win32 import win32ui
from rika.config import THEME_COLOR


def bandChart(title, data, title_x_axis, title_y_axis, x_pos=100, y_pos=100):
    """
    Crée et affiche un diagramme en barres interactif.
    La taille s'adapte automatiquement au nombre de barres et à la longueur des labels.
    Non-bloquant : s'exécute dans un thread séparé et retourne immédiatement.

    Raccourcis clavier (widget en focus) :
        Ctrl+C  -> copie une capture PNG transparent dans le presse-papiers
        Ctrl+X  -> idem + ferme le widget
    """

    def _run():
        # ── Calcul automatique des dimensions ────────────────────────────────
        # Fenêtre temporaire pour mesurer les polices avant de créer le widget
        _tmp        = tk.Tk()
        _tmp.withdraw()
        _label_font = font.Font(family='Helvetica', size=10)
        _title_font = font.Font(family='Helvetica', size=14, weight='bold')

        max_label_w = max(_label_font.measure(str(k)) for k in data.keys())
        title_w     = _title_font.measure(title)
        max_val_tmp = max(data.values())
        y_max_tmp   = (int(max_val_tmp * 2) + 1) / 2.0
        grad_w      = max(_label_font.measure(f"{i * y_max_tmp / 5:.2f}") for i in range(6))
        _tmp.destroy()

        TITLE_BAR_H   = 24
        MARGIN_LEFT   = int(grad_w) + 30
        MARGIN_RIGHT  = 20
        MARGIN_TOP    = 60 + TITLE_BAR_H
        MARGIN_BOTTOM = max(50, int(max_label_w) + 20)

        # Largeur par barre : basée sur le label le plus long, entre 60 et 120 px
        BAR_SLOT = max(60, min(120, int(max_label_w) + 20))
        chart_w  = BAR_SLOT * len(data)
        chart_w  = max(chart_w, int(title_w) + 40)

        WIN_W = MARGIN_LEFT + chart_w + MARGIN_RIGHT
        WIN_H = 420

        # ── Fenêtre fantôme (porte l'icône taskbar) ───────────────────────────
        # overrideredirect supprime l'icône taskbar ET bloque ImageGrab.
        # Solution : une fenêtre parent native (avec décoration) minuscule,
        # cachée hors écran, qui porte le titre et l'icône dans la taskbar.
        ghost = tk.Tk()
        ghost.title(title)
        ghost.geometry(f"1x1+-32000+-32000")   # hors écran
        ghost.resizable(False, False)
        # On la rend invisible visuellement mais elle reste dans la taskbar
        ghost.attributes('-alpha', 0.01)        # quasi transparent
        ghost.configure(bg='black')

        # ── Fenêtre principale (widget flottant) ──────────────────────────────
        root = tk.Toplevel(ghost)
        root.title(title)
        root.geometry(f"{WIN_W}x{WIN_H}+{x_pos}+{y_pos}")
        root.configure(bg='black')
        root.overrideredirect(True)
        root.transient(ghost)   # lie les deux fenêtres

        # ── Drag ─────────────────────────────────────────────────────────────
        drag_state = {"x": 0, "y": 0, "dragging": False}

        def on_drag_start(event):
            drag_state["x"] = event.x_root
            drag_state["y"] = event.y_root
            drag_state["dragging"] = True

        def on_drag_motion(event):
            if not drag_state["dragging"]:
                return
            dx = event.x_root - drag_state["x"]
            dy = event.y_root - drag_state["y"]
            drag_state["x"] = event.x_root
            drag_state["y"] = event.y_root
            root.geometry(f"+{root.winfo_x() + dx}+{root.winfo_y() + dy}")

        def on_drag_stop(event):
            drag_state["dragging"] = False

        # ── Win32 : transparence couleur-clé ──────────────────────────────────
        root.update_idletasks()
        hwnd = root.winfo_id()
        ghost_hwnd = ghost.winfo_id()

        if sys.platform.startswith('win'):
            # Fenêtre principale : transparence + toolwindow (pas dans taskbar)
            style_ex = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
            style_ex = (style_ex | win32con.WS_EX_LAYERED | win32con.WS_EX_TOOLWINDOW) \
                       & ~win32con.WS_EX_APPWINDOW
            win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, style_ex)
            win32gui.SetLayeredWindowAttributes(
                hwnd, win32api.RGB(0, 0, 0), 0, win32con.LWA_COLORKEY
            )

            # Fenêtre fantôme : forcer APPWINDOW pour avoir l'icône taskbar
            ghost_style = win32gui.GetWindowLong(ghost_hwnd, win32con.GWL_EXSTYLE)
            ghost_style = (ghost_style | win32con.WS_EX_APPWINDOW) \
                          & ~win32con.WS_EX_TOOLWINDOW
            win32gui.SetWindowLong(ghost_hwnd, win32con.GWL_EXSTYLE, ghost_style)
            win32gui.ShowWindow(ghost_hwnd, win32con.SW_HIDE)
            win32gui.ShowWindow(ghost_hwnd, win32con.SW_SHOW)

        def bring_to_front(event=None):
            """Remet le widget au premier plan (clic sur icône taskbar)."""
            try:
                root.lift()
                root.focus_force()
                win32gui.SetWindowPos(
                    hwnd, win32con.HWND_TOP, 0, 0, 0, 0,
                    win32con.SWP_NOMOVE | win32con.SWP_NOSIZE
                )
            except Exception:
                pass

        # Clic sur l'icône taskbar -> ghost reçoit <Map> ou <FocusIn>
        ghost.bind("<Map>", bring_to_front)
        ghost.bind("<FocusIn>", bring_to_front)

        def close_all():
            root.destroy()
            ghost.destroy()

        # ── Canvas ────────────────────────────────────────────────────────────
        canvas = tk.Canvas(root, width=WIN_W, height=WIN_H, bg='black', highlightthickness=0)
        canvas.pack(fill='both', expand=True)

        # ── Barre de titre (drag handle) ──────────────────────────────────────
        TITLE_BAR_H = 24
        title_bar = canvas.create_rectangle(
            0, 0, WIN_W, TITLE_BAR_H,
            fill='#1a1a1a', outline='#333333', width=1
        )
        title_bar_label = canvas.create_text(
            WIN_W / 2, TITLE_BAR_H / 2,
            text=title, fill="#AAAAAA",
            font=font.Font(family='Helvetica', size=9)
        )

        for item in (title_bar, title_bar_label):
            canvas.tag_bind(item, "<ButtonPress-1>",  on_drag_start)
            canvas.tag_bind(item, "<B1-Motion>",       on_drag_motion)
            canvas.tag_bind(item, "<ButtonRelease-1>", on_drag_stop)

        # ── Bouton X ──────────────────────────────────────────────────────────
        CLOSE_SIZE = 18
        CLOSE_X    = WIN_W - CLOSE_SIZE - 4
        CLOSE_Y    = 3
        close_btn  = canvas.create_rectangle(
            CLOSE_X, CLOSE_Y,
            CLOSE_X + CLOSE_SIZE, CLOSE_Y + CLOSE_SIZE,
            fill='#cc3333', outline='', width=0
        )
        canvas.create_text(
            CLOSE_X + CLOSE_SIZE / 2, CLOSE_Y + CLOSE_SIZE / 2,
            text="X", fill="white",
            font=font.Font(family='Helvetica', size=9, weight='bold')
        )

        def on_click(event):
            if (CLOSE_X <= event.x <= CLOSE_X + CLOSE_SIZE and
                    CLOSE_Y <= event.y <= CLOSE_Y + CLOSE_SIZE):
                close_all()

        def on_hover(event):
            inside = (CLOSE_X <= event.x <= CLOSE_X + CLOSE_SIZE and
                      CLOSE_Y <= event.y <= CLOSE_Y + CLOSE_SIZE)
            canvas.itemconfig(close_btn, fill='#ff5555' if inside else '#cc3333')

        canvas.bind("<ButtonPress-1>", on_click)
        canvas.bind("<Motion>", on_hover)

        # ── Marges graphique (déjà calculées plus haut) ───────────────────────
        chart_width  = WIN_W - MARGIN_LEFT - MARGIN_RIGHT
        chart_height = WIN_H - MARGIN_TOP  - MARGIN_BOTTOM

        canvas.create_line(MARGIN_LEFT, MARGIN_TOP,
                           MARGIN_LEFT, WIN_H - MARGIN_BOTTOM,
                           fill="#FFFFFF", width=2)
        canvas.create_line(MARGIN_LEFT, WIN_H - MARGIN_BOTTOM,
                           WIN_W - MARGIN_RIGHT, WIN_H - MARGIN_BOTTOM,
                           fill="#FFFFFF", width=2)

        title_font    = font.Font(family='Helvetica', size=14, weight='bold')
        label_font    = font.Font(family='Helvetica', size=10)
        chart_title_y = TITLE_BAR_H + (MARGIN_TOP - TITLE_BAR_H) / 2

        canvas.create_text(WIN_W / 2, chart_title_y,
                           text=title, fill="#FFFFFF", font=title_font)
        canvas.create_text(WIN_W / 2, WIN_H - MARGIN_BOTTOM / 3,
                           text=title_x_axis, fill="#FFFFFF", font=label_font)
        canvas.create_text(MARGIN_LEFT / 3, WIN_H / 2,
                           text=title_y_axis, fill="#FFFFFF", font=label_font, angle=90)

        max_val = max(data.values())
        y_max   = (int(max_val * 2) + 1) / 2.0
        step    = y_max / 5
        for i in range(6):
            y_val = i * step
            y = MARGIN_TOP + chart_height - (y_val / y_max) * chart_height
            canvas.create_line(MARGIN_LEFT - 5, y, MARGIN_LEFT, y, fill="#FFFFFF", width=1)
            canvas.create_text(MARGIN_LEFT - 10, y,
                               text=f"{y_val:.2f}", fill="#FFFFFF",
                               font=label_font, anchor='e')

        # ── Barres ────────────────────────────────────────────────────────────
        num_bars    = len(data)
        bar_spacing = BAR_SLOT          # 1 slot par barre, déjà calculé
        bar_width   = bar_spacing * 0.6
        bars        = []

        for idx, (label, value) in enumerate(data.items()):
            x_center = MARGIN_LEFT + bar_spacing * (idx + 0.5)
            x0, x1   = x_center - bar_width / 2, x_center + bar_width / 2
            rect_id  = canvas.create_rectangle(
                x0, WIN_H - MARGIN_BOTTOM,
                x1, WIN_H - MARGIN_BOTTOM,
                fill='#{:02x}{:02x}{:02x}'.format(*THEME_COLOR),
                width=0
            )
            bars.append((rect_id, value))
            canvas.create_text(x_center, WIN_H - MARGIN_BOTTOM + 15,
                               text=label, fill="#FFFFFF",
                               font=label_font, anchor='n')

        # ── Capture PNG transparent via PrintWindow (Win32) ──────────────────
        def capture_transparent_png():
            """
            Utilise PrintWindow() pour rendre la fenêtre dans un bitmap GDI,
            même si elle est derrière d'autres fenêtres ou overrideredirect.
            Aucune dépendance à Ghostscript.
            Le fond noir (couleur-clé) devient transparent.
            """
            root.update_idletasks()

            # Créer un DC compatible et un bitmap de la taille de la fenêtre
            hwnd_dc  = win32gui.GetWindowDC(hwnd)
            mfc_dc   = win32ui.CreateDCFromHandle(hwnd_dc)
            save_dc  = mfc_dc.CreateCompatibleDC()
            bmp      = win32ui.CreateBitmap()
            bmp.CreateCompatibleBitmap(mfc_dc, WIN_W, WIN_H)
            save_dc.SelectObject(bmp)

            # PrintWindow : demande à la fenêtre de se dessiner dans le DC
            # PW_RENDERFULLCONTENT (0x2) force le rendu complet sous Win8+
            PW_RENDERFULLCONTENT = 0x2
            ctypes.windll.user32.PrintWindow(hwnd, save_dc.GetSafeHdc(), PW_RENDERFULLCONTENT)

            # Convertir le bitmap GDI en image Pillow
            bmp_info = bmp.GetInfo()
            bmp_bits = bmp.GetBitmapBits(True)
            img = Image.frombuffer(
                'RGB',
                (bmp_info['bmWidth'], bmp_info['bmHeight']),
                bmp_bits, 'raw', 'BGRX', 0, 1
            ).convert("RGBA")

            # Libérer les ressources GDI
            win32gui.DeleteObject(bmp.GetHandle())
            save_dc.DeleteDC()
            mfc_dc.DeleteDC()
            win32gui.ReleaseDC(hwnd, hwnd_dc)

            # Remplacer les pixels noirs (fond couleur-clé) par transparent
            pixels   = img.load()
            w, h     = img.size
            TOLERANCE = 15
            for py in range(h):
                for px in range(w):
                    r, g, b, a = pixels[px, py]
                    if r <= TOLERANCE and g <= TOLERANCE and b <= TOLERANCE:
                        pixels[px, py] = (0, 0, 0, 0)
            return img

        def copy_to_clipboard(img):
            """
            Copie en deux formats :
              PNG  -> préserve la transparence (Discord, Slack, navigateurs)
              DIB  -> compatibilité (Word, Paint, etc.)
            """
            png_buf = io.BytesIO()
            img.save(png_buf, format="PNG")
            png_data = png_buf.getvalue()

            CF_PNG = win32clipboard.RegisterClipboardFormat("PNG")

            dib_buf = io.BytesIO()
            bg = Image.new("RGB", img.size, (0, 0, 0))
            bg.paste(img, mask=img.split()[3])
            bg.save(dib_buf, format="BMP")
            dib_data = dib_buf.getvalue()[14:]

            win32clipboard.OpenClipboard()
            try:
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardData(CF_PNG, png_data)
                win32clipboard.SetClipboardData(win32con.CF_DIB, dib_data)
            finally:
                win32clipboard.CloseClipboard()

        def on_ctrl_c(event=None):
            if not IS_WINDOWS:  # capture GDI et presse-papiers : Windows uniquement
                return
            img = capture_transparent_png()
            copy_to_clipboard(img)

        def on_ctrl_x(event=None):
            if not IS_WINDOWS:
                root.after(50, close_all)
                return
            img = capture_transparent_png()
            copy_to_clipboard(img)
            root.after(50, close_all)

        root.bind("<Control-c>", on_ctrl_c)
        root.bind("<Control-x>", on_ctrl_x)
        ghost.bind("<Control-c>", on_ctrl_c)
        ghost.bind("<Control-x>", on_ctrl_x)

        # ── Animation (easing exponentiel) ────────────────────────────────────
        DELAY_MS        = 16
        EASE            = 0.08
        THRESHOLD       = 0.5
        current_heights = [0.0] * len(bars)

        def animate():
            done = True
            for i, (rect_id, target_val) in enumerate(bars):
                target_h = (target_val / y_max) * chart_height
                diff     = target_h - current_heights[i]
                if abs(diff) < THRESHOLD:
                    current_heights[i] = target_h
                else:
                    current_heights[i] += diff * EASE
                    done = False
                y_top  = MARGIN_TOP + chart_height - current_heights[i]
                coords = canvas.coords(rect_id)
                canvas.coords(rect_id, coords[0], y_top, coords[2], WIN_H - MARGIN_BOTTOM)
            if not done:
                root.after(DELAY_MS, animate)

        root.after(200, animate)
        ghost.mainloop()

    threading.Thread(target=_run, daemon=True).start()

