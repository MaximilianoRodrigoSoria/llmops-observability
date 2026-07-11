<p align="center">
<a href="https://www.linkedin.com/in/soriamaximilianorodrigo/" target="_blank" rel="noopener noreferrer">
<img width="100%" height="100%" src="docs/img/banner.gif" alt="llmops-observability"></a>
</p>

<p align="center">
  <a href="#"><img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white&style=flat-square" alt="Python"></a>
  <a href="#"><img src="https://img.shields.io/badge/Observabilidad-Langfuse-14B8A6?style=flat-square" alt="Langfuse"></a>
  <a href="#"><img src="https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white&style=flat-square" alt="Docker"></a>
  <a href="#"><img src="https://img.shields.io/badge/CI%2FCD-GitHub_Actions-2088FF?logo=githubactions&logoColor=white&style=flat-square" alt="CI/CD"></a>
  <a href="#"><img src="https://img.shields.io/badge/M%C3%A9tricas-Prometheus_%7C_Grafana-22D3EE?logo=prometheus&logoColor=white&style=flat-square" alt="Metricas"></a>
</p>

<p align="center">
  <a href="https://github.com/DietrichGebert/ponytail"><img src="https://img.shields.io/badge/built_with-ponytail-111111?style=flat-square" alt="ponytail"></a>
  <img src="https://img.shields.io/badge/layout-src%2Fpackage-14B8A6?style=flat-square" alt="src layout">
  <img src="https://img.shields.io/badge/license-MIT-success?style=flat-square" alt="MIT">
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1000&color=1DE9B6&center=true&vCenter=true&width=820&lines=Observabilidad+para+LLM%3A+latencia%2C+costo+y+errores;tokens+y+costo+por+request%2C+por+modelo;Docker+%2B+Prometheus+%2B+Langfuse+%2B+CI" alt="typing SVG">
</p>

<!-- dynamic-badges -->
<p align="center">
  <a href="https://github.com/MaximilianoRodrigoSoria/llmops-observability/actions"><img src="https://img.shields.io/github/actions/workflow/status/MaximilianoRodrigoSoria/llmops-observability/ci.yml?style=flat-square&logo=githubactions&logoColor=white&label=CI&labelColor=1A1C1F&color=06C69C" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/MaximilianoRodrigoSoria/llmops-observability?style=flat-square&labelColor=1A1C1F&color=06C69C" alt="License"></a>
  <img src="https://img.shields.io/github/last-commit/MaximilianoRodrigoSoria/llmops-observability?style=flat-square&labelColor=1A1C1F&color=06C69C" alt="Last commit">
  <img src="https://img.shields.io/github/repo-size/MaximilianoRodrigoSoria/llmops-observability?style=flat-square&labelColor=1A1C1F&color=06C69C" alt="Repo size">
  <a href="https://maximilianorodrigosoria.github.io/llmops-observability/"><img src="https://img.shields.io/badge/GitHub_Pages-online-02ECB6?style=flat-square&logo=githubpages&logoColor=white&labelColor=1A1C1F" alt="Pages"></a>
  <img src="https://img.shields.io/badge/Python-3.12-06C69C?style=flat-square&logo=python&logoColor=white&labelColor=1A1C1F" alt="Python">
</p>

<hr/>

<h1 align="center">llmops-observability</h1>

<p align="center">
Capa de <b>observabilidad para LLMOps</b>: logging de latencia, costo por request y tasa de error,
con containerización en Docker y un pipeline de CI/CD en GitHub Actions.
</p>

## Objetivo

Demostrar que sé **operar** sistemas LLM, no solo construirlos. Un servicio LLM sin observabilidad es una caja negra costosa: no se sabe cuánto se gasta, qué tan lento responde ni con qué frecuencia falla. Este proyecto instrumenta un servicio existente para responder, en todo momento, tres preguntas:

- **¿Cuánto cuesta?** — tokens de entrada/salida por request traducidos a costo en USD, agregados por endpoint/modelo/día.
- **¿Qué tan rápido es?** — latencia por request (p50/p95/p99), separando tiempo de retrieval del de generación.
- **¿Qué tan confiable es?** — tasa de error, timeouts, rate limits, y errores de parsing de la salida del modelo.

Todo esto se empaqueta en Docker y se despliega mediante un pipeline de CI/CD que corre lint, tests y build en cada push.

## Stack tecnológico

