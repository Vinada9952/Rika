from PIL import Image
from tkinter import font
import ctypes
import io
import math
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
from rika.tools.charts.common import _generate_shades


def pieChart(title, data, x_pos=100, y_pos=100):
    """
    Crée et affiche un diagramme circulaire (camembert) interactif.
    Non-bloquant : s'exécute dans un thread séparé et retourne immédiatement.

    Les proportions sont calculées automatiquement sur la somme totale des valeurs
    (peu importe que la somme soit 100, 360, 5000, etc.)

    Chaque part affiche son pourcentage à l'intérieur, près du bord,
    et son label à l'extérieur avec une ligne de repère.

    Raccourcis clavier (widget en focus) :
        Ctrl+C  -> copie une capture PNG transparent dans le presse-papiers
        Ctrl+X  -> idem + ferme le widget

    Args:
        title (str): Titre principal du diagramme
        data (dict): Dictionnaire {label: valeur}
        x_pos (int): Position X de la fenêtre (défaut: 100)
        y_pos (int): Position Y de la fenêtre (défaut: 100)
    """

    def _run():
        # ── Mesure des labels pour calculer la marge nécessaire ─────────────
        _tmp        = tk.Tk()
        _tmp.withdraw()
        _label_font = font.Font(family='Helvetica', size=9)
        _title_font = font.Font(family='Helvetica', size=14, weight='bold')

        max_label_w = max(_label_font.measure(str(k)) for k in data.keys())
        title_w     = _title_font.measure(title)
        _tmp.destroy()

        # ── Dimensions ───────────────────────────────────────────────────────
        TITLE_BAR_H  = 24
        LINE_OUT     = 30    # longueur de la ligne de repère
        TEXT_PAD     = 6     # espace entre la fin de la ligne et le bord du texte
        # Marge = ligne de repère + largeur max du label + padding
        LABEL_MARGIN = LINE_OUT + int(max_label_w) + TEXT_PAD + 10
        LABEL_MARGIN = max(LABEL_MARGIN, 90)   # minimum confortable

        PIE_SIZE = 340
        WIN_W    = max(PIE_SIZE + LABEL_MARGIN * 2, int(title_w) + 40)
        WIN_H    = PIE_SIZE + LABEL_MARGIN * 2 + TITLE_BAR_H + 40

        CX = WIN_W / 2
        CY = TITLE_BAR_H + 40 + LABEL_MARGIN + PIE_SIZE / 2
        R  = PIE_SIZE / 2

        # ── Fenêtre fantôme (porte l'icône taskbar) ───────────────────────────
        ghost = tk.Tk()
        ghost.title(title)
        ghost.geometry("1x1+-32000+-32000")
        ghost.resizable(False, False)
        ghost.attributes('-alpha', 0.01)
        ghost.configure(bg='black')

        # ── Fenêtre principale ────────────────────────────────────────────────
        root = tk.Toplevel(ghost)
        root.title(title)
        root.geometry(f"{WIN_W}x{WIN_H}+{x_pos}+{y_pos}")
        root.configure(bg='black')
        root.overrideredirect(True)
        root.transient(ghost)

        # ── Drag ──────────────────────────────────────────────────────────────
        drag_state = {"x": 0, "y": 0}

        def on_drag_start(event):
            drag_state["x"] = event.x_root
            drag_state["y"] = event.y_root

        def on_drag_motion(event):
            dx = event.x_root - drag_state["x"]
            dy = event.y_root - drag_state["y"]
            drag_state["x"] = event.x_root
            drag_state["y"] = event.y_root
            root.geometry(f"+{root.winfo_x() + dx}+{root.winfo_y() + dy}")

        # ── Win32 setup ───────────────────────────────────────────────────────
        root.update_idletasks()
        hwnd       = root.winfo_id()
        ghost_hwnd = ghost.winfo_id()

        if sys.platform.startswith('win'):
            style_ex = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
            style_ex = (style_ex | win32con.WS_EX_LAYERED | win32con.WS_EX_TOOLWINDOW) \
                       & ~win32con.WS_EX_APPWINDOW
            win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, style_ex)
            win32gui.SetLayeredWindowAttributes(
                hwnd, win32api.RGB(0, 0, 0), 0, win32con.LWA_COLORKEY
            )
            ghost_style = win32gui.GetWindowLong(ghost_hwnd, win32con.GWL_EXSTYLE)
            ghost_style = (ghost_style | win32con.WS_EX_APPWINDOW) \
                          & ~win32con.WS_EX_TOOLWINDOW
            win32gui.SetWindowLong(ghost_hwnd, win32con.GWL_EXSTYLE, ghost_style)
            win32gui.ShowWindow(ghost_hwnd, win32con.SW_HIDE)
            win32gui.ShowWindow(ghost_hwnd, win32con.SW_SHOW)

        def bring_to_front(event=None):
            try:
                root.lift()
                root.focus_force()
                win32gui.SetWindowPos(
                    hwnd, win32con.HWND_TOP, 0, 0, 0, 0,
                    win32con.SWP_NOMOVE | win32con.SWP_NOSIZE
                )
            except Exception:
                pass

        ghost.bind("<Map>", bring_to_front)
        ghost.bind("<FocusIn>", bring_to_front)

        def close_all():
            root.destroy()
            ghost.destroy()

        # ── Canvas ────────────────────────────────────────────────────────────
        canvas = tk.Canvas(root, width=WIN_W, height=WIN_H,
                           bg='black', highlightthickness=0)
        canvas.pack(fill='both', expand=True)

        # ── Barre de titre ────────────────────────────────────────────────────
        title_bar = canvas.create_rectangle(
            0, 0, WIN_W, TITLE_BAR_H,
            fill='#1a1a1a', outline='#333333', width=1
        )
        title_bar_lbl = canvas.create_text(
            WIN_W / 2, TITLE_BAR_H / 2,
            text=title, fill="#AAAAAA",
            font=font.Font(family='Helvetica', size=9)
        )
        for item in (title_bar, title_bar_lbl):
            canvas.tag_bind(item, "<ButtonPress-1>",  on_drag_start)
            canvas.tag_bind(item, "<B1-Motion>",       on_drag_motion)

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

        # ── Titre du graphique ────────────────────────────────────────────────
        title_font = font.Font(family='Helvetica', size=14, weight='bold')
        label_font = font.Font(family='Helvetica', size=9)
        pct_font   = font.Font(family='Helvetica', size=9, weight='bold')

        canvas.create_text(
            WIN_W / 2, TITLE_BAR_H + 20,
            text=title, fill="#FFFFFF", font=title_font
        )

        # ── Calcul des parts ──────────────────────────────────────────────────
        labels  = list(data.keys())
        values  = list(data.values())
        total   = sum(values)
        n       = len(values)
        shades  = _generate_shades(THEME_COLOR, n)

        # Angles cibles (en degrés, sens horaire depuis le haut = -90°)
        target_angles = [v / total * 360.0 for v in values]

        # ── Créer les arcs (initialement à 0°) ───────────────────────────────
        # Tkinter create_arc : start=angle de départ (0=est), extent=amplitude
        # On part du haut (-90°) et on tourne dans le sens horaire (extent négatif)
        arc_ids      = []
        label_ids    = []   # (line_id, label_id, pct_id)
        current_start = -90.0   # départ en haut

        for i in range(n):
            arc_id = canvas.create_arc(
                CX - R, CY - R, CX + R, CY + R,
                start=current_start,
                extent=0,           # commence à 0, l'animation va l'étendre
                fill=shades[i],
                outline='#000000',
                width=1,
                style=tk.PIESLICE
            )
            arc_ids.append(arc_id)
            current_start -= target_angles[i]   # avance pour la prochaine part

        # Labels extérieurs et pourcentages intérieurs (créés vides, positionnés après animation)
        for i in range(n):
            pct_val  = values[i] / total * 100.0
            line_id  = canvas.create_line(0, 0, 0, 0, fill="#888888", width=1)
            lbl_id   = canvas.create_text(0, 0, text=labels[i],
                                          fill="#FFFFFF", font=label_font,
                                          anchor='center')
            pct_id   = canvas.create_text(0, 0,
                                          text=f"{pct_val:.1f}%",
                                          fill="#000000", font=pct_font,
                                          anchor='center')
            label_ids.append((line_id, lbl_id, pct_id))

        def place_labels(extents):
            """
            Place les labels extérieurs et les % intérieurs
            en fonction des angles courants.
            """
            start_deg = -90.0
            for i in range(n):
                ext = extents[i]
                mid_deg = start_deg - ext / 2.0          # angle du milieu de la part
                mid_rad = math.radians(mid_deg)

                # -- Pourcentage intérieur (à 72% du rayon) --
                pr   = R * 0.72
                px   = CX + pr * math.cos(mid_rad)
                py   = CY - pr * math.sin(mid_rad)
                canvas.coords(label_ids[i][2], px, py)

                # -- Label extérieur avec ligne de repère --
                # Point sur le bord du cercle
                bx = CX + R * math.cos(mid_rad)
                by = CY - R * math.sin(mid_rad)
                # Point intermédiaire (légèrement au-delà)
                mx = CX + (R + 12) * math.cos(mid_rad)
                my = CY - (R + 12) * math.sin(mid_rad)
                # Point final du label (plus loin)
                lx = CX + (R + LINE_OUT) * math.cos(mid_rad)
                ly = CY - (R + LINE_OUT) * math.sin(mid_rad)

                canvas.coords(label_ids[i][0], bx, by, mx, my)

                # Ancre du texte selon le côté du cercle
                cos_v = math.cos(mid_rad)
                if cos_v > 0.15:
                    anchor = 'w'
                elif cos_v < -0.15:
                    anchor = 'e'
                else:
                    anchor = 'center'
                canvas.itemconfig(label_ids[i][1], anchor=anchor)
                canvas.coords(label_ids[i][1], lx, ly)

                start_deg -= ext

        # ── Animation (easing exponentiel sur les extents) ────────────────────
        DELAY_MS        = 16
        EASE            = 0.08
        THRESHOLD       = 0.08   # degrés
        current_extents = [0.0] * n

        def animate():
            done = True
            start_deg = -90.0
            for i in range(n):
                diff = target_angles[i] - current_extents[i]
                if abs(diff) < THRESHOLD:
                    current_extents[i] = target_angles[i]
                else:
                    current_extents[i] += diff * EASE
                    done = False
                canvas.itemconfig(arc_ids[i],
                                  start=start_deg,
                                  extent=-current_extents[i])
                start_deg -= current_extents[i]

            place_labels(current_extents)

            if not done:
                root.after(DELAY_MS, animate)

        root.after(200, animate)

        # ── Capture PNG transparent ───────────────────────────────────────────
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
            img = Image.frombuffer(
                'RGB',
                (bmp_info['bmWidth'], bmp_info['bmHeight']),
                bmp_bits, 'raw', 'BGRX', 0, 1
            ).convert("RGBA")
            win32gui.DeleteObject(bmp.GetHandle())
            save_dc.DeleteDC()
            mfc_dc.DeleteDC()
            win32gui.ReleaseDC(hwnd, hwnd_dc)
            pixels    = img.load()
            w, h      = img.size
            TOLERANCE = 15
            for py in range(h):
                for px in range(w):
                    r, g, b, a = pixels[px, py]
                    if r <= TOLERANCE and g <= TOLERANCE and b <= TOLERANCE:
                        pixels[px, py] = (0, 0, 0, 0)
            return img

        def copy_to_clipboard(img):
            png_buf  = io.BytesIO()
            img.save(png_buf, format="PNG")
            png_data = png_buf.getvalue()
            CF_PNG   = win32clipboard.RegisterClipboardFormat("PNG")
            dib_buf  = io.BytesIO()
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
            copy_to_clipboard(capture_transparent_png())

        def on_ctrl_x(event=None):
            if not IS_WINDOWS:
                root.after(50, close_all)
                return
            copy_to_clipboard(capture_transparent_png())
            root.after(50, close_all)

        root.bind("<Control-c>", on_ctrl_c)
        root.bind("<Control-x>", on_ctrl_x)
        ghost.bind("<Control-c>", on_ctrl_c)
        ghost.bind("<Control-x>", on_ctrl_x)

        ghost.mainloop()

    threading.Thread(target=_run, daemon=True).start()

