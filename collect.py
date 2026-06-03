#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""collect.py — Collecte automatisée de sorties CLI Cisco via Nornir + Netmiko.

Usage :
  python collect.py --devices devices.csv --commands-dir commands --outdir out \
                    [--workers 10] [--timeout 30]
"""
import argparse
import logging
import sys
from pathlib import Path

from nornir.core.exceptions import NornirSubTaskError

from collector.commands import load_commands_by_type
from collector.inventory import build_inventory, build_nornir, read_devices
from collector.output import write_device_output, write_summary
from collector.tasks import collect_commands


def base_dir() -> Path:
    """Dossier de référence : celui de collect.exe (figé) ou de collect.py (dev)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resolve_path(path) -> Path:
    """Résout un chemin relatif sous base_dir(). Laisse un chemin absolu inchangé."""
    p = Path(path)
    return p if p.is_absolute() else base_dir() / p


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Collecte de sorties CLI Cisco via Nornir + Netmiko."
    )
    parser.add_argument("--devices", default="devices.csv",
                        help="CSV des équipements (defaut: devices.csv)")
    parser.add_argument("--commands-dir", default="commands",
                        help="Dossier des fichiers de commandes par type (defaut: commands)")
    parser.add_argument("--outdir", default="out",
                        help="Dossier de sortie (defaut: out)")
    parser.add_argument("--workers", type=int, default=10,
                        help="Nombre de connexions parallèles (defaut: 10)")
    parser.add_argument("--timeout", type=int, default=30,
                        help="Timeout de lecture par commande, en secondes (defaut: 30)")
    parser.add_argument("--verbose", action="store_true",
                        help="Log détaillé (DEBUG) dans <outdir>/_run.log")
    return parser.parse_args(argv)


def configure_logging(outdir, verbose):
    """Écrit un log détaillé dans <outdir>/_run.log (DEBUG si --verbose, sinon INFO)."""
    Path(outdir).mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(Path(outdir) / "_run.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.DEBUG if verbose else logging.INFO)


def write_results(agg, types_by_host, outdir):
    """Écrit un fichier par hôte réussi + le récapitulatif. Renvoie (ok, échecs)."""
    successes, failures = [], []
    for host_name, multi in agg.items():
        if multi.failed:
            root = next(
                (r.exception for r in reversed(multi)
                 if r.exception and not isinstance(r.exception, NornirSubTaskError)),
                multi.exception,
            )
            failures.append((host_name, repr(root) if root else "échec inconnu"))
            continue
        text = multi[0].result
        write_device_output(outdir, types_by_host[host_name], host_name, text)
        successes.append(host_name)
    write_summary(outdir, successes, failures)
    return successes, failures


def main(argv=None):
    args = parse_args(argv)
    devices_path = resolve_path(args.devices)
    commands_dir = resolve_path(args.commands_dir)
    outdir = resolve_path(args.outdir)

    configure_logging(outdir, args.verbose)
    devices = read_devices(devices_path)
    if not devices:
        print(f"Aucun équipement dans {devices_path}", file=sys.stderr)
        return 1

    commands_by_type = load_commands_by_type(
        commands_dir, [d["type"] for d in devices]
    )
    inventory = build_inventory(devices)
    nr = build_nornir(inventory, args.workers)

    agg = nr.run(
        task=collect_commands,
        commands_by_type=commands_by_type,
        timeout=args.timeout,
    )

    types_by_host = {d["hostname"]: d["type"] for d in devices}
    successes, failures = write_results(agg, types_by_host, outdir)

    print(f"OK: {len(successes)} | Échecs: {len(failures)}")
    if failures:
        for host_name, reason in failures:
            print(f"  ÉCHEC {host_name}: {reason}", file=sys.stderr)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