- **Lenguaje:** Python 3.11+
- **Servicio a instrumentar:** el `rag-pipeline-eval` de este portfolio (o el que se prefiera)
- **Tracing/observabilidad LLM:** Langfuse (self-host vía Docker) o OpenTelemetry + OpenLLMetry — recomendado Langfuse por su UI de costos/latencia lista para usar
- **Métricas de sistema:** Prometheus + Grafana (dashboards de latencia y errores) — opcional pero vistoso
- **Logging estructurado:** `structlog` (JSON logs con request_id, modelo, tokens, costo, latencia)
- **Cálculo de costos:** `tiktoken` para conteo de tokens + tabla de precios por modelo
- **Containerización:** Docker + docker-compose (servicio + Langfuse + Prometheus/Grafana)
- **CI/CD:** GitHub Actions (lint → test → build de imagen → push a GHCR)
- **Testing / calidad:** pytest, ruff, black

## Estructura de carpetas

```
llmops-observability/
├── README.md
├── AGENTS.md                        # Ruleset ponytail (código mínimo)
├── pyproject.toml
├── .env.example
├── Dockerfile
├── docker-compose.yml               # app + prometheus + grafana (langfuse opcional)
├── src/
│   └── llmops_observability/        # Paquete importable (src layout)
│       ├── config.py               # Settings (pydantic-settings)
│       ├── llm.py                  # LLM pluggable (mock determinista por defecto)
│       ├── middleware.py           # request_id + latencia total + access log
│       ├── app.py                  # FastAPI: /query /metrics /health (create_app)
│       └── observability/
│           ├── cost.py             # Conteo de tokens + costo por modelo
│           ├── metrics.py          # Contadores/histogramas Prometheus
│           └── logging.py          # structlog en JSON
├── dashboards/
│   ├── grafana/                    # JSON de dashboards (latencia, costo, errores)
│   └── prometheus.yml              # Config de scrape
├── .github/
│   └── workflows/
│       └── ci.yml                  # Lint + test + build de imagen
└── tests/                          # Offline (LLM inyectado, registro aislado)
    ├── test_cost.py
    ├── test_metrics.py
    └── test_app.py
```

## Métricas mínimas a capturar por request

| Métrica | Detalle |
|---|---|
| `latency_ms` | Total, con desglose retrieval vs generación |
| `input_tokens` / `output_tokens` | Vía `tiktoken` o la respuesta del proveedor |
| `cost_usd` | `tokens × precio_por_modelo` |
| `model` | Modelo usado (para agregar por modelo) |
| `status` | success / error, con `error_type` (timeout, rate_limit, parse_error) |
| `request_id` | Correlación entre log, traza y métrica |

## Puesta en marcha

Stack implementado: **FastAPI** instrumentada + **Prometheus** (`prometheus-client`) + **structlog** (JSON). El servicio instrumenta un LLM **pluggable** (mock determinista por defecto), así corre y se testea sin red. Langfuse queda como integración opcional en el `docker-compose`.

### 1. Instalar y correr la app

```bash
python -m pip install --user -r requirements-all.txt   # o: poetry install --with dev
set PYTHONPATH=src
uvicorn llmops_observability.app:app --reload
```

```bash
# Generar un request instrumentado:
curl -X POST localhost:8000/query -H "Content-Type: application/json" -d "{\"prompt\": \"hola\"}"
# Ver las métricas en formato Prometheus:
curl localhost:8000/metrics
```

Cada `POST /query` registra latencia, tokens, costo (USD por modelo) y estado; los errores se cuentan por `error_type` y devuelven `502`.

### 2. Stack completo con Docker (app + Prometheus + Grafana)

```bash
docker compose up -d --build
# app:8000 · Prometheus:9090 · Grafana:3000 (dashboard en dashboards/grafana/)
```

### 3. Tests (offline, sin red)

```bash
set PYTHONPATH=src
python -m pytest -q
```

Los tests inyectan un LLM falso y un registro de métricas aislado: verifican el cálculo de costo, el incremento de los contadores/histogramas y los endpoints (`/query`, `/metrics`, `/health`), incluida la ruta de error.

### Instrumentar un servicio real

`create_app(llm=...)` acepta cualquier objeto con `.complete(prompt) -> LLMResult`.
Para medir el `rag-pipeline-eval` de este portfolio, se envuelve su motor en esa
interfaz y se pasa a `create_app` — el resto (métricas, costo, logs) funciona igual.

---

<!-- diagrama-mermaid -->
## 📊 Diagrama del flujo instrumentado

```mermaid
flowchart LR
    req["POST /query"] --> mw["Middleware<br/>request_id · latencia"]
    mw --> llm["LLM instrumentado"]
    llm --> obs["Costo · tokens<br/>métricas · logs JSON"]
    obs --> prom["/metrics · Prometheus"]
    prom --> graf["Grafana"]
```
