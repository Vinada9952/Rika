"""Ligne de commande : `rika [run|setup|settings|gui|server|version]`."""
import sys

from rika import __version__

USAGE = """usage: rika [commande]

commandes :
  run        démarre l'assistant (par défaut)
  setup      installe et initialise Rika (--help pour les options)
  settings   modifie les réglages
  gui        lance l'interface graphique seule
  chart      affiche un diagramme (JSON sur l'entrée standard, usage interne)
  server     lance le serveur de synchronisation de conversation
  version    affiche la version
"""


def main(argv: "list | None" = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    command = args.pop(0) if args else "run"
    # imports tardifs : `rika setup` ne doit pas charger pygame, opencv...
    if command in ("version", "--version", "-V"):
        print(f"Rika {__version__}")
        return 0
    if command in ("-h", "--help", "help"):
        print(USAGE)
        return 0
    if command == "setup":
        from rika.setup_wizard import main as setup_main
        return setup_main(args)
    if command == "settings":
        from rika.settings_editor import main as settings_main
        return settings_main()
    if command == "server":
        from rika.server import main as server_main
        return server_main()
    if command == "gui":
        from rika.ui.overlay import run as gui_run
        return gui_run()
    if command == "chart":
        from rika.ui.charts import main as chart_main
        return chart_main()
    if command == "run":
        from rika.app import main as app_main
        app_main()
        return 0
    print(USAGE)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
