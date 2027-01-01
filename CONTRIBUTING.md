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
3. **Nada se integra en `master` sin la autorización expresa del programador.**
4. El código Python sigue el estándar PEP 8.

La única excepción a la regla 1 es la creación inicial del repositorio.

## Preparar el entorno

Hace falta Python 3.13 o posterior. En PowerShell, desde la carpeta del
proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m playwright install chromium webkit
```

Si la ruta de la carpeta es muy larga, crea el entorno en otra más corta.

## Comprobar los cambios

```powershell
ruff check .
ruff format --check .
pytest --cov
python -m felicitacion
```

El último comando genera la página en `dist`. Las mismas comprobaciones se
ejecutan en cada pull request.
