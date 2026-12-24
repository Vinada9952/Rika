"""
Setup + interface de modification des paramètres (settings.json).

  python setup.py            -> lance le setup si settings.json n'existe pas, puis ouvre l'interface
  python setup.py --setup    -> force le setup (console uniquement)
  python setup.py chemin.json -> ouvre l'interface sur un autre fichier de paramètres
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser

_args = [a for a in sys.argv[1:] if not a.startswith("--")]
SCRIPT_PATH = os.path.abspath(__file__)
SETTINGS_PATH = os.path.abspath(_args[0]) if _args else os.path.join(os.path.dirname(SCRIPT_PATH), "settings.json")
os.chdir(os.path.dirname(SCRIPT_PATH))  # les chemins "./..." du setup sont relatifs à ce dossier

WHISPER_MODELS = ["tiny", "base", "small", "medium", "large", "turbo"]
WHISPER_CHOICES = ["(aucun)"] + WHISPER_MODELS + ["fw-" + m for m in WHISPER_MODELS]
VOICES = [
    "fr-CA-SylvieNeural", "fr-CA-JeanNeural", "fr-CA-AntoineNeural",
    "fr-FR-DeniseNeural", "fr-FR-HenriNeural", "fr-FR-EloiseNeural",
    "en-US-AriaNeural", "en-US-GuyNeural", "en-GB-SoniaNeural",
]


# ====================================================================== SETUP
def listen( language: str = "fr-FR" ):
    import speech_recognition as sr  # importé ici : le pip install du setup doit passer avant
    r = sr.Recognizer()
    with sr.Microphone() as source:
        try:
            r.adjust_for_ambient_noise( 1 )
        except AssertionError:
            pass
        # r.adjust_for_ambient_noise( 1 )
        audio_data = r.listen( source=source, phrase_time_limit=10 )
    try:
        text = r.recognize_google( audio_data, language=language )
        text = str( text )
        return text
    except sr.UnknownValueError:
        return -1
    except sr.RequestError:
        return -2


class Json:
    @staticmethod
    def write( informations: dict, json_name: str ):
        json_object = json.dumps( informations, indent=4 )
        with open( json_name, 'w', encoding="utf-8" ) as outfile:
            outfile.write( json_object )

    @staticmethod
    def read( json_name: str ):
        with open( json_name, 'r', encoding="utf-8" ) as infile:
            informations = json.load( infile )
        return informations


def getYesNoInput( prompt, not_valid_msg, choices ):
    while True:
        ask = input( prompt )
        if ask.lower() in choices:
            return ask
        else:
            print( not_valid_msg )


def run_setup():
    # --- installation des dépendances (comme avant, automatiquement) ---
    os.system( "pip install -r requirements.txt" )
    os.system( "winget install ffmpeg" )
    print( "please install omniroute with npm install -g omniroute" )

    os.makedirs( "./cache", exist_ok=True )
    os.makedirs( "./cache/screenshots", exist_ok=True )
    os.makedirs( "./assets/protocols/", exist_ok=True )
    os.makedirs( "./debug", exist_ok=True )
    Json.write(
        [
            {
                "name": "Rick",
                "command": "curl ASCII.live/rick",
                "description": "Un petit rickroll"
            }
        ],
        "./assets/protocols/protocols.json"
    )
    Json.write(
        [
            {
                "name": "Exemple 1",
                "email": "exemple1@gmail.com",
                "phone": [123, 456, 7890],
                "relation": "cousin",
                "language": "Français"
            },
            {
                "name": "Exemple 2",
                "email": "exemple2@gmail.com",
                "phone": None,
                "relation": "ami",
                "language": "English"
            }
        ],
        "./assets/contacts.json"
    )
    Json.write( [0, 0], "./assets/conversation.json" )
    Json.write(
        [
            {
                "name": "my mcdonalds order",
                "type": "playlist",
                "description": "Some funny playlist"
            }
        ],
        "./assets/playlists.json"
    )

    with open( "./assets/usernote.txt", 'w' ) as f:
        f.write( "" )

    api_key = input( "Clé API omniroute (Vous pouvez la configurer en lançant/installant omniroute https://github.com/diegosouzapw/OmniRoute/npm install omniroute) : " )
    name = input( "Votre nom : " )
    user = input( "Votre email : " )

    ask = getYesNoInput( "Voulez vous modifier le nom de l'agent ? (o/n) : ", "choix invalide", ['o', 'n'] )

    if ask == 'o':
        assistant_name = input( "Nom de l'agent : " )
        call_names = []
        calibration = 0
        while True:
            print( "Dites le nom de l'agent dans votre microphone..." )
            listened = listen()
            print( "patientez..." )
            if listened not in call_names:
                call_names.append( listened )
            else:
                calibration += 1
            if calibration == 5:
                break
    else:
        assistant_name = "Rika"
        call_names = [
            "ikea",
            "reka",
            "rica",
            "richard",
            "fr\u00e9quence",
            "rika",
            "précaire",
            "érika",
            "erika",
            "requin",
            "rita",
            "ricardo",
            "carte",
            "ria",
            "récarme",
            "Grécia",
            "cartes",
            "krika",
            "réca",
            "réka",
            "reca",
            "regarde",
            "rivière",
            "rik",
            "recap",
            "riga",
            "richelieu",
            "robert",
            "ricard",
            "lucas"
        ]

    ask = getYesNoInput( "Voulez vous utiliser un modèle Whisper ? (o/n) : ", "choix invalide", ['o', 'n'] )
    if ask == 'o':
        whisper_model = getYesNoInput(
            """Choisissez un modèle Whisper :
