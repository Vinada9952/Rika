"""Lecture / écriture JSON utilisées dans tout le projet."""
import json
import os
import tempfile


class Json:
    @staticmethod
    def write(informations, json_name: str, private: bool = False):
        """Écrit un fichier JSON de façon atomique.

        Le fichier est d'abord écrit à côté puis renommé : une interruption en cours
        d'écriture ne laisse donc jamais un fichier tronqué (historique de conversation,
        réglages). `private=True` restreint l'accès au propriétaire (clés API, mots de passe).
        """
        json_object = json.dumps(informations, indent=4, default=str)
        directory = os.path.dirname(os.path.abspath(json_name))
        os.makedirs(directory, exist_ok=True)
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as outfile:
                outfile.write(json_object)
            if private and os.name == "posix":
                os.chmod(tmp_path, 0o600)
            os.replace(tmp_path, json_name)
        except BaseException:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise

    @staticmethod
    def read(json_name: str):
        with open(json_name, "r", encoding="utf-8") as infile:
            return json.load(infile)
