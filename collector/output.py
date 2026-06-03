"""Formatage et écriture des sorties CLI collectées."""
from pathlib import Path


def format_block(hostname: str, command: str, output: str) -> str:
    """Formate un bloc compatible pe_inventory.py :

        HOSTNAME#commande
        <sortie>
        <ligne vide>
    """
    body = output.rstrip("\n")
    return f"{hostname}#{command}\n{body}\n\n"


def assemble_device_output(hostname: str, pairs) -> str:
    """Concatène les blocs (commande, sortie) dans l'ordre fourni."""
    return "".join(format_block(hostname, cmd, out) for cmd, out in pairs)


def output_path(outdir, device_type: str, hostname: str) -> Path:
    """Chemin du fichier de sortie : <outdir>/<type>/<hostname>.txt."""
    return Path(outdir) / device_type / f"{hostname}.txt"


def write_device_output(outdir, device_type: str, hostname: str, text: str) -> Path:
    """Écrit le fichier consolidé d'un équipement (crée les dossiers)."""
    path = output_path(outdir, device_type, hostname)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def write_summary(outdir, successes, failures) -> Path:
    """Écrit out/_run_summary.txt avec les OK et les échecs (avec raison)."""
    lines = [f"OK ({len(successes)}):"]
    lines += [f"  {h}" for h in successes]
    lines.append("")
    lines.append(f"ECHECS ({len(failures)}):")
    lines += [f"  {h}: {reason}" for h, reason in failures]
    path = Path(outdir) / "_run_summary.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
