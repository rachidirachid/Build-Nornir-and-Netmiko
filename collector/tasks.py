"""Tâche Nornir : collecte des commandes CLI sur un équipement via Netmiko."""
from nornir_netmiko.tasks import netmiko_send_command

from collector.output import assemble_device_output


def collect_commands(task, commands_by_type, timeout):
    """Exécute les commandes du type de l'hôte et renvoie le texte consolidé.

    Lève ValueError si aucune commande n'est définie pour le type de l'hôte.
    """
    device_type = task.host.data["type"]
    commands = commands_by_type.get(device_type)
    if not commands:
        raise ValueError(
            f"Aucune commande définie pour le type '{device_type}'"
        )
    pairs = []
    for command in commands:
        result = task.run(
            task=netmiko_send_command,
            command_string=command,
            read_timeout=timeout,
        )
        pairs.append((command, result.result))
    return assemble_device_output(task.host.name, pairs)
