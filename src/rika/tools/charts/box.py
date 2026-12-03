from PIL import Image
from tkinter import font
import ctypes
import io
import statistics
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


def boxChart(title, data, title_x_axis, title_y_axis, x_pos=100, y_pos=100):
    """
    Diagramme de quartiles horizontal (boîtes à moustaches).
    Chaque catégorie = une ligne. Les boîtes s'étendent de gauche à droite.
    Les valeurs min, Q1, médiane, Q3, max sont affichées sur chaque ligne.
    Non-bloquant. Ctrl+C = PNG transparent, Ctrl+X = PNG + ferme.

    data = {label: [liste de valeurs numériques]}
    """

    def _run():

        # ── Statistiques ──────────────────────────────────────────────────────
        stats = {}
        for lbl, vals in data.items():
            s     = sorted(vals)
            n     = len(s)
            med   = statistics.median(s)
            lower = s[:n // 2]
            upper = s[n // 2 + (n % 2):]
            q1    = statistics.median(lower) if lower else s[0]
            q3    = statistics.median(upper) if upper else s[-1]
            iqr   = q3 - q1
            w_low  = max(s[0],  q1 - 1.5 * iqr)
            w_high = min(s[-1], q3 + 1.5 * iqr)
            outliers = [v for v in s if v < w_low or v > w_high]
            stats[lbl] = (w_low, q1, med, q3, w_high, outliers)

        all_vals   = [v for lst in data.values() for v in lst]
        global_min = min(all_vals)
        global_max = max(all_vals)

        # ── Mesure polices ────────────────────────────────────────────────────
        _tmp = tk.Tk()
        _tmp.withdraw()
        _lf  = font.Font(family='Helvetica', size=10)
        _sf  = font.Font(family='Helvetica', size=8)
        _tf  = font.Font(family='Helvetica', size=14, weight='bold')

        max_label_w = max(_lf.measure(str(k)) for k in data.keys())
        title_w     = _tf.measure(title)

        val_range_raw = global_max - global_min if global_max != global_min else abs(global_max)
        raw_right = global_max + val_range_raw * 0.08
        raw_left  = global_min - val_range_raw * 0.08
        x_max     = (int(raw_right * 2) + 1) / 2.0
        x_min     = (int(raw_left  * 2))     / 2.0
        x_range   = x_max - x_min

        # Largeur des graduations X (sous l'axe)
        grad_w = max(_lf.measure(f"{x_min + i * x_range / 5:.2f}") for i in range(6))

        # Largeur des valeurs affichées sur les lignes (ex: "123.45")
        sample_val_w = _sf.measure(f"{global_max:.2f}")
        _tmp.destroy()

        TITLE_BAR_H   = 24
        # Marge gauche : assez pour les labels de catégorie
        MARGIN_LEFT   = int(max_label_w) + 20
        # Marge droite : assez pour afficher la valeur max (w_high) sans coupure
        MARGIN_RIGHT  = int(sample_val_w) + 16
        MARGIN_TOP    = 50 + TITLE_BAR_H
        # Marge bas : pour les graduations X et leur titre
        MARGIN_BOTTOM = 55

        # Hauteur par boîte
        BOX_SLOT = 60
        chart_h  = BOX_SLOT * len(data)

        WIN_H = MARGIN_TOP + chart_h + MARGIN_BOTTOM
        WIN_W = max(600, int(title_w) + 80,
                    MARGIN_LEFT + int(grad_w) * 6 + MARGIN_RIGHT)

        # ── Fenêtre fantôme ───────────────────────────────────────────────────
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
            drag_state["x"] = e.x_root; drag_state["y"] = e.y_root
            drag_state["dragging"] = True

        def on_drag_motion(e):
            if not drag_state["dragging"]: return
            dx = e.x_root - drag_state["x"]; dy = e.y_root - drag_state["y"]
            drag_state["x"] = e.x_root;      drag_state["y"] = e.y_root
            root.geometry(f"+{root.winfo_x()+dx}+{root.winfo_y()+dy}")

        def on_drag_stop(e): drag_state["dragging"] = False

        # ── Win32 ─────────────────────────────────────────────────────────────
        root.update_idletasks()
        hwnd = root.winfo_id(); ghost_hwnd = ghost.winfo_id()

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
            except Exception: pass

        ghost.bind("<Map>",     bring_to_front)
        ghost.bind("<FocusIn>", bring_to_front)

        def close_all():
            root.destroy(); ghost.destroy()

        # ── Canvas ────────────────────────────────────────────────────────────
        canvas = tk.Canvas(root, width=WIN_W, height=WIN_H,
                           bg='black', highlightthickness=0)
        canvas.pack(fill='both', expand=True)

        # Barre titre
        tb  = canvas.create_rectangle(0, 0, WIN_W, TITLE_BAR_H,
                                      fill='#1a1a1a', outline='#333333', width=1)
        tbl = canvas.create_text(WIN_W/2, TITLE_BAR_H/2, text=title,
                                 fill="#AAAAAA",
                                 font=font.Font(family='Helvetica', size=9))
        for item in (tb, tbl):
            canvas.tag_bind(item, "<ButtonPress-1>",  on_drag_start)
            canvas.tag_bind(item, "<B1-Motion>",       on_drag_motion)
            canvas.tag_bind(item, "<ButtonRelease-1>", on_drag_stop)

        # Bouton X
        CS = 18; CX_btn = WIN_W - CS - 4; CY_btn = 3
        cb = canvas.create_rectangle(CX_btn, CY_btn, CX_btn+CS, CY_btn+CS,
                                     fill='#cc3333', outline='', width=0)
        canvas.create_text(CX_btn+CS/2, CY_btn+CS/2, text="X", fill="white",
                           font=font.Font(family='Helvetica', size=9, weight='bold'))

        def on_click(e):
            if CX_btn <= e.x <= CX_btn+CS and CY_btn <= e.y <= CY_btn+CS:
                close_all()

        def on_hover(e):
            inside = CX_btn <= e.x <= CX_btn+CS and CY_btn <= e.y <= CY_btn+CS
            canvas.itemconfig(cb, fill='#ff5555' if inside else '#cc3333')

        canvas.bind("<ButtonPress-1>", on_click)
        canvas.bind("<Motion>",        on_hover)

        # ── Polices ───────────────────────────────────────────────────────────
        title_font = font.Font(family='Helvetica', size=14, weight='bold')
        label_font = font.Font(family='Helvetica', size=10)
        small_font = font.Font(family='Helvetica', size=8)

        chart_width  = WIN_W - MARGIN_LEFT - MARGIN_RIGHT
        chart_height = WIN_H - MARGIN_TOP  - MARGIN_BOTTOM

        # ── Axes ──────────────────────────────────────────────────────────────
        # Axe X (horizontal, en bas)
        canvas.create_line(MARGIN_LEFT, WIN_H - MARGIN_BOTTOM,
                           WIN_W - MARGIN_RIGHT, WIN_H - MARGIN_BOTTOM,
                           fill="#FFFFFF", width=2)
        # Axe Y (vertical, à gauche)
        canvas.create_line(MARGIN_LEFT, MARGIN_TOP,
                           MARGIN_LEFT, WIN_H - MARGIN_BOTTOM,
                           fill="#FFFFFF", width=2)

        # Titre principal
        chart_title_y = TITLE_BAR_H + (MARGIN_TOP - TITLE_BAR_H) / 2
        canvas.create_text(WIN_W/2, chart_title_y,
                           text=title, fill="#FFFFFF", font=title_font)

        # Titre axe X (bas)
        canvas.create_text(WIN_W/2, WIN_H - 12,
                           text=title_x_axis, fill="#FFFFFF", font=label_font)

        # Titre axe Y (gauche, vertical) — ici c'est les catégories
        canvas.create_text(12, WIN_H/2,
                           text=title_y_axis, fill="#FFFFFF",
                           font=label_font, angle=90)

        # Graduations X + grille verticale
        def val_to_x(v):
            return MARGIN_LEFT + (v - x_min) / x_range * chart_width

        x_step = x_range / 5
        for i in range(6):
            xv = x_min + i * x_step
            xp = val_to_x(xv)
            canvas.create_line(xp, WIN_H - MARGIN_BOTTOM,
                               xp, WIN_H - MARGIN_BOTTOM + 5,
                               fill="#FFFFFF", width=1)
            canvas.create_text(xp, WIN_H - MARGIN_BOTTOM + 14,
                               text=f"{xv:.2f}", fill="#FFFFFF",
                               font=small_font, anchor='n')
            if i > 0:
                canvas.create_line(xp, MARGIN_TOP, xp, WIN_H - MARGIN_BOTTOM,
                                   fill="#333333", width=1, dash=(4, 6))

        # ── Couleurs thème ────────────────────────────────────────────────────
        TC      = '#{:02x}{:02x}{:02x}'.format(*THEME_COLOR)
        TC_DARK = '#{:02x}{:02x}{:02x}'.format(
            int(THEME_COLOR[0]*0.4), int(THEME_COLOR[1]*0.4), int(THEME_COLOR[2]*0.4))
        TC_MED  = '#{:02x}{:02x}{:02x}'.format(
            int(THEME_COLOR[0]*0.12), int(THEME_COLOR[1]*0.12), int(THEME_COLOR[2]*0.12))

        # ── Construction des boîtes horizontales ──────────────────────────────
        labels_list = list(stats.keys())
        BOX_H       = BOX_SLOT * 0.40   # hauteur visuelle de la boîte
        WHISKER_H   = BOX_SLOT * 0.18   # hauteur des capuchons

        boxes = []

        for i, lbl in enumerate(labels_list):
            w_low, q1, med, q3, w_high, outliers = stats[lbl]
            cy = MARGIN_TOP + BOX_SLOT * (i + 0.5)   # centre Y de la boîte

            # Positions X cibles
            tx_wlow  = val_to_x(w_low)
            tx_q1    = val_to_x(q1)
            tx_med   = val_to_x(med)
            tx_q3    = val_to_x(q3)
            tx_whigh = val_to_x(w_high)
            tx_med0  = val_to_x(med)   # point de départ animation

            # Label de catégorie (axe Y gauche)
            canvas.create_text(MARGIN_LEFT - 10, cy,
                               text=lbl, fill="#FFFFFF",
                               font=label_font, anchor='e')

            # Ligne de séparation horizontale légère entre boîtes
            if i > 0:
                canvas.create_line(MARGIN_LEFT, cy - BOX_SLOT/2,
                                   WIN_W - MARGIN_RIGHT, cy - BOX_SLOT/2,
                                   fill="#222222", width=1)

            # ── Éléments graphiques (tous partent de la médiane) ───────────
            box_rect   = canvas.create_rectangle(
                tx_med0, cy - BOX_H/2, tx_med0, cy + BOX_H/2,
                fill=TC_MED, outline=TC, width=2)

            med_line   = canvas.create_line(
                tx_med0, cy - BOX_H/2, tx_med0, cy + BOX_H/2,
                fill=TC, width=2)

            whisk_low  = canvas.create_line(
                tx_med0, cy, tx_med0, cy,
                fill=TC_DARK, width=1, dash=(4, 3))

            whisk_high = canvas.create_line(
                tx_med0, cy, tx_med0, cy,
                fill=TC_DARK, width=1, dash=(4, 3))

            cap_low    = canvas.create_line(
                tx_med0, cy - WHISKER_H/2, tx_med0, cy + WHISKER_H/2,
                fill=TC, width=2)

            cap_high   = canvas.create_line(
                tx_med0, cy - WHISKER_H/2, tx_med0, cy + WHISKER_H/2,
                fill=TC, width=2)

            # ── Labels de valeur sur chaque ligne ─────────────────────────
            # Positionnés au-dessus de la boîte, alignés sur leur ligne respective
            LY = cy - BOX_H/2 - 5   # Y des labels (au-dessus de la boîte)

            lbl_wlow  = canvas.create_text(tx_med0, LY, anchor='s',
                text=f"{w_low:.2f}",  fill="#AAAAAA", font=small_font)
            lbl_q1    = canvas.create_text(tx_med0, LY, anchor='s',
                text=f"{q1:.2f}",    fill=TC,        font=small_font)
            lbl_med   = canvas.create_text(tx_med,  LY, anchor='s',
                text=f"{med:.2f}",   fill=TC,        font=small_font)
            lbl_q3    = canvas.create_text(tx_med0, LY, anchor='s',
                text=f"{q3:.2f}",    fill=TC,        font=small_font)
            lbl_whigh = canvas.create_text(tx_med0, LY, anchor='s',
                text=f"{w_high:.2f}", fill="#AAAAAA", font=small_font)

            # Outliers
            out_ids = []
            for ov in outliers:
                ox  = val_to_x(ov)
                oid = canvas.create_oval(ox-3, cy-3, ox+3, cy+3,
                                         fill='', outline=TC, width=1)
                out_ids.append(oid)

            boxes.append({
                'cy': cy, 'LY': LY,
                'box_rect': box_rect, 'med_line': med_line,
                'whisk_low': whisk_low, 'whisk_high': whisk_high,
                'cap_low': cap_low, 'cap_high': cap_high,
                'lbl_wlow': lbl_wlow, 'lbl_q1': lbl_q1, 'lbl_med': lbl_med,
                'lbl_q3': lbl_q3, 'lbl_whigh': lbl_whigh,
                'out_ids': out_ids,
                # cibles
                'tx_wlow': tx_wlow, 'tx_q1': tx_q1,
                'tx_q3':   tx_q3,   'tx_whigh': tx_whigh,
                'tx_med':  tx_med,
                # courants (animation depuis la médiane)
                'cx_wlow': tx_med0, 'cx_q1': tx_med0,
                'cx_q3':   tx_med0, 'cx_whigh': tx_med0,
            })

        # ── Animation ─────────────────────────────────────────────────────────
        DELAY_MS = 16
        EASE     = 0.08
        THR      = 0.3

        def animate():
            done = True
            for b in boxes:
                cy  = b['cy']
                LY  = b['LY']
                bh  = BOX_H / 2
                wh  = WHISKER_H / 2

                for key_cur, key_tgt in (
                    ('cx_q1',    'tx_q1'),
                    ('cx_q3',    'tx_q3'),
                    ('cx_wlow',  'tx_wlow'),
                    ('cx_whigh', 'tx_whigh'),
                ):
                    diff = b[key_tgt] - b[key_cur]
                    if abs(diff) < THR:
                        b[key_cur] = b[key_tgt]
                    else:
                        b[key_cur] += diff * EASE
                        done = False

                cq1 = b['cx_q1'];  cq3 = b['cx_q3']
                cwl = b['cx_wlow']; cwh = b['cx_whigh']
                cmd = b['tx_med']   # médiane : fixe

                canvas.coords(b['box_rect'],   cq1, cy-bh,  cq3, cy+bh)
                canvas.coords(b['med_line'],   cmd, cy-bh,  cmd, cy+bh)
                canvas.coords(b['whisk_low'],  cwl, cy,     cq1, cy)
                canvas.coords(b['whisk_high'], cq3, cy,     cwh, cy)
                canvas.coords(b['cap_low'],    cwl, cy-wh,  cwl, cy+wh)
                canvas.coords(b['cap_high'],   cwh, cy-wh,  cwh, cy+wh)

                # Mise à jour positions labels
                canvas.coords(b['lbl_wlow'],  cwl, LY)
                canvas.coords(b['lbl_q1'],    cq1, LY)
                canvas.coords(b['lbl_q3'],    cq3, LY)
                canvas.coords(b['lbl_whigh'], cwh, LY)
                # lbl_med est fixe, déjà positionné

            if not done:
                root.after(DELAY_MS, animate)

        root.after(200, animate)

        # ── Capture & clipboard ───────────────────────────────────────────────
        def capture_transparent_png():
            root.update_idletasks()
            hwnd_dc = win32gui.GetWindowDC(hwnd)
            mfc_dc  = win32ui.CreateDCFromHandle(hwnd_dc)
            save_dc = mfc_dc.CreateCompatibleDC()
            bmp     = win32ui.CreateBitmap()
            bmp.CreateCompatibleBitmap(mfc_dc, WIN_W, WIN_H)
            save_dc.SelectObject(bmp)
            ctypes.windll.user32.PrintWindow(hwnd, save_dc.GetSafeHdc(), 0x2)
            bmp_info = bmp.GetInfo(); bmp_bits = bmp.GetBitmapBits(True)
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
            png_buf = io.BytesIO(); img.save(png_buf, format="PNG")
            CF_PNG  = win32clipboard.RegisterClipboardFormat("PNG")
            dib_buf = io.BytesIO()
            bg = Image.new("RGB", img.size, (0, 0, 0))
            bg.paste(img, mask=img.split()[3]); bg.save(dib_buf, format="BMP")
            win32clipboard.OpenClipboard()
            try:
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardData(CF_PNG, png_buf.getvalue())
                win32clipboard.SetClipboardData(win32con.CF_DIB, dib_buf.getvalue()[14:])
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

