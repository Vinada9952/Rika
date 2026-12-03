"""Lecture, modification et création de fichiers dans le dossier Téléchargements.

Le nom de fichier vient du modèle de langage : il est donc traité comme une entrée non
fiable (voir safe_download_path) pour qu'il ne puisse jamais sortir du dossier.
"""
from pathlib import Path

from rika import paths
from rika.compat.process import open_with_default_app
from rika.logs import log

authorized_extensions = [
    ".txt", ".py", ".json", ".csv", ".md", ".html", ".css", ".js", ".ts", ".java",
    ".c", ".cpp", ".h", ".hpp", ".cs", ".rb", ".php", ".xml", ".yml", ".yaml", ".ini", ".bat", ".sh", ".ps1",
    ".rtf", ".tex", ".log", ".conf", ".cfg", ".pl", ".go", ".swift", ".rs", ".dart", ".lua", ".r", ".jl", ".sql", ".asm"
]

# Limites : évite de charger un fichier énorme dans la conversation ou d'en écrire un
MAX_READ_BYTES = 1_000_000
MAX_WRITE_CHARS = 2_000_000


class UnsafePathError(ValueError):
    """Nom de fichier refusé (traversée de dossier, nom vide, caractère interdit)."""


def has_allowed_extension(name: str) -> bool:
    return Path(name).suffix.lower() in authorized_extensions


def safe_download_path(name: str) -> Path:
    """Renvoie le chemin d'un fichier du dossier Téléchargements, ou lève UnsafePathError.

    Refuse les séparateurs de dossier, '..', les octets nuls et les liens symboliques
    qui pointeraient hors du dossier.
    """
    if not isinstance(name, str) or not name.strip():
        raise UnsafePathError("nom de fichier vide")
    if "\x00" in name or "/" in name or "\\" in name or name in (".", "..") or name != Path(name).name:
        raise UnsafePathError(f"nom de fichier refusé : {name!r}")
    base = paths.downloads_dir().resolve()
    candidate = (base / name).resolve()
    if candidate.parent != base:
        raise UnsafePathError(f"le fichier sort du dossier Téléchargements : {name!r}")
    return candidate


def getFileList():
    try:
        directory = paths.downloads_dir()
        files = sorted(
            entry.name for entry in directory.iterdir()
            if entry.is_file() and has_allowed_extension(entry.name)
        )
        return files, True
    except Exception as e:
        log( "Error while getting file list", str( e ), "error" )
        return "Erreur lors de la récupération de la liste des fichiers", True

def getFileContent( name ):
    try:
        if not has_allowed_extension( name ):
            return "Extension de fichier non autorisée", True
        path = safe_download_path( name )
        if path.stat().st_size > MAX_READ_BYTES:
            return "Fichier trop volumineux pour être lu", True
        content = path.read_text( encoding="utf-8" )
        return content, True
    except UnsafePathError:
        return "Nom de fichier non autorisé", True
    except Exception as e:
        log( "Error while getting file content", str( e ), "error" )
        return "Erreur lors de la récupération du contenu du fichier", True

def modifyFileContent( name, content ):
    try:
        if not has_allowed_extension( name ):
            return "Extension de fichier non autorisée", True
        if len( content ) > MAX_WRITE_CHARS:
            return "Contenu trop volumineux", True
        path = safe_download_path( name )
        path.write_text( content, encoding="utf-8" )
        return f"Le fichier {name} a bien été modifié", False
    except UnsafePathError:
        return "Nom de fichier non autorisé", True
    except Exception as e:
        log( "Error while modifying file content", str( e ), "error" )
        return "Erreur lors de la modification du contenu du fichier", True

def saveFile( name, content ):
    try:
        if not has_allowed_extension( name ):
            return "Extension de fichier non autorisée", True
        if len( content ) > MAX_WRITE_CHARS:
            return "Contenu trop volumineux", True
        path = safe_download_path( name )
        paths.ensure_dir( path.parent )
        try:
            # mode 'x' : échoue si le fichier existe déjà (pas de condition de concurrence)
            with open( path, 'x', encoding="utf-8" ) as file:
                file.write( content )
        except FileExistsError:
            return f"Le fichier {name} existe déjà", True
        try:
            open_with_default_app( path )
        except OSError as e:
            log( "Error while opening created file", str( e ), "warning" )
        return f"Le fichier {name} a bien été créé", False
    except UnsafePathError:
        return "Nom de fichier non autorisé", True
    except Exception as e:
        log( "Error while creating file", str( e ), "error" )
        return "Erreur lors de la création du fichier", True
