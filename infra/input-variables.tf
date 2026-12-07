variable "resource-group-name" {
  default = "rg-juai"
  type    = string
}

variable "location" {
  type    = string
  default = "swedencentral"
}

variable "project_name" {
  default = "juai"
}

variable "acr_name" {
  default = "juai"
}

variable "image_tag" {
  default = "latest"
}

