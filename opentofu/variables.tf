variable "subscription_id" {
  type = string
  validation {
    condition     = can(regex("^[a-fA-F0-9]{8}(-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}$", var.subscription_id))
    error_message = "Enter the test subscription UUID."
  }
}
variable "resource_group" {
  type = string
  validation {
    condition     = can(regex("^rg-tofu-demo-[a-z0-9-]{4,40}$", var.resource_group))
    error_message = "Use rg-tofu-demo- followed by a unique lowercase suffix."
  }
}
variable "admin_password" {
  type        = string
  sensitive   = true
  nullable    = false
  description = "Unique password for azureuser on the demo VM."
  validation {
    condition     = length(var.admin_password) >= 12 && length(var.admin_password) <= 72
    error_message = "Use 12 to 72 characters."
  }
}
