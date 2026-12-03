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


def lineChart(title, data, title_x_axis, title_y_axis, x_pos=100, y_pos=100):
    """
    Diagramme à ligne brisée interactif.
    data = {label_x: valeur, ...} — points dans l'ordre d'insertion.
    Non-bloquant. Ctrl+C = copie PNG transparent, Ctrl+X = copie + ferme.
    """

    def _run():

        # ── Mesure des polices pour dimensionner la fenêtre ──────────────────
        _tmp        = tk.Tk()
        _tmp.withdraw()
        _lf  = font.Font(family='Helvetica', size=10)
        _tf  = font.Font(family='Helvetica', size=14, weight='bold')

        max_label_w = max(_lf.measure(str(k)) for k in data.keys())
        title_w     = _tf.measure(title)
        min_val     = min(data.values())
        max_val     = max(data.values())

        # Calcul de l'échelle Y (même logique que bandChart)
        val_range   = max_val - min_val if max_val != min_val else max_val
        raw_top     = max_val + val_range * 0.1
        y_max       = (int(raw_top * 2) + 1) / 2.0
        y_min       = min(0.0, min_val)
        grad_w      = max(_lf.measure(f"{y_min + i * (y_max - y_min) / 5:.2f}") for i in range(6))
        _tmp.destroy()

        TITLE_BAR_H   = 24
        MARGIN_LEFT   = int(grad_w) + 30
        MARGIN_RIGHT  = max(int(max_label_w) // 2 + 10, 20)  # dernière étiquette X peut dépasser
        MARGIN_TOP    = 60 + TITLE_BAR_H
        MARGIN_BOTTOM = max(50, int(max_label_w) + 20)

        PT_SLOT = max(60, min(120, int(max_label_w) + 20))
        chart_w = PT_SLOT * len(data)
        chart_w = max(chart_w, int(title_w) + 40)

        WIN_W = MARGIN_LEFT + chart_w + MARGIN_RIGHT
        WIN_H = 420

        # ── Fenêtre fantôme (icône taskbar) ───────────────────────────────────
        ghost = tk.Tk()
        ghost.title(title)
        ghost.geometry("1x1+-32000+-32000")
        ghost.resizable(False, False)
        ghost.attributes('-alpha', 0.01)
        ghost.configure(bg='black')

        root = tk.Toplevel(ghost)
        root.title(title)
        root.geometry(f"{WIN_W}x{WIN_H}+{x_pos}+{y_pos}")
        root.configure(bg='black')
        root.overrideredirect(True)
        root.transient(ghost)

        # ── Drag ──────────────────────────────────────────────────────────────
        drag_state = {"x": 0, "y": 0, "dragging": False}

        def on_drag_start(e):
            drag_state["x"] = e.x_root
            drag_state["y"] = e.y_root
            drag_state["dragging"] = True

        def on_drag_motion(e):
            if not drag_state["dragging"]:
                return
            dx = e.x_root - drag_state["x"]
            dy = e.y_root - drag_state["y"]
            drag_state["x"] = e.x_root
            drag_state["y"] = e.y_root
            root.geometry(f"+{root.winfo_x() + dx}+{root.winfo_y() + dy}")

        def on_drag_stop(e):
            drag_state["dragging"] = False

        # ── Win32 ─────────────────────────────────────────────────────────────
        root.update_idletasks()
        hwnd       = root.winfo_id()
        ghost_hwnd = ghost.winfo_id()

        if sys.platform.startswith('win'):
            sx = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
            sx = (sx | win32con.WS_EX_LAYERED | win32con.WS_EX_TOOLWINDOW) \
                 & ~win32con.WS_EX_APPWINDOW
            win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, sx)
            win32gui.SetLayeredWindowAttributes(
                hwnd, win32api.RGB(0, 0, 0), 0, win32con.LWA_COLORKEY)

            gx = win32gui.GetWindowLong(ghost_hwnd, win32con.GWL_EXSTYLE)
            gx = (gx | win32con.WS_EX_APPWINDOW) & ~win32con.WS_EX_TOOLWINDOW
            win32gui.SetWindowLong(ghost_hwnd, win32con.GWL_EXSTYLE, gx)
            win32gui.ShowWindow(ghost_hwnd, win32con.SW_HIDE)
            win32gui.ShowWindow(ghost_hwnd, win32con.SW_SHOW)

        def bring_to_front(e=None):
            try:
                root.lift(); root.focus_force()
                win32gui.SetWindowPos(hwnd, win32con.HWND_TOP, 0, 0, 0, 0,
                    win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
            except Exception:
                pass

        ghost.bind("<Map>",      bring_to_front)
        ghost.bind("<FocusIn>",  bring_to_front)

        def close_all():
            root.destroy()
            ghost.destroy()

        # ── Canvas ────────────────────────────────────────────────────────────
        canvas = tk.Canvas(root, width=WIN_W, height=WIN_H,
                           bg='black', highlightthickness=0)
        canvas.pack(fill='both', expand=True)

        # ── Barre de titre ────────────────────────────────────────────────────
        tb  = canvas.create_rectangle(0, 0, WIN_W, TITLE_BAR_H,
                                      fill='#1a1a1a', outline='#333333', width=1)
        tbl = canvas.create_text(WIN_W / 2, TITLE_BAR_H / 2, text=title,
                                 fill="#AAAAAA",
                                 font=font.Font(family='Helvetica', size=9))
        for item in (tb, tbl):
            canvas.tag_bind(item, "<ButtonPress-1>",  on_drag_start)
            canvas.tag_bind(item, "<B1-Motion>",       on_drag_motion)
            canvas.tag_bind(item, "<ButtonRelease-1>", on_drag_stop)

        # ── Bouton X ──────────────────────────────────────────────────────────
        CS = 18
        CX_btn = WIN_W - CS - 4
        CY_btn = 3
        cb = canvas.create_rectangle(CX_btn, CY_btn, CX_btn + CS, CY_btn + CS,
                                     fill='#cc3333', outline='', width=0)
        canvas.create_text(CX_btn + CS / 2, CY_btn + CS / 2, text="X",
                           fill="white",
                           font=font.Font(family='Helvetica', size=9, weight='bold'))

        def on_click(e):
            if CX_btn <= e.x <= CX_btn + CS and CY_btn <= e.y <= CY_btn + CS:
                close_all()

        def on_hover(e):
            inside = CX_btn <= e.x <= CX_btn + CS and CY_btn <= e.y <= CY_btn + CS
            canvas.itemconfig(cb, fill='#ff5555' if inside else '#cc3333')

        canvas.bind("<ButtonPress-1>", on_click)
        canvas.bind("<Motion>",        on_hover)

        # ── Zone graphique ────────────────────────────────────────────────────
        chart_width  = WIN_W - MARGIN_LEFT - MARGIN_RIGHT
        chart_height = WIN_H - MARGIN_TOP  - MARGIN_BOTTOM

        # Axes
        canvas.create_line(MARGIN_LEFT, MARGIN_TOP,
                           MARGIN_LEFT, WIN_H - MARGIN_BOTTOM,
                           fill="#FFFFFF", width=2)
        canvas.create_line(MARGIN_LEFT, WIN_H - MARGIN_BOTTOM,
                           WIN_W - MARGIN_RIGHT, WIN_H - MARGIN_BOTTOM,
                           fill="#FFFFFF", width=2)

        # Polices
        title_font = font.Font(family='Helvetica', size=14, weight='bold')
        label_font = font.Font(family='Helvetica', size=10)

        chart_title_y = TITLE_BAR_H + (MARGIN_TOP - TITLE_BAR_H) / 2
        canvas.create_text(WIN_W / 2, chart_title_y,
                           text=title, fill="#FFFFFF", font=title_font)
        canvas.create_text(WIN_W / 2, WIN_H - MARGIN_BOTTOM / 3,
                           text=title_x_axis, fill="#FFFFFF", font=label_font)
        canvas.create_text(MARGIN_LEFT / 3, WIN_H / 2,
                           text=title_y_axis, fill="#FFFFFF", font=label_font, angle=90)

        # Graduations Y + grille pointillée
        y_range = y_max - y_min
        step    = y_range / 5
        for i in range(6):
            y_val = y_min + i * step
            y_px  = WIN_H - MARGIN_BOTTOM - (y_val - y_min) / y_range * chart_height
            canvas.create_line(MARGIN_LEFT - 5, y_px, MARGIN_LEFT, y_px,
                               fill="#FFFFFF", width=1)
            canvas.create_text(MARGIN_LEFT - 10, y_px,
                               text=f"{y_val:.2f}", fill="#FFFFFF",
                               font=label_font, anchor='e')
            if i > 0:   # grille horizontale légère
                canvas.create_line(MARGIN_LEFT, y_px, WIN_W - MARGIN_RIGHT, y_px,
                                   fill="#333333", width=1, dash=(4, 6))

        # ── Points cibles ─────────────────────────────────────────────────────
        labels  = list(data.keys())
        values  = list(data.values())
        n       = len(values)
        TC      = '#{:02x}{:02x}{:02x}'.format(*THEME_COLOR)

        def val_to_px(v):
            """Convertit une valeur en coordonnée Y canvas."""
            return WIN_H - MARGIN_BOTTOM - (v - y_min) / y_range * chart_height

        def idx_to_x(i):
            """Coordonnée X du i-ème point."""
            return MARGIN_LEFT + PT_SLOT * (i + 0.5)

        # Labels X sous l'axe
        for i, lbl in enumerate(labels):
            canvas.create_text(idx_to_x(i), WIN_H - MARGIN_BOTTOM + 15,
                               text=lbl, fill="#FFFFFF",
                               font=label_font, anchor='n')

        # Segments de ligne (coordonnées initiales superposées sur le 1er point)
        # Ils seront mis à jour à chaque frame d'animation
        # On stocke les segments séparément des points
        seg_ids  = []    # un segment entre point i et i+1
        dot_ids  = []    # cercle plein à chaque point
        val_ids  = []    # label de valeur au-dessus de chaque point

        target_ys = [val_to_px(v) for v in values]
        base_y    = val_to_px(y_min)   # bas du graphique = point de départ animation

        for i in range(n - 1):
            seg = canvas.create_line(
                idx_to_x(i), base_y, idx_to_x(i + 1), base_y,
                fill=TC, width=2, capstyle=tk.ROUND
            )
            seg_ids.append(seg)

        for i in range(n):
            dot = canvas.create_oval(
                idx_to_x(i) - 4, base_y - 4,
                idx_to_x(i) + 4, base_y + 4,
                fill=TC, outline='#000000', width=1
            )
            dot_ids.append(dot)
            vid = canvas.create_text(
                idx_to_x(i), base_y - 14,
                text=f"{values[i]:.2f}",
                fill="#FFFFFF", font=label_font, anchor='s'
            )
            val_ids.append(vid)

        # ── Animation (easing exponentiel) ────────────────────────────────────
        DELAY_MS = 16
        EASE     = 0.08
        THR      = 0.3   # seuil en pixels

        current_ys = [float(base_y)] * n

        def animate():
            done = True
            for i in range(n):
                diff = target_ys[i] - current_ys[i]
                if abs(diff) < THR:
                    current_ys[i] = target_ys[i]
                else:
                    current_ys[i] += diff * EASE
                    done = False

                cx = idx_to_x(i)
                cy = current_ys[i]

                # Mise à jour du point
                canvas.coords(dot_ids[i], cx - 4, cy - 4, cx + 4, cy + 4)
                canvas.coords(val_ids[i], cx, cy - 14)

                # Mise à jour du segment vers le point suivant
                if i < n - 1:
                    canvas.coords(seg_ids[i],
                                  cx, cy,
                                  idx_to_x(i + 1), current_ys[i + 1])

            if not done:
                root.after(DELAY_MS, animate)

        root.after(200, animate)

        # ── Capture PNG transparent (PrintWindow) ─────────────────────────────
        def capture_transparent_png():
            root.update_idletasks()
            hwnd_dc = win32gui.GetWindowDC(hwnd)
            mfc_dc  = win32ui.CreateDCFromHandle(hwnd_dc)
            save_dc = mfc_dc.CreateCompatibleDC()
            bmp     = win32ui.CreateBitmap()
            bmp.CreateCompatibleBitmap(mfc_dc, WIN_W, WIN_H)
            save_dc.SelectObject(bmp)
            ctypes.windll.user32.PrintWindow(hwnd, save_dc.GetSafeHdc(), 0x2)
            bmp_info = bmp.GetInfo()
            bmp_bits = bmp.GetBitmapBits(True)
            img = Image.frombuffer('RGB',
                (bmp_info['bmWidth'], bmp_info['bmHeight']),
                bmp_bits, 'raw', 'BGRX', 0, 1).convert("RGBA")
            win32gui.DeleteObject(bmp.GetHandle())
            save_dc.DeleteDC(); mfc_dc.DeleteDC()
            win32gui.ReleaseDC(hwnd, hwnd_dc)
            pixels = img.load()
            for py in range(img.height):
                for px in range(img.width):
                    r, g, b, a = pixels[px, py]
                    if r <= 15 and g <= 15 and b <= 15:
                        pixels[px, py] = (0, 0, 0, 0)
            return img

        def copy_to_clipboard(img):
            png_buf = io.BytesIO()
            img.save(png_buf, format="PNG")
            CF_PNG  = win32clipboard.RegisterClipboardFormat("PNG")
            dib_buf = io.BytesIO()
            bg = Image.new("RGB", img.size, (0, 0, 0))
            bg.paste(img, mask=img.split()[3])
            bg.save(dib_buf, format="BMP")
            win32clipboard.OpenClipboard()
            try:
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardData(CF_PNG, png_buf.getvalue())
                win32clipboard.SetClipboardData(win32con.CF_DIB,
                                                dib_buf.getvalue()[14:])
            finally:
                win32clipboard.CloseClipboard()

        def on_ctrl_c(e=None):
            if not IS_WINDOWS:  # capture GDI et presse-papiers : Windows uniquement
                return
            copy_to_clipboard(capture_transparent_png())

        def on_ctrl_x(e=None):
            if not IS_WINDOWS:
                root.after(50, close_all)
                return
            copy_to_clipboard(capture_transparent_png())
            root.after(50, close_all)

        root.bind("<Control-c>",  on_ctrl_c)
        root.bind("<Control-x>",  on_ctrl_x)
        ghost.bind("<Control-c>", on_ctrl_c)
        ghost.bind("<Control-x>", on_ctrl_x)

        ghost.mainloop()

    threading.Thread(target=_run, daemon=True).start()

