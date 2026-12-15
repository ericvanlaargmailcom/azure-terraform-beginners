# OpenTofu op Azure

Deze branch bouwt een nieuwe demo in West-Europa. Gebruik een verse clone van
`demo/opentofu` en werk in `opentofu/`. De lokale state staat in
`opentofu/demo.tfstate`. Bewaar die veilig tot na het opruimen.
Kopieer geen bestaande state of backendconfiguratie. De slides in docs/
beschrijven de oorspronkelijke Terraform-oefening.

## Voorbereiden

Gebruik Bash, Azure CLI en OpenTofu (getest met 1.10.6 en AzureRM 4.50.0).
Het testabonnement moet Microsoft.Compute en Microsoft.Network al geregistreerd
hebben en B1s toestaan. Automatische providerregistratie is uitgeschakeld.

```bash
cd opentofu
tofu fmt
tofu init
tofu validate
az login
az account list --query "[?state=='Enabled'].[name,id]" -o table
```

Kies expliciet de ID van je MSDN-testabonnement. Gebruik het publieke IPv4-adres
van je eigen internetverbinding en een eigen OpenSSH-sleutel (Ed25519 of RSA
van minimaal 2048 bits). Maak zo nodig lokaal een nieuwe sleutel met
`ssh-keygen -t ed25519 -f ~/.ssh/tofu-demo`. Gebruik alleen het .pub-bestand
als invoer. Houd deze shell open voor de hele oefening.

```bash
read -rp 'MSDN subscription ID: ' TF_VAR_subscription_id
read -rp 'Eigen publieke IPv4 zonder /32: ' TF_VAR_client_ipv4
export TF_VAR_subscription_id TF_VAR_client_ipv4
export TF_VAR_ssh_public_key="$(cat ~/.ssh/tofu-demo.pub)"
export TF_VAR_resource_group="rg-tofu-demo-$(date -u +%Y%m%d%H%M%S)"
az account show --subscription "$TF_VAR_subscription_id" --query '[name,id]' -o table
```

Controleer de identiteit en het abonnement. Start alleen met een lege state en
een ongebruikte groepsnaam. Bewaar de variabelen voor het opruimen.

```bash
if [[ ! -e demo.tfstate && "$(az group exists --subscription "$TF_VAR_subscription_id" --name "$TF_VAR_resource_group")" == false ]]; then
  tofu plan -input=false -out=demo.tfplan && tofu show demo.tfplan
else
  echo 'Stop en controleer state, Azure-toegang en groepsnaam.'
fi
```

Verwacht acht toevoegingen zonder wijzigingen of verwijderingen. De VM bevat
een 32 GiB Standard SSD. Controleer de /32-regel voor TCP 22 en 80 en de
kosten voor VM, schijf, verkeer en statisch IP. Behandel het plan als privé.

## Alleen na akkoord

Het toepassen van een opgeslagen plan vraagt geen tweede bevestiging.

```bash
tofu apply demo.tfplan
ip=$(tofu output -raw public_ip)
ssh -i ~/.ssh/tofu-demo azureuser@"$ip" 'cloud-init status --wait'
curl -fsS "http://$ip/"
```

Test vanaf het toegestane IP. Cloud-init installeert Apache bij de eerste
start. Na enkele minuten hoort de pagina “Apache werkt!” te tonen.

## Opruimen

Gebruik dezelfde map, state, invoerwaarden en hetzelfde abonnement. Voeg
geen andere resources toe aan de demogroep. Controleer dat uitsluitend de
demo verdwijnt en bevestig het destroy-plan interactief.

```bash
tofu state list
tofu destroy
az group exists --subscription "$TF_VAR_subscription_id" --name "$TF_VAR_resource_group"
```

De laatste opdracht hoort `false` te geven. Alleen de VM stoppen laat kosten
voor onder meer de schijf en het IP doorlopen. Verwijder het opgeslagen plan
na afloop en commit nooit state, sleutels of plannen.
