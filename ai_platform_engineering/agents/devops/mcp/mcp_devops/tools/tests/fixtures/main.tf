provider "kubernetes" {
  config_path = "~/.kube/config"
}

# 1. Namespace for logical isolation
resource "kubernetes_namespace" "finance_system" {
  metadata {
    name = "finance-production"
    labels = {
      environment = "production"
      tier        = "backend"
    }
  }
}

# 2. ConfigMap for non-sensitive application settings
resource "kubernetes_config_map" "bank_app_config" {
  metadata {
    name      = "bank-app-v1-config"
    namespace = kubernetes_namespace.finance_system.metadata[0].name
  }

  data = {
    API_TIMEOUT      = "30s"
    LOG_LEVEL        = "info"
    CURRENCY_DEFAULT = "USD"
  }
}

# 3. Secret for sensitive data (e.g., DB connection strings)
resource "kubernetes_secret" "bank_app_secrets" {
  metadata {
    name      = "bank-app-db-credentials"
    namespace = kubernetes_namespace.finance_system.metadata[0].name
  }

  data = {
    DB_PASSWORD = "super-secret-password" # In production, use a secret manager
  }

  type = "Opaque"
}

# 4. Deployment with Resource Limits and Probes
resource "kubernetes_deployment" "bank_app_deployment" {
  metadata {
    name      = "my-first-bank-app-deployment"
    namespace = kubernetes_namespace.finance_system.metadata[0].name
    labels = {
      app = "my-first-bank-app"
    }
  }

  spec {
    replicas = 3
    selector {
      match_labels = {
        app = "my-first-bank-app"
      }
    }

    template {
      metadata {
        labels = {
          app = "my-first-bank-app"
        }
      }

      spec {
        container {
          image = "my-registry/my-first-bank-app:1.2.0"
          name  = "bank-app-container"

          port {
            container_port = 8080
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map.bank_app_config.metadata[0].name
            }
          }

          env {
            name = "DB_PASSWORD"
            value_from {
              secret_key_ref {
                name = kubernetes_secret.bank_app_secrets.metadata[0].name
                key  = "DB_PASSWORD"
              }
            }
          }

          resources {
            limits = {
              cpu    = "500m"
              memory = "512Mi"
            }
            requests = {
              cpu    = "250m"
              memory = "256Mi"
            }
          }

          liveness_probe {
            http_get {
              path = "/healthz"
              port = 8080
            }
            initial_delay_seconds = 30
            period_seconds        = 10
          }

          readiness_probe {
            http_get {
              path = "/ready"
              port = 8080
            }
            initial_delay_seconds = 5
            period_seconds        = 5
          }
        }
      }
    }
  }
}

# 5. Service to expose the app internally
resource "kubernetes_service" "bank_app_service" {
  metadata {
    name      = "bank-app-svc"
    namespace = kubernetes_namespace.finance_system.metadata[0].name
  }
  spec {
    selector = {
      app = kubernetes_deployment.bank_app_deployment.metadata[0].labels.app
    }
    port {
      port        = 80
      target_port = 8080
    }
    type = "ClusterIP"
  }
}

# 6. Horizontal Pod Autoscaler for scalability
resource "kubernetes_horizontal_pod_autoscaler_v2" "bank_app_hpa" {
  metadata {
    name      = "bank-app-hpa"
    namespace = kubernetes_namespace.finance_system.metadata[0].name
  }

  spec {
    max_replicas = 10
    min_replicas = 3
    scale_target_ref {
      api_version = "apps/v1"
      kind        = "Deployment"
      name        = kubernetes_deployment.bank_app_deployment.metadata[0].name
    }

    metric {
      type = "Resource"
      resource {
        name = "cpu"
        target {
          type               = "Utilization"
          average_utilization = 70
        }
      }
    }
  }
}

# 7. Ingress for external access
resource "kubernetes_ingress_v1" "bank_app_ingress" {
  metadata {
    name      = "bank-app-ingress"
    namespace = kubernetes_namespace.finance_system.metadata[0].name
    annotations = {
      "kubernetes.io/ingress.class" = "nginx"
    }
  }

  spec {
    rule {
      host = "bank-app.example.com"
      http {
        path {
          path = "/"
          backend {
            service {
              name = kubernetes_service.bank_app_service.metadata[0].name
              port {
                number = 80
              }
            }
          }
        }
      }
    }
  }
}
