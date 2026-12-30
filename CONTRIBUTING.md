# Forma de trabajo

## Ramas (GitFlow)

| Rama | Sale de | Entra en | Uso |
|---|---|---|---|
| `master` | - | - | Versiones publicadas |
| `develop` | `master` | - | Integración del trabajo terminado |
| `feature/*` | `develop` | `develop` | Una tarea del hito |
| `release/*` | `develop` | `master` y `develop` | Preparación de una versión |
| `hotfix/*` | `master` | `master` y `develop` | Corrección urgente de una versión publicada |

## Reglas

1. No se trabaja directamente en `master` ni en `develop`.
2. Cada `feature/*` se integra en `develop` mediante pull request.
3. **Nada se integra en `master` sin la autorización expresa de José Luis.**
4. El código Python sigue PEP 8.

La única excepción a la regla 1 es la creación inicial del repositorio.
