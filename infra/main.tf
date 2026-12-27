terraform {
  required_providers {
    docker = {
      source = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}
provider "docker" {}
resource "docker_network" "lab" {
  name = "kingmart-private-lab"
}
resource "docker_container" "preview" {
  name = "kingmart-preview"
  image = "kingmart:v1"
  networks_advanced {
    name = docker_network.lab.name
  }
  ports {
    internal = 8080
    external = 8082
    ip = "127.0.0.1"
  }
  env = ["CATALOG_ONLY=1"]
}
