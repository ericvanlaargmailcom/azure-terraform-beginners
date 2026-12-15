"""One-time Cloud Shell setup and unattended plan for a fresh demo."""
import argparse
import ipaddress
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


def public_ip(value):
    ip = ipaddress.IPv4Address(value)
    if not ip.is_global or ip.is_multicast:
        raise ValueError("Gebruik het publieke IPv4-adres van je browser.")
    return str(ip)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", type=public_ip, metavar="IPV4")
    parser.add_argument("--subscription", help="Expliciete MSDN-ID bij afwijkende naam")
    args = parser.parse_args()
    if args.subscription and not args.prepare:
        parser.error("--subscription hoort bij --prepare")
    if Path("demo.tfstate").exists() or Path("demo.tfstate.backup").exists():
        sys.exit("Bestaande demo-state gevonden. Geen nieuw plan gemaakt.")
    if not args.prepare and not settings.exists():
        sys.exit("Voer vooraf python3 demo.py --prepare IPv4 uit. Zie README.")
    if args.prepare and settings.exists():
        sys.exit("Instellingen bestaan al. Gebruik python3 demo.py voor het plan.")

    accounts = [a for a in azure("account", "list") if a["state"] == "Enabled"]
    if args.prepare:
        matches = [a for a in accounts if (a["id"] == args.subscription
                   if args.subscription else "msdn" in a["name"].lower())]
        if len(matches) != 1:
            sys.exit("Geen unieke MSDN-match. Controleer az account list -o table "
                     "en voeg --subscription met de MSDN-ID toe.")
        values = dict(subscription_id=matches[0]["id"],
                      resource_group="rg-tofu-demo-" + secrets.token_hex(5),
                      client_ipv4=args.prepare,
                      admin_password=os.getenv("TF_VAR_admin_password")
                      or "Aa9!" + secrets.token_hex(16))
    else:
        values = json.loads(settings.read_text())
    sub = values["subscription_id"]
    group = values["resource_group"]
    account = next((a for a in accounts if a["id"] == sub), None)
    if not account:
        sys.exit("Opgeslagen abonnement is niet actief of toegankelijk.")
    print(account["name"], sub, group, public_ip(values["client_ipv4"]), flush=True)
    if azure("group", "exists", "--subscription", sub, "--name", group) is not False:
        sys.exit("De groep bestaat al of kon niet worden gecontroleerd.")
    if args.prepare:
        with settings.open("x") as f:
            json.dump(values, f, indent=2)
        print("Voorbereiding klaar. Start de demo met python3 demo.py")
        return

    for command in (["fmt", "-check"], ["init", "-input=false"], ["validate"],
                    ["plan", "-input=false", f"-var-file={settings}", "-out=demo.tfplan"]):
        subprocess.run(["tofu", *command], check=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
