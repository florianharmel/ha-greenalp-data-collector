"""Check GreenAlp login and export interactively."""

import argparse
import getpass
import warnings
from pathlib import Path

from custom_components.greenalp.client import Client, GreenAlpError
from custom_components.greenalp.normalization import parse_export


def main():
    parser = argparse.ArgumentParser(description="Diagnostiquer un export GreenAlp.")
    parser.add_argument("--csv", type=Path, help="Vérifier un export local sans connexion.")
    args = parser.parse_args()
    stage = "lecture du fichier"
    try:
        if args.csv is not None:
            payload = args.csv.read_bytes()
        else:
            stage = "connexion"
            username = input("Identifiant GreenAlp : ")
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                password = getpass.getpass("Mot de passe GreenAlp : ")
            client = Client(username, password)
            client.login()
            stage = "téléchargement"
            payload = client.export()
        stage = "validation du CSV"
        readings = parse_export(payload)
    except GreenAlpError as error:
        print(f"Échec ({stage}) : {error}.")
        return 1
    except (OSError, EOFError, KeyboardInterrupt, getpass.GetPassWarning):
        print(f"Échec ({stage}).")
        return 1
    available = [day for days in readings.values() for day, value in days.items() if value is not None]
    if available:
        print(f"CSV valide : {len(available)} relevés renseignés. Dernier jour : {max(available)}.")
        return 0
    print("CSV valide, sans consommation renseignée.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
