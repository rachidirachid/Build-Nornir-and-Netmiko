"""Construction de l'inventaire Nornir en mémoire à partir d'un CSV."""
import csv

from nornir.core import Nornir
from nornir.core.inventory import (
    ConnectionOptions,
    Defaults,
    Group,
    Groups,
    Host,
    Hosts,
    Inventory,
    ParentGroups,
)
from nornir.core.plugins.runners import RunnersPluginRegister

REQUIRED_COLUMNS = ["hostname", "ip", "type", "username", "password"]

TYPE_TO_DEVICE_TYPE = {
    "ASR-920": "cisco_ios",
    "ME-3600X": "cisco_ios",
    "PE Route Reflector": "cisco_ios",
}
DEFAULT_DEVICE_TYPE = "cisco_ios"


def resolve_platform(row) -> str:
    """device_type Netmiko : colonne 'platform' si présente, sinon mapping du type."""
    explicit = (row.get("platform") or "").strip()
    if explicit:
        return explicit
    return TYPE_TO_DEVICE_TYPE.get((row.get("type") or "").strip(), DEFAULT_DEVICE_TYPE)


def read_devices(csv_path) -> list:
    """Lit et valide le CSV d'équipements ; renvoie une liste de dicts."""
    with open(csv_path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        fields = reader.fieldnames or []
        missing = [c for c in REQUIRED_COLUMNS if c not in fields]
        if missing:
            raise ValueError(f"Colonnes manquantes dans {csv_path}: {missing}")
        devices = []
        for row in reader:
            if not (row.get("hostname") or "").strip():
                continue
            devices.append({
                "hostname": row["hostname"].strip(),
                "ip": (row.get("ip") or "").strip(),
                "type": (row.get("type") or "").strip(),
                "username": (row.get("username") or "").strip(),
                "password": row.get("password") or "",  # pas de strip : mot de passe brut
                "platform": resolve_platform(row),
            })
        return devices


def build_inventory(devices) -> Inventory:
    """Construit un objet Inventory Nornir, groupé par type d'équipement."""
    hosts = Hosts()
    groups = Groups()
    for d in devices:
        group_name = d["type"]
        if group_name not in groups:
            groups[group_name] = Group(name=group_name)
        netmiko_opts = ConnectionOptions(
            hostname=d["ip"],
            username=d["username"],
            password=d["password"],
            platform=d["platform"],
        )
        hosts[d["hostname"]] = Host(
            name=d["hostname"],
            hostname=d["ip"],
            username=d["username"],
            password=d["password"],
            platform=d["platform"],
            groups=ParentGroups([groups[group_name]]),
            data={"type": d["type"]},
            connection_options={"netmiko": netmiko_opts},
        )
    return Inventory(hosts=hosts, groups=groups, defaults=Defaults())


def build_nornir(inventory: Inventory, workers: int) -> Nornir:
    """Construit l'objet Nornir avec un runner threadé."""
    RunnersPluginRegister.auto_register()
    runner = RunnersPluginRegister.get_plugin("threaded")(num_workers=workers)
    return Nornir(inventory=inventory, runner=runner)