0. aucun
1. tiny
2. base
3. small
4. medium
5. large
6. turbo
> """,
            "choix invalide",
            ['0', '1', '2', '3', '4', '5', '6']
        )
        if whisper_model == '0':
            whisper_model = None
        elif whisper_model == '1':
            whisper_model = "tiny"
        elif whisper_model == '2':
            whisper_model = "base"
        elif whisper_model == '3':
            whisper_model = "small"
        elif whisper_model == '4':
            whisper_model = "medium"
        elif whisper_model == '5':
            whisper_model = "large"
        elif whisper_model == '6':
            whisper_model = "turbo"

        ask = getYesNoInput( "Voulez-vous utiliser faster whisper au lieu de whisper ? (o/n) : ", "choix invalide", ['o', 'n'] )
        if ask == 'o':
            whisper_model = "fw-" + whisper_model
    else:
        whisper_model = None

    ask = getYesNoInput( "Voulez vous mettre un email pour l'agent ? (o/n) : ", "choix invalide", ['o', 'n'] )
    if ask.lower() == 'o':
        email = input( "Email de L'agent : " )
        pwd = input( "Mot de passe de l'agent pour l'email (https://myaccount.google.com/apppasswords)" )
        user_pwd = input( "Mot de passe de votre email pour l'agent (https://myaccount.google.com/apppasswords)" )
    else:
        email = "No Email Available"
        pwd = "No Email Available"
        user_pwd = "No Email Available"

    base_settings = {
        "assistant-name": assistant_name,
        "api": {
            "api-key": api_key,
            "max-api-retries": 10
        },
        "call": {
            "names": call_names,
            "hotkey": "ctrl+alt+r"
        },
        "audio": {
            "audio": True,
            "audio-duration-threshold": 15,
            "voice": "fr-CA-SylvieNeural",
            "listen-time-limit": 20,
            "confirmation-sound": "./assets/default/rescopicsound-ui-alert-menu-modern-interface-confirm-small-230482.mp3",
            "voice-volume": 1,
            "whisper-model": whisper_model
        },
        "directories": {
            "cache": {
                "screenshots": "./cache/screenshots/",
                "cache": "./cache/",
                "webcam": "./cache/captured.jpg",
                "log": "./cache/log.json",
                "widgets": "./cache/widget.py"
            },
            "debug": "./debug/",
            "assets": {
                "protocols": "./assets/protocols/protocols.json",
                "contacts": "./assets/contacts.json",
                "playlists": "./assets/playlists.json",
                "usernote": "./assets/usernote.txt",
                "conversation": "./assets/conversation.json"
            },
            "apps-path": {
                "get-env":[
                    {
                        "key": "ProgramFiles",
                        "default": "C:/Program Files"
                    },
                    {
                        "key": "ProgramFiles(x86)",
                        "default": "C:/Program Files (x86)"
                    }
                ],
                "expand-user": [
                    "~/AppData/Local",
                    "~/AppData/Roaming",
                    "~/Desktop",
                    "~/Documents"
                ],
                "normal": [
                    "C:/XboxGames"
                ]
            }
        },
        "email": {
            "smtp": {
                "server": "smtp.gmail.com",
                "port": 587
            },
            "user-email": {
                "name": name,
                "email": user,
                "pwd": user_pwd
            },
            "agent-email": {
                "email": email,
                "pwd": pwd
            }
        },
        "server": {
            "url": None,
            "set-conversation": "setConversation",
            "get-conversation": "getConversation",
            "omniroute": "http://localhost:20128"
        },
        "gui":{
            "color": [ 3, 232, 252 ],
            "font": "./assets/gui/Nasalization Rg.otf",
            "communication-port": 6789,
            "notifications": True
        },
        "reset-protocol-name": "Mémoire Saturée",
        "webcam-port-id": 1
    }

    Json.write( base_settings, SETTINGS_PATH )


# ============================================================ INTERFACE (UI)
def get_path(data, path, default=None):
    for key in path:
        if not isinstance(data, dict) or key not in data:
            return default
        data = data[key]
    return data


def set_path(data, path, value):
    for key in path[:-1]:
        if not isinstance(data.get(key), dict):
            data[key] = {}
        data = data[key]
    data[path[-1]] = value


class Field:
    """Un champ du formulaire lié à un chemin dans le JSON."""

    def __init__(self, path, label, kind):
        self.path = path
        self.label = label
        self.kind = kind
        self.var = None
        self.widget = None
        self.extra = {}

    # -- JSON -> widget
    def load(self, data):
        v = get_path(data, self.path, self.extra.get("default"))
        k = self.kind
        if k == "bool":
            self.var.set(bool(v))
        elif k in ("str", "int", "float", "nstr"):
            self.var.set("" if v is None else str(v))
        elif k == "choice_null":
            self.var.set(self.extra["null_label"] if v is None else str(v))
        elif k == "json":
            self.widget.delete("1.0", "end")
            self.widget.insert("1.0", json.dumps(v, indent=2, ensure_ascii=False))
        elif k == "list":
            lb = self.widget
            lb.delete(0, "end")
            for item in v or []:
                lb.insert("end", item)
        elif k == "color":
            rgb = v if isinstance(v, list) and len(v) == 3 else [0, 0, 0]
            self.extra["rgb"] = [int(c) for c in rgb]
            self._refresh_color()

    # -- widget -> valeur
    def dump(self):
        k = self.kind
        try:
            if k == "bool":
                return bool(self.var.get())
            if k == "str":
                return self.var.get()
            if k == "nstr":
                s = self.var.get().strip()
                return s or None
            if k == "int":
                return int(self.var.get().strip())
            if k == "float":
                return float(self.var.get().strip().replace(",", "."))
            if k == "choice_null":
                s = self.var.get()
                return None if s == self.extra["null_label"] else s
            if k == "json":
                return json.loads(self.widget.get("1.0", "end"))
            if k == "list":
                return list(self.widget.get(0, "end"))
            if k == "color":
                return list(self.extra["rgb"])
        except ValueError as e:
            raise ValueError(f"« {self.label} » : valeur invalide ({e})")
        raise ValueError(f"Type inconnu : {k}")

    def _refresh_color(self):
        r, g, b = self.extra["rgb"]
        hex_color = f"#{r:02x}{g:02x}{b:02x}"
        self.extra["swatch"].configure(bg=hex_color)
        self.extra["text"].set(f"[{r}, {g}, {b}]  {hex_color}")


class SettingsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Paramètres de l'agent")
        self.geometry("760x640")
        self.minsize(640, 520)

        self.fields: list[Field] = []
        self.data = self._read_file()
        self.original = copy.deepcopy(self.data)

        style = ttk.Style(self)
        try:
            style.theme_use("vista" if os.name == "nt" else "clam")
        except tk.TclError:
            pass

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(10, 4))

        self._tab_general()
        self._tab_audio()
        self._tab_email()
        self._tab_server()
        self._tab_dirs()
        self._tab_raw()

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=10, pady=(4, 10))
        self.status = tk.StringVar(value=f"Fichier : {SETTINGS_PATH}")
        ttk.Label(bar, textvariable=self.status, foreground="#666").pack(side="left")
        ttk.Button(bar, text="Quitter", command=self.destroy).pack(side="right")
        ttk.Button(bar, text="Recharger", command=self.reload).pack(side="right", padx=6)
        ttk.Button(bar, text="Installer les dépendances", command=self.install_dependencies).pack(side="right", padx=6)
        ttk.Button(bar, text="Refaire le setup…", command=self.rerun_setup).pack(side="right")
        ttk.Button(bar, text="Enregistrer", command=self.save).pack(side="right")

        self.bind("<Control-s>", lambda e: self.save())
        self.load_all()

    # ------------------------------------------------------------ fichier
    def _read_file(self):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            messagebox.showerror(
                "Fichier introuvable",
                f"{SETTINGS_PATH} n'existe pas.\nLancez : python setup.py --setup",
            )
            sys.exit(1)
        except json.JSONDecodeError as e:
            messagebox.showerror("JSON invalide", f"{SETTINGS_PATH} est corrompu :\n{e}")
            sys.exit(1)

    def load_all(self):
        for f in self.fields:
            f.load(self.data)
        self._refresh_raw()

    def reload(self):
        self.data = self._read_file()
        self.original = copy.deepcopy(self.data)
        self.load_all()
        self.status.set("Paramètres rechargés depuis le fichier.")

    def rerun_setup(self):
        if not messagebox.askyesno(
            "Refaire le setup",
            "Le setup va se lancer dans une console et réécrire settings.json "
            "ainsi que les fichiers d'exemple (contacts, playlists, protocoles, "
            "conversation).\n\nUne copie de settings.json sera gardée en .bak.\n\nContinuer ?",
        ):
            return
        if os.path.exists(SETTINGS_PATH):
            shutil.copyfile(SETTINGS_PATH, SETTINGS_PATH + ".bak")
        flags = subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0
        self.status.set("Setup en cours dans la console… fermez-la quand c'est fini.")
        self.update_idletasks()
        subprocess.run([sys.executable, SCRIPT_PATH, "--setup", SETTINGS_PATH],
                       cwd=os.path.dirname(SCRIPT_PATH), creationflags=flags)
        self.reload()

    def install_dependencies(self):
        if not messagebox.askyesno(
            "Installer les dépendances",
            "Installer les paquets de requirements.txt, FFmpeg et Ollama ?",
        ):
            return

        requirements_path = os.path.join(os.path.dirname(SCRIPT_PATH), "requirements.txt")
        if not os.path.isfile(requirements_path):
            messagebox.showerror("Fichier introuvable", f"{requirements_path} n'existe pas.")
            return
        if os.name != "nt":
            messagebox.showerror(
                "Plateforme non prise en charge",
                "L'installation de FFmpeg et Ollama via winget nécessite Windows.",
            )
            return

        commands = [
            f'"{sys.executable}" -m pip install -r "{requirements_path}"',
            "winget install --id Gyan.FFmpeg --exact --silent --accept-package-agreements --accept-source-agreements",
            "winget install --id Ollama.Ollama --exact --silent --accept-package-agreements --accept-source-agreements",
        ]
        results = [os.system(command) for command in commands]
        if any(results):
            messagebox.showwarning(
                "Installation terminée avec erreurs",
                "Une ou plusieurs commandes ont échoué. Vérifiez la console et winget.",
            )
        else:
            messagebox.showinfo("Installation terminée", "Dépendances, FFmpeg et Ollama installés.")

    def collect(self):
        data = copy.deepcopy(self.original)  # conserve les clés inconnues
        for f in self.fields:
            set_path(data, f.path, f.dump())
        return data

    def save(self):
        try:
            data = self.collect()
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))
            return
        try:
            if os.path.exists(SETTINGS_PATH):
                shutil.copyfile(SETTINGS_PATH, SETTINGS_PATH + ".bak")
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except OSError as e:
            messagebox.showerror("Erreur d'écriture", str(e))
            return
        self.data = data
        self.original = copy.deepcopy(data)
        self._refresh_raw()
        self.status.set("Enregistré. Redémarrez l'agent pour appliquer les changements.")

    # ------------------------------------------------------------ helpers UI
    def _new_tab(self, title):
        outer = ttk.Frame(self.notebook)
        self.notebook.add(outer, text=title)
        canvas = tk.Canvas(outer, highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas, padding=12)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        win = canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win, width=e.width))
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        inner.columnconfigure(1, weight=1)
        return inner

    def _section(self, parent, title):
        row = parent.grid_size()[1]
        ttk.Label(parent, text=title, font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=3, sticky="w", pady=(12 if row else 0, 4))
        ttk.Separator(parent).grid(row=row + 1, column=0, columnspan=3, sticky="ew", pady=(0, 6))

    def _add_field(self, path, label, kind):
        f = Field(path, label, kind)
        self.fields.append(f)
        return f

    def entry(self, parent, label, path, kind="str", secret=False, browse=None,
              values=None, null_label=None, hint=None, default=None):
        row = parent.grid_size()[1]
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=(0, 10), pady=3)
        f = self._add_field(path, label, kind)
        f.var = tk.StringVar()
        if kind == "choice_null":
            f.extra["null_label"] = null_label
        if default is not None:
            f.extra["default"] = default
        if values:
            w = ttk.Combobox(parent, textvariable=f.var, values=values,
                             state="readonly" if kind == "choice_null" else "normal")
        else:
            w = ttk.Entry(parent, textvariable=f.var, show="•" if secret else "")
        w.grid(row=row, column=1, sticky="ew", pady=3)
        f.widget = w
        col2 = ttk.Frame(parent)
        col2.grid(row=row, column=2, padx=(6, 0))
        if secret:
            shown = tk.BooleanVar(value=False)

            def toggle(w=w, shown=shown):
                w.configure(show="" if shown.get() else "•")
            ttk.Checkbutton(col2, text="Afficher", variable=shown, command=toggle).pack()
        if browse:
            def pick(var=f.var, mode=browse):
                if mode == "dir":
                    p = filedialog.askdirectory()
                else:
                    p = filedialog.askopenfilename()
                if p:
                    var.set(os.path.relpath(p) if not os.path.isabs(p) else p)
            ttk.Button(col2, text="Parcourir…", command=pick).pack()
        if hint:
            ttk.Label(parent, text=hint, foreground="#777").grid(
                row=row + 1, column=1, sticky="w", columnspan=2)
        return f

    def check(self, parent, label, path):
        row = parent.grid_size()[1]
        f = self._add_field(path, label, "bool")
        f.var = tk.BooleanVar()
        ttk.Checkbutton(parent, text=label, variable=f.var).grid(
            row=row, column=0, columnspan=3, sticky="w", pady=3)
        return f

    def listbox(self, parent, label, path):
        row = parent.grid_size()[1]
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="nw", pady=3)
        f = self._add_field(path, label, "list")
        box = ttk.Frame(parent)
        box.grid(row=row, column=1, columnspan=2, sticky="ew", pady=3)
        box.columnconfigure(0, weight=1)
        lb = tk.Listbox(box, height=8, selectmode="extended", exportselection=False)
        lb.grid(row=0, column=0, rowspan=3, sticky="ew")
        sb = ttk.Scrollbar(box, command=lb.yview)
        sb.grid(row=0, column=1, rowspan=3, sticky="ns")
        lb.configure(yscrollcommand=sb.set)
        new = tk.StringVar()
        ent = ttk.Entry(box, textvariable=new)
        ent.grid(row=0, column=2, sticky="ew", padx=(8, 0))

        def add(_e=None):
            s = new.get().strip()
            if s and s not in lb.get(0, "end"):
                lb.insert("end", s)
            new.set("")

        def remove():
            for i in reversed(lb.curselection()):
                lb.delete(i)
        ent.bind("<Return>", add)
        ttk.Button(box, text="Ajouter", command=add).grid(row=1, column=2, sticky="ew", padx=(8, 0))
        ttk.Button(box, text="Supprimer", command=remove).grid(row=2, column=2, sticky="new", padx=(8, 0))
        f.widget = lb
        return f

    # ------------------------------------------------------------ onglets
    def _tab_general(self):
        t = self._new_tab("Général")
        self._section(t, "Agent")
        self.entry(t, "Nom de l'agent", ("assistant-name",))
        self.entry(t, "Nom du protocole de reset", ("reset-protocol-name",))
        self._section(t, "Appel")
        self.listbox(t, "Noms reconnus", ("call", "names"))
        self.entry(t, "Raccourci clavier", ("call", "hotkey"), hint="Exemple : ctrl+alt+r")
        self._section(t, "API (OmniRoute)")
        self.entry(t, "Clé API", ("api", "api-key"), secret=True)
        self.entry(t, "Essais max", ("api", "max-api-retries"), kind="int")
        self.entry(t, "URL OmniRoute", ("server", "omniroute"))
        self._section(t, "Webcam")
        self.entry(t, "Numéro de la webcam", ("webcam-port-id",), kind="int", default=1,
                   hint="Index de la caméra (0 = première, 1 = deuxième…)")
        self._section(t, "Interface")
        self.check(t, "Notifications", ("gui", "notifications"))
        self.entry(t, "Port de communication", ("gui", "communication-port"), kind="int")
        self.entry(t, "Police", ("gui", "font"), browse="file")
        self._color_row(t, "Couleur", ("gui", "color"))

    def _color_row(self, parent, label, path):
        row = parent.grid_size()[1]
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=3)
        f = self._add_field(path, label, "color")
        box = ttk.Frame(parent)
        box.grid(row=row, column=1, sticky="w", pady=3)
        swatch = tk.Label(box, width=4, relief="solid", borderwidth=1)
        swatch.pack(side="left")
        text = tk.StringVar()
        ttk.Label(box, textvariable=text).pack(side="left", padx=8)
        f.extra.update(swatch=swatch, text=text, rgb=[0, 0, 0])

        def pick():
            rgb, _hex = colorchooser.askcolor(color=tuple(f.extra["rgb"]), parent=self)
            if rgb:
                f.extra["rgb"] = [int(c) for c in rgb]
                f._refresh_color()
        ttk.Button(box, text="Choisir…", command=pick).pack(side="left")

    def _tab_audio(self):
        t = self._new_tab("Audio")
        self._section(t, "Voix")
        self.check(t, "Réponses audio activées", ("audio", "audio"))
        self.entry(t, "Voix", ("audio", "voice"), values=VOICES)
        self.entry(t, "Volume de la voix", ("audio", "voice-volume"), kind="float",
                   hint="1 = normal")
        self.entry(t, "Seuil de durée audio (s)", ("audio", "audio-duration-threshold"), kind="int")
        self.entry(t, "Son de confirmation", ("audio", "confirmation-sound"), browse="file")
        self._section(t, "Reconnaissance vocale")
        self.entry(t, "Durée d'écoute max (s)", ("audio", "listen-time-limit"), kind="int")
        self.entry(t, "Modèle Whisper", ("audio", "whisper-model"), kind="choice_null",
                   values=WHISPER_CHOICES, null_label="(aucun)",
                   hint="Préfixe fw- = faster-whisper")

    def _tab_email(self):
        t = self._new_tab("Email")
        self._section(t, "Serveur SMTP")
        self.entry(t, "Serveur", ("email", "smtp", "server"))
        self.entry(t, "Port", ("email", "smtp", "port"), kind="int")
        self._section(t, "Votre compte")
        self.entry(t, "Nom", ("email", "user-email", "name"))
        self.entry(t, "Email", ("email", "user-email", "email"))
        self.entry(t, "Mot de passe d'application", ("email", "user-email", "pwd"), secret=True,
                   hint="https://myaccount.google.com/apppasswords")
        self._section(t, "Compte de l'agent")
        self.entry(t, "Email", ("email", "agent-email", "email"))
        self.entry(t, "Mot de passe d'application", ("email", "agent-email", "pwd"), secret=True)

    def _tab_server(self):
        t = self._new_tab("Serveur")
        self._section(t, "Serveur de conversation")
        self.entry(t, "URL", ("server", "url"), kind="nstr", hint="Vide = aucun serveur")
        self.entry(t, "Endpoint set-conversation", ("server", "set-conversation"))
        self.entry(t, "Endpoint get-conversation", ("server", "get-conversation"))

    def _tab_dirs(self):
        t = self._new_tab("Dossiers")
        self._section(t, "Cache")
        self.entry(t, "Captures d'écran", ("directories", "cache", "screenshots"), browse="dir")
        self.entry(t, "Cache", ("directories", "cache", "cache"), browse="dir")
        self.entry(t, "Webcam", ("directories", "cache", "webcam"), browse="file")
        self.entry(t, "Journal", ("directories", "cache", "log"), browse="file")
        self.entry(t, "Widgets", ("directories", "cache", "widgets"), browse="file")
        self._section(t, "Données")
        self.entry(t, "Debug", ("directories", "debug"), browse="dir")
        self.entry(t, "Protocoles", ("directories", "assets", "protocols"), browse="file")
        self.entry(t, "Contacts", ("directories", "assets", "contacts"), browse="file")
        self.entry(t, "Playlists", ("directories", "assets", "playlists"), browse="file")
        self.entry(t, "Note utilisateur", ("directories", "assets", "usernote"), browse="file")
        self.entry(t, "Conversation", ("directories", "assets", "conversation"), browse="file")
        self._section(t, "Dossiers d'applications (JSON)")
        row = t.grid_size()[1]
        f = self._add_field(("directories", "apps-path"), "Dossiers d'applications", "json")
        txt = tk.Text(t, height=14, font=("Consolas", 10), wrap="none")
        txt.grid(row=row, column=0, columnspan=3, sticky="ew")
        f.widget = txt

    def _tab_raw(self):
        t = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(t, text="JSON brut")
        self.raw = tk.Text(t, font=("Consolas", 10), wrap="none")
        self.raw.pack(fill="both", expand=True)
        bar = ttk.Frame(t)
        bar.pack(fill="x", pady=(6, 0))
        ttk.Button(bar, text="Appliquer au formulaire", command=self._apply_raw).pack(side="left")
        ttk.Label(bar, text="Les secrets sont visibles ici.", foreground="#777").pack(side="left", padx=10)

    def _refresh_raw(self):
        self.raw.delete("1.0", "end")
        self.raw.insert("1.0", json.dumps(self.data, indent=4, ensure_ascii=False))

    def _apply_raw(self):
        try:
            parsed = json.loads(self.raw.get("1.0", "end"))
            if not isinstance(parsed, dict):
                raise ValueError("la racine doit être un objet")
        except ValueError as e:
            messagebox.showerror("JSON invalide", str(e))
            return
        self.data = parsed
        self.original = copy.deepcopy(parsed)
        for f in self.fields:
            f.load(parsed)
        self.status.set("JSON appliqué au formulaire (pas encore enregistré).")


# ================================================================= LANCEMENT
if __name__ == "__main__":
    forced = "--setup" in sys.argv
    if forced or not os.path.exists(SETTINGS_PATH):
        run_setup()
        if forced:
            input( "Setup terminé. Appuyez sur Entrée pour fermer..." )
            sys.exit(0)
    SettingsApp().mainloop()