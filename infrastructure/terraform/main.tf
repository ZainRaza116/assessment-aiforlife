terraform {
  required_version = ">= 1.6.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }
}

provider "aws" {
  region = var.region
}

variable "region" {
  type    = string
  default = "us-east-1"
}

# Stubs: VPC, ECS, RDS, SQS, API Gateway would be defined here
# module "networking" { source = "./modules/networking" }
# module "database"   { source = "./modules/database" }
# module "compute"    { source = "./modules/compute" }
# module "queue"      { source = "./modules/queue" }
