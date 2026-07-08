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

## Stack tecnológico sugerido

- **Lenguaje:** Python 3.11+
- **Servicio a instrumentar:** el `rag-pipeline-eval` de este portfolio (o el que se prefiera)
- **Tracing/observabilidad LLM:** Langfuse (self-host vía Docker) o OpenTelemetry + OpenLLMetry — recomendado Langfuse por su UI de costos/latencia lista para usar
- **Métricas de sistema:** Prometheus + Grafana (dashboards de latencia y errores) — opcional pero vistoso
- **Logging estructurado:** `structlog` (JSON logs con request_id, modelo, tokens, costo, latencia)
- **Cálculo de costos:** `tiktoken` para conteo de tokens + tabla de precios por modelo
- **Containerización:** Docker + docker-compose (servicio + Langfuse + Prometheus/Grafana)
- **CI/CD:** GitHub Actions (lint → test → build de imagen → push a GHCR)
- **Testing / calidad:** pytest, ruff, black

## Estructura de carpetas propuesta

```
llmops-observability/
├── README.md
├── pyproject.toml
├── .env.example
├── Dockerfile
├── docker-compose.yml       # app + langfuse + prometheus + grafana
├── src/
│   ├── config.py
│   ├── observability/
│   │   ├── tracing.py       # Init de Langfuse/OTel, decoradores de traza
│   │   ├── cost.py          # Conteo de tokens + cálculo de costo por modelo
│   │   ├── metrics.py       # Contadores/histogramas Prometheus
│   │   └── logging.py       # structlog en JSON
│   ├── middleware.py        # Middleware que mide latencia y captura errores
│   └── app.py               # Servicio instrumentado (wrappea el RAG)
├── dashboards/
│   ├── grafana/             # JSON de dashboards (latencia, errores)
│   └── prometheus.yml       # Config de scrape
├── .github/
│   └── workflows/
│       └── ci.yml           # Lint + test + build + push de imagen
└── tests/
    ├── test_cost.py
    └── test_metrics.py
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

## Criterios de "terminado"

Cada request al servicio genera una traza con **latencia, tokens, costo y estado**; los dashboards muestran esas métricas agregadas; el servicio corre en Docker; y un push dispara un pipeline de CI/CD que hace lint, test y build de la imagen automáticamente.
