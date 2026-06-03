"""Chargement des listes de commandes CLI par type d'équipement."""
import re
from pathlib import Path


def normalize_type(device_type: str) -> str:
    """Normalise un type en slug : minuscules, espaces/points -> tirets."""
    slug = device_type.strip().lower()
    slug = re.sub(r"[\s.]+", "-", slug)
    return slug


def command_filename(device_type: str) -> str:
    """Nom du fichier de commandes attendu pour un type donné."""
    return f"{normalize_type(device_type)}.txt"


def load_commands_file(path) -> list:
    """Lit un fichier de commandes : une commande par ligne.

    Ignore les lignes vides et les lignes commençant par '#'.
    """
    commands = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        commands.append(stripped)
    return commands


def load_commands_by_type(commands_dir, types) -> dict:
    """Construit {type: [commandes]} pour chaque type ayant un fichier présent."""
    directory = Path(commands_dir)
    result = {}
    for device_type in set(types):
        candidate = directory / command_filename(device_type)
        if candidate.is_file():
            result[device_type] = load_commands_file(candidate)
    return result
