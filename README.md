# WorldNiche Studio

**WorldNiche Studio** es una aplicación web analítica desarrollada en Python con **Streamlit** que utiliza una arquitectura **multiagente impulsada por Gemini** y la **YouTube Data API v3** para identificar qué nicho temático genera mejor rendimiento dentro de un canal de YouTube.

A diferencia de las métricas tradicionales basadas en promedios (que se distorsionan fácilmente por un solo video viral), WorldNiche Studio utiliza la **mediana de vistas**, la **tasa de consistencia** y la **interacción promedio** para emitir un diagnóstico estadístico y estratégico confiable.

---

## Arquitectura Multiagente

El flujo de análisis se coordina mediante un orquestador (`agents/orchestrator.py`) que ejecuta tres agentes especializados en secuencia:

1. **Agente 1 — Recolector (`agents/collector.py`)**
   - Valida y resuelve la URL o `@handle` del canal mediante la **YouTube Data API v3**.
   - Extrae los últimos $N$ videos (entre 5 y 100) con título, etiquetas, fecha, vistas, likes y comentarios.
2. **Agente 2 — Clasificador (`agents/classifier.py`)**
   - Envía los metadatos en lote a **Gemini (`gemini-3.5-flash-lite`)** con salida JSON estructurada (`response_mime_type="application/json"`).
   - Asigna entre 2 y 6 nichos temáticos consistentes en español para evitar categorías duplicadas.
3. **Agente 3 — Estratega (`agents/strategist.py`)**
   - Calcula en Python la mediana general del canal, la mediana por nicho, la consistencia (% de videos sobre la mediana) y la interacción promedio.
   - Usa **Gemini** para redactar el diagnóstico ejecutivo, recomendaciones accionables y alertas (como muestras pequeñas por nicho).

---

## Tecnologías y Herramientas Utilizadas

- **Lenguaje:** Python 3.10+
- **Interfaz Web:** Streamlit, CSS personalizado y Pillow (procesamiento de imágenes/assets)
- **APIs:** YouTube Data API v3 (`google-api-python-client`) y Gemini API (`google-genai`)
- **Análisis y Almacenamiento:** Pandas, `statistics`, almacenamiento local en JSON (`data/storage.py`)
- **Configuración y Seguridad:** `python-dotenv` (`.env` excluido del repositorio mediante `.gitignore`)

---

## Estructura del Proyecto

```text
worldniche-studio/
├── agents/
│   ├── __init__.py
│   ├── collector.py          # Agente 1: Recolección vía YouTube Data API v3
│   ├── classifier.py         # Agente 2: Clasificación temática con Gemini
│   ├── strategist.py         # Agente 3: Cálculo de métricas y estrategia con Gemini
│   └── orchestrator.py       # Orquestador del flujo multiagente
├── assets/                   # Imágenes, íconos y banner de la interfaz
├── config/                   # Tema visual y estilos CSS
├── data/                     # Almacenamiento JSON y datos de ejemplo
├── tests/
│   ├── casos_prueba.json     # Casos de prueba funcionales y de seguridad
│   ├── run_tests.py          # Script automatizado de evaluación y registro de trazas
│   ├── resultados.json       # Métricas y resultados obtenidos
│   └── trazas/               # Ejemplos de trazas (exitosa y fallida)
├── ui/                       # Vistas de Streamlit (Inicio, Nichos, Videos, Reportes)
├── .env.example              # Plantilla de variables de entorno (sin llaves reales)
├── .gitignore                # Exclusión de secretos y archivos temporales
├── app.py                    # Punto de entrada de la aplicación
├── requirements.txt          # Dependencias del proyecto
└── README.md                 # Documentación principal