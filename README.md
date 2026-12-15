# OpenTofu op Azure

Deze branch bouwt een nieuwe demo in West-Europa. Gebruik een verse clone van
`demo/opentofu` en werk in `opentofu/`. De lokale state staat in
`opentofu/demo.tfstate`. Bewaar die veilig tot na het opruimen.
Kopieer geen bestaande state of backendconfiguratie. De slides in docs/
beschrijven de oorspronkelijke Terraform-oefening.

## Eenmalig vóór de demo

Gebruik Azure Cloud Shell (Bash) met persistente privéopslag, Python 3, Azure CLI
en OpenTofu 1.10.6. Microsoft.Compute en Microsoft.Network moeten geregistreerd
zijn. Controleer met `az account list -o table` welk abonnement MSDN is.

Open https://api.ipify.org in je eigen browser. Plak het getoonde IPv4-adres
bij de volgende stap. Het uitgaande adres van Cloud Shell is anders.

```bash
cd opentofu
read -rp 'Publiek IPv4 van je browser: ' ip
python3 demo.py --prepare "$ip"
```

Bij precies één actief abonnement met MSDN in de naam kiest het script dat
abonnement. Bij een afwijkende naam of meerdere matches voeg je aan de
voorbereidingsopdracht `--subscription` en de gecontroleerde MSDN-ID toe.
Controleer de getoonde naam, ID, groepsnaam en het IP vóór de demo.

Het script kiest een unieke groepsnaam en gebruikt het eerder geëxporteerde
`TF_VAR_admin_password` of genereert een willekeurig wachtwoord voor azureuser.
De vier waarden staan lokaal in `demo.auto.tfvars.json`, uitgesloten van Git.
Bewaar dit bestand, het plan en de state privé. Ze bevatten het wachtwoord.
Gebruik een schone map zonder andere variabelenbestanden. Blijf op dezelfde
internetverbinding en controleer vooraf of het publieke adres nog klopt.

## Tijdens de demo

```bash
python3 demo.py
```

Dit controleert het abonnement en de beschikbaarheid van de groepsnaam,
draait fmt -check, init, validate en plan zonder invoer en stopt vóór apply.
Verwacht acht toevoegingen zonder wijzigingen of verwijderingen. Controleer
de /32-regel voor TCP 22 en 80 en de kosten van B1s, 32 GiB Standard SSD,
statisch IP en dataverkeer. Gebruik alleen een vers, geslaagd plan.

## Alleen na akkoord

Het toepassen van een opgeslagen plan vraagt geen tweede bevestiging.

```bash
tofu apply demo.tfplan
ip=$(tofu output -raw public_ip)
ssh azureuser@"$ip" 'cloud-init status --wait'
curl -fsS "http://$ip/"
```

Voer SSH en curl uit vanaf het toegestane IP. Kopieer bij Cloud Shell het VM-adres naar je lokale terminal. Cloud-init installeert Apache bij de eerste
start. Na enkele minuten hoort de pagina “Apache werkt!” te tonen.

## Opruimen

Gebruik dezelfde map, state, invoerwaarden en hetzelfde abonnement. Voeg
geen andere resources toe aan de demogroep. Controleer dat uitsluitend de
demo verdwijnt en bevestig het destroy-plan interactief.

```bash
tofu state list
tofu destroy
az group exists --subscription "$(jq -r .subscription_id demo.auto.tfvars.json)" --name "$(jq -r .resource_group demo.auto.tfvars.json)"
```

De laatste opdracht hoort `false` te geven. Alleen de VM stoppen laat kosten
voor onder meer de schijf en het IP doorlopen. Verwijder het opgeslagen plan,
het lokale instellingenbestand en de stateback-ups na bevestigde verwijdering. Voer daarna `unset TF_VAR_admin_password` uit. Commit nooit state, wachtwoorden of plannen.
