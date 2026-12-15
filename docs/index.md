# OpenTofu op Azure voor beginners

*Live demo met Eric van Laar · Aino Cloud Solutions*

In deze demo zet je een webserver op in **Belgium Central**. Je leest eerst welke
resources OpenTofu wil maken, controleert daarna of Apache via het openbare
IP-adres antwoordt en ruimt tot slot alles weer op.

## Wat bouwen we?

In [main.tf](https://github.com/ericvanlaargmailcom/azure-terraform-beginners/blob/demo/opentofu/opentofu/main.tf) beschrijf je hoe de infrastructuur
eruit moet zien. OpenTofu bepaalt de volgorde aan de hand van de verwijzingen
tussen resources. De netwerkinterface heeft bijvoorbeeld het ID van het subnet
nodig. OpenTofu maakt daarom eerst het subnet aan.

| Onderdeel | Wat zie je in het plan? |
| --- | --- |
| Resourcegroep | Een eigen groep met de naam `rg-tofu-demo-…` |
| Netwerk | Een virtueel netwerk en het subnet `web` |
| Verbinding | Een statisch openbaar IP-adres en een netwerkinterface |
| Toegang | Een netwerkbeveiligingsgroep (NSG) en de koppeling met de netwerkinterface |
| Webserver | De VM `demo-web` met Ubuntu 24.04 LTS en een Standard SSD van 32 GiB |

De NSG laat alleen inkomend TCP-verkeer op poort 80 toe. Ook binnen het
virtuele netwerk is SSH geblokkeerd. Bij de eerste start installeert
[cloud-init](https://github.com/ericvanlaargmailcom/azure-terraform-beginners/blob/demo/opentofu/opentofu/cloud-init.yaml) Apache en schrijft het de
startpagina. Gebruik deze openbare HTTP-pagina alleen voor de demo.

## 1. Bereid een nieuwe demo voor

> **Hervat je na een 403 in West-Europa?** Ga in je bestaande map naar de
> [herstelinstructies in de README](https://github.com/ericvanlaargmailcom/azure-terraform-beginners/blob/demo/opentofu/README.md#hervatten-na-een-403-in-west-europa).
> Behoud je state en instellingen. Sla stap 1 over.

Gebruik Azure Cloud Shell in **Bash** met persistente privéopslag, Azure CLI,
Git, Python 3, jq en OpenTofu 1.10.6. Controleer of Microsoft.Compute en
Microsoft.Network in je MSDN-abonnement geregistreerd zijn. Houd rekening
met kosten voor de VM, de schijf, het openbare IP-adres en dataverkeer.

Controleer je abonnement en haal de demobranch op in een nieuwe map.

```bash
az account list -o table
tofu version
git clone --branch demo/opentofu --single-branch https://github.com/ericvanlaargmailcom/azure-terraform-beginners.git tofu-demo
cd tofu-demo/opentofu
python3 demo.py --prepare
```

[demo.py](https://github.com/ericvanlaargmailcom/azure-terraform-beginners/blob/demo/opentofu/opentofu/demo.py) zoekt één actief abonnement met MSDN in
de naam. Bij meerdere treffers of een afwijkende naam voer je
`python3 demo.py --prepare --subscription <MSDN-ID>` uit. Vervang
`<MSDN-ID>` door de gecontroleerde abonnements-ID.

Controleer het getoonde abonnement en de groepsnaam. Blijf voor alle volgende
stappen in dezelfde map. Het bestand `demo.auto.tfvars.json` bevat onder meer
het VM-wachtwoord. OpenTofu houdt in `demo.tfstate` bij welke Azure-resources
bij de configuratie horen. Bewaar beide bestanden privé tot na het opruimen.
Deel ze ook niet tijdens het presenteren.

## 2. Lees het plan

```bash
tofu fmt
tofu init
tofu validate
tofu plan
```

Met `fmt` maak je de opmaak consistent. Met `init` stel je de lokale state in
en installeer je de AzureRM-provider. Daarna controleert `validate` de
configuratie en laat `plan` zien wat er in Azure zou veranderen.

Bij een nieuwe demo verwacht je deze samenvatting.

```text
Plan: 8 to add, 0 to change, 0 to destroy.
```

Kun je de acht resources in de tabel terugvinden? De koppeling van de NSG
aan de netwerkinterface telt apart mee. Staat na een eerdere poging alleen
`azurerm_resource_group.demo` in de state, dan verwacht je zeven toevoegingen.
Stop bij onverwachte wijzigingen, vervangingen of verwijderingen.

## 3. Maak de webserver en test Apache

```bash
tofu apply
```

Controleer het nieuwe plan en bevestig met `yes`. Bekijk in de Azure Portal
hoe de resourcegroep zich vult. Zodra OpenTofu klaar is, lees je het
openbare IP-adres uit en vraag je de startpagina op.

```bash
tofu output -raw public_ip
curl -fsS "http://$(tofu output -raw public_ip)/"
```

Zoek in de HTML naar **Apache werkt!** Je kunt ook `http://<public_ip>/`
openen in je browser. Krijg je nog geen antwoord? Cloud-init kan enkele
minuten nodig hebben. Probeer daarna de curl-opdracht opnieuw.

Voer nog eens `tofu plan` uit. Als de infrastructuur overeenkomt met de
configuratie, stelt OpenTofu geen wijzigingen voor.

## 4. Ruim de demo op

Controleer met `tofu state list` welke resources OpenTofu beheert. Kijk ook
in de Azure Portal of de groep uitsluitend demoresources bevat.

```bash
tofu state list
tofu destroy
```

Lees het verwijderplan en bevestig alleen met `yes` als uitsluitend de demo
verdwijnt. Controleer vervolgens of de resourcegroep weg is.

```bash
az group exists \
  --subscription "$(jq -r .subscription_id demo.auto.tfvars.json)" \
  --name "$(jq -r .resource_group demo.auto.tfvars.json)"
```

De verwachte uitkomst is **`false`**. Krijg je `true`? Bewaar de state en instellingen
en controleer de groep in Azure. Verwijder pas na `false` de lokale plannen,
het instellingenbestand en de stateback-ups van deze demo.
