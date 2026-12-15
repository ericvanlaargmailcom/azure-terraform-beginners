terraform {
  required_version = ">= 1.10.0, < 2.0.0"
  backend "local" {
    path = "demo.tfstate"
  }
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "= 4.50.0"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
}

resource "azurerm_resource_group" "demo" {
  name     = var.resource_group
  location = local.region

  # Preserve group metadata in its original region after a partial deployment.
  lifecycle {
    ignore_changes = [location]
  }
}

locals {
  group  = azurerm_resource_group.demo.name
  region = "belgiumcentral"
}

resource "azurerm_virtual_network" "demo" {
  name                = "demo-vnet"
  resource_group_name = local.group
  location            = local.region
  address_space       = ["10.42.0.0/16"]
}

resource "azurerm_subnet" "web" {
  name                 = "web"
  resource_group_name  = local.group
  virtual_network_name = azurerm_virtual_network.demo.name
  address_prefixes     = ["10.42.1.0/24"]
}

resource "azurerm_public_ip" "web" {
  name                = "web-ip"
  resource_group_name = local.group
  location            = local.region
  sku                 = "Standard"
  allocation_method   = "Static"
}

resource "azurerm_network_security_group" "web" {
  name                = "web-nsg"
  resource_group_name = local.group
  location            = local.region

  security_rule {
    name                       = "AllowPublicHTTP"
    priority                   = 100
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "80"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }

  # Override Azure's default inbound VNet and load balancer allowances.
  security_rule {
    name                       = "DenyOtherInbound"
    priority                   = 110
    direction                  = "Inbound"
    access                     = "Deny"
    protocol                   = "*"
    source_port_range          = "*"
    destination_port_range     = "*"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }
}

resource "azurerm_network_interface" "web" {
  name                = "web-nic"
  resource_group_name = local.group
  location            = local.region
  ip_configuration {
    name                          = "primary"
    subnet_id                     = azurerm_subnet.web.id
    private_ip_address_allocation = "Dynamic"
    public_ip_address_id          = azurerm_public_ip.web.id
  }
}

resource "azurerm_network_interface_security_group_association" "web" {
  network_interface_id      = azurerm_network_interface.web.id
  network_security_group_id = azurerm_network_security_group.web.id
}

resource "azurerm_linux_virtual_machine" "web" {
  depends_on                      = [azurerm_network_interface_security_group_association.web]
  name                            = "demo-web"
  resource_group_name             = local.group
  location                        = local.region
  size                            = "Standard_B1s"
  network_interface_ids           = [azurerm_network_interface.web.id]
  admin_username                  = "azureuser"
  disable_password_authentication = false
  admin_password                  = var.admin_password
  os_disk {
    caching              = "ReadWrite"
    storage_account_type = "StandardSSD_LRS"
    disk_size_gb         = 32
  }
  source_image_reference {
    publisher = "Canonical"
    offer     = "ubuntu-24_04-lts"
    sku       = "server"
    version   = "latest"
  }
  custom_data = filebase64("${path.module}/cloud-init.yaml")
}

output "public_ip" {
  value = azurerm_public_ip.web.ip_address
}
