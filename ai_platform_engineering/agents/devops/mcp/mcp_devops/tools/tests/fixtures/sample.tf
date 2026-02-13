provider "kubernetes" {
  config_path = "~/.kube/config"
}

resource "kubernetes_namespace" "finance_system" {
  metadata {
    name = "finance-production"
    labels = {
      environment = "production"
      tier        = "backend"
    }
  }
}

resource "kubernetes_config_map" "bank_app_config" {
  metadata {
    name      = "bank-app-v1-config"
    namespace = "${kubernetes_namespace.finance_system.metadata[0].name}"
  }

  data = {
    API_TIMEOUT     = "30s"
    LOG_LEVEL       = "info"
    CURRENCY_DEFAULT = "USD"
  }
}
