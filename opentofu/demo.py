"""One-time Cloud Shell setup for a fresh demo."""
import argparse
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys

os.chdir(Path(__file__).resolve().parent)
os.umask(0o077)
settings = Path("demo.auto.tfvars.json")


def azure(*args):
    return json.loads(subprocess.check_output(
        ["az", *args, "--only-show-errors", "-o", "json"], text=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true", required=True)
    parser.add_argument("--subscription", help="Expliciete MSDN-ID bij afwijkende naam")
    args = parser.parse_args()
    if Path("demo.tfstate").exists() or Path("demo.tfstate.backup").exists():
        sys.exit("Bestaande demo-state gevonden. Instellingen blijven ongewijzigd.")
    accounts = [a for a in azure("account", "list") if a["state"] == "Enabled"]
    if not settings.exists():
        matches = [a for a in accounts if (a["id"] == args.subscription
                   if args.subscription else "msdn" in a["name"].lower())]
        if len(matches) != 1:
            sys.exit("Geen unieke MSDN-match. Controleer az account list -o table "
                     "en voeg --subscription met de MSDN-ID toe.")
        values = dict(subscription_id=matches[0]["id"],
                      resource_group="rg-tofu-demo-" + secrets.token_hex(5),
                      admin_password=os.getenv("TF_VAR_admin_password")
                      or "Aa9!" + secrets.token_hex(16))
    else:
        values = json.loads(settings.read_text())
        if args.subscription and args.subscription != values["subscription_id"]:
            sys.exit("Het opgeslagen abonnement wijkt af.")
    sub = values["subscription_id"]
    group = values["resource_group"]
    account = next((a for a in accounts if a["id"] == sub), None)
    if not account:
        sys.exit("Opgeslagen abonnement is niet actief of toegankelijk.")
    print(account["name"], sub, group, flush=True)
    if azure("group", "exists", "--subscription", sub, "--name", group) is not False:
        sys.exit("De groep bestaat al of kon niet worden gecontroleerd.")
    if not settings.exists():
        with settings.open("x") as f:
            json.dump(values, f, indent=2)
    elif "client_ipv4" in values:
        del values["client_ipv4"]
        temp = settings.with_name(".migration.tfvars.json")
        with temp.open("x") as f:
            json.dump(values, f, indent=2)
        temp.replace(settings)
    print("Voorbereiding klaar. Start met tofu fmt en tofu init.")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
