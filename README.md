# OpenTofu op Azure

Deze branch bouwt een nieuwe demo in Belgium Central. Gebruik een verse clone van
`demo/opentofu` en werk in `opentofu/`. De lokale state staat in
`opentofu/demo.tfstate`. Bewaar die veilig tot na het opruimen.
Kopieer geen bestaande state of backendconfiguratie. De slides in docs/
beschrijven de oorspronkelijke Terraform-oefening.

## Hervatten na een 403 in West-Europa

Werk in dezelfde map met de bestaande state en instellingen. Sla de voorbereiding
over. De bestaande groep houdt haar metadatalocatie in West-Europa. De VM en
het netwerk komen in Belgium Central. Nieuwe groepen gebruiken Belgium Central.

Voer in `opentofu/` eerst deze controles uit.

```bash
git pull --ff-only
tofu state list
az vm list-skus --subscription "$(jq -r .subscription_id demo.auto.tfvars.json)" --location belgiumcentral --size Standard_B1s --resource-type virtualMachines --all --query "[?name=='Standard_B1s'].{SKU:name,Restrictions:restrictions}" -o json
```

Controleer of de SKU verschijnt zonder regiobeperking. Dit garandeert geen
capaciteit of toegang tot netwerkresources. Ga door bij “Tijdens de demo”.
Als alleen `azurerm_resource_group.demo` in de state staat, verwacht je zeven
toevoegingen. Stop bij vervanging of verwijdering.

## Eenmalig vóór de demo

Gebruik Azure Cloud Shell (Bash) met persistente privéopslag, Python 3, Azure CLI
en OpenTofu 1.10.6. Microsoft.Compute en Microsoft.Network moeten geregistreerd
zijn. Controleer met `az account list -o table` welk abonnement MSDN is.

Voer vanuit de repository het volgende uit.

```bash
cd opentofu
python3 demo.py --prepare
```

Het script kiest het enige actieve abonnement met MSDN in de naam. Bij een
afwijkende naam of meerdere matches voeg je `--subscription` en de gecontroleerde
MSDN-ID toe. Controleer het getoonde abonnement en de nieuwe groepsnaam.
Het script bewaart de instellingen in het lokale bestand `demo.auto.tfvars.json`.
Het gebruikt TF_VAR_admin_password indien ingesteld en genereert anders een
willekeurig VM-wachtwoord. Bij een eerdere voorbereiding verwijdert het alleen
het overbodige IP-veld. Houd dit bestand, plannen en state privé.

## Tijdens de demo

```bash
tofu fmt
tofu init
tofu validate
tofu plan
```

Bij een lege state verwacht je acht toevoegingen zonder wijzigingen of verwijderingen. De NSG laat
alleen inkomend TCP-verkeer op poort 80 toe. SSH is ook binnen het VNet
geblokkeerd. Controleer de kosten van B1s, 32 GiB Standard SSD, statisch IP en
dataverkeer. Gebruik geen eerder opgeslagen plan.

## Na akkoord

Voer `tofu apply` uit, controleer het nieuwe plan en bevestig met `yes`.
Cloud-init kan nog enkele minuten bezig zijn. Test de openbare pagina met

```bash
curl -fsS "http://$(tofu output -raw public_ip)/"
```

Verwacht “Apache werkt!”. Publiceer geen gevoelige gegevens via HTTP.

## Opruimen

Gebruik dezelfde map en instellingen. Controleer dat alleen de demo verdwijnt
en bevestig het destroy-plan met `yes`.

```bash
tofu state list
tofu destroy
az group exists --subscription "$(jq -r .subscription_id demo.auto.tfvars.json)" --name "$(jq -r .resource_group demo.auto.tfvars.json)"
```

De laatste opdracht hoort `false` te geven. Verwijder daarna lokale plannen,
het instellingenbestand en de stateback-ups van deze demo.
