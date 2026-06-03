# Collecteur CLI Cisco (Nornir + Netmiko)

Se connecte en SSH à une liste d'équipements Cisco et sauvegarde les sorties CLI
demandées dans un fichier par équipement (`out/<type>/<hostname>.txt`), au format
consommable par `pe_inventory.py`.

## Entrées

- `devices.csv` — colonnes : `hostname,ip,type,username,password,platform` (platform
  optionnel). **Contient des mots de passe en clair — ne pas committer.** Voir
  `devices.csv.example`.
- `commands/<type>.txt` — une commande par ligne, un fichier par type d'équipement
  (le nom est le type en minuscules avec tirets : `ASR-920` → `commands/asr-920.txt`,
  `PE Route Reflector` → `commands/pe-route-reflector.txt`). Lignes vides et `#` ignorées.

## Mode développement (Python requis)

```powershell
.\setup.ps1                       # crée .venv et installe les dépendances
Copy-Item devices.csv.example devices.csv   # puis éditer devices.csv
.\.venv\Scripts\python.exe collect.py --workers 5
```

## Mode portable (exe autonome, sans Python)

```powershell
.\build.ps1                       # génère dist\collect.exe
```

Copie ensuite `dist\collect.exe`, le dossier `commands\` et `devices.csv` dans un
même dossier sur n'importe quel PC Windows, puis :

```powershell
.\collect.exe --workers 5
```

Les chemins par défaut (`devices.csv`, `commands\`, `out\`) sont résolus **à côté de
l'exe**, donc tu peux le lancer depuis n'importe où.

## Options

```
--devices       CSV des équipements (defaut: devices.csv)
--commands-dir  dossier des commandes par type (defaut: commands)
--outdir        dossier de sortie (defaut: out)
--workers       connexions parallèles (defaut: 10)
--timeout       timeout de lecture par commande, en s (defaut: 30)
--verbose       log détaillé dans out\_run.log
```

> Note : `--timeout` est le délai de lecture par commande. Un équipement injoignable
> reste bloqué le temps du timeout de connexion TCP par défaut de Netmiko (le runner
> threadé isole ce blocage par worker). La raison réelle de l'échec (timeout,
> authentification…) est indiquée dans `out/_run_summary.txt`.

## Sorties

- `out/<type>/<hostname>.txt` — un fichier consolidé par équipement.
- `out/_run_summary.txt` — récapitulatif OK / échecs.
- `out/_run.log` — log d'exécution.
