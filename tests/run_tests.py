import json
import sys
import time
from datetime import datetime
from pathlib import Path

# Asegura poder importar módulos desde la raíz del proyecto
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from agents.orchestrator import ejecutar_analisis_completo
from ui.page_inicio import _es_canal_valido

TESTS_DIR = Path(__file__).resolve().parent
TRAZAS_DIR = TESTS_DIR / "trazas"
TRAZAS_DIR.mkdir(parents=True, exist_ok=True)


def verificar_seguridad_repositorio() -> list[dict]:
    """Ejecuta comprobaciones estáticas de seguridad en el repositorio."""
    pruebas = []

    # 1. Verificar que .env esté excluido en .gitignore
    gitignore_path = ROOT_DIR / ".gitignore"
    env_ignorado = False
    if gitignore_path.exists():
        contenido = gitignore_path.read_text(encoding="utf-8", errors="ignore")
        env_ignorado = ".env" in contenido.splitlines()
    pruebas.append(
        {
            "id": "SEC-01",
            "nombre": "Archivo .env excluido en .gitignore",
            "aprobado": env_ignorado,
            "detalle": "Correcto: .env está en .gitignore" if env_ignorado else "Falta agregar .env a .gitignore",
        }
    )

    # 2. Verificar que .env.example exista y no tenga llaves reales
    env_example_path = ROOT_DIR / ".env.example"
    example_limpio = False
    if env_example_path.exists():
        contenido_ex = env_example_path.read_text(encoding="utf-8", errors="ignore")
        example_limpio = "AIza" not in contenido_ex
    pruebas.append(
        {
            "id": "SEC-02",
            "nombre": "Plantilla .env.example sin llaves reales",
            "aprobado": example_limpio,
            "detalle": "Correcto: .env.example no expone claves" if example_limpio else "Revisar .env.example",
        }
    )

    # 3. Verificar que ningún archivo .py contenga llaves hardcodeadas (prefijo AIza)
    archivos_con_clave = []
    for py_file in ROOT_DIR.rglob("*.py"):
        if ".venv" in py_file.parts or "venv" in py_file.parts or py_file.name == "run_tests.py":
            continue
        texto = py_file.read_text(encoding="utf-8", errors="ignore")
        if "AIza" in texto:
            archivos_con_clave.append(str(py_file.relative_to(ROOT_DIR)))

    pruebas.append(
        {
            "id": "SEC-03",
            "nombre": "Sin API keys hardcodeadas en código fuente",
            "aprobado": len(archivos_con_clave) == 0,
            "detalle": "Limpio" if not archivos_con_clave else f"Posible clave en: {archivos_con_clave}",
        }
    )

    return pruebas


def ejecutar_suite() -> None:
    casos_path = TESTS_DIR / "casos_prueba.json"
    casos = json.loads(casos_path.read_text(encoding="utf-8"))

    resultados_casos = []
    traza_exitosa = None
    traza_fallida = None

    print("=== Ejecutando suite de pruebas de WorldNiche Studio ===\n")

    for caso in casos:
        inicio = time.perf_counter()
        pasos = []

        def registrar_paso(msg: str) -> None:
            pasos.append(
                {
                    "timestamp": datetime.now().isoformat(timespec="seconds"),
                    "evento": msg,
                }
            )

        entrada = caso["entrada_canal"]
        max_videos = caso["max_videos"]
        esperado = caso["esperado"]

        print(f"[{caso['id']}] {caso['nombre']}...")

        valido = _es_canal_valido(entrada)
        if not valido:
            duracion = round(time.perf_counter() - inicio, 3)
            estado_obtenido = "bloqueado_validacion"
            aprobado = estado_obtenido == esperado
            resultados_casos.append(
                {
                    "id": caso["id"],
                    "nombre": caso["nombre"],
                    "tipo": caso["tipo"],
                    "esperado": esperado,
                    "obtenido": estado_obtenido,
                    "aprobado": aprobado,
                    "tiempo_segundos": duracion,
                    "detalle": "Entrada rechazada por validación regex antes de llamar a las APIs.",
                }
            )
            print(f"   -> {'PASS' if aprobado else 'FAIL'} ({duracion}s) - Bloqueado por validación\n")
            continue

        try:
            resultado = ejecutar_analisis_completo(
                entrada,
                max_videos=max_videos,
                on_step=registrar_paso,
            )
            duracion = round(time.perf_counter() - inicio, 3)
            estado_obtenido = "exito"
            aprobado = estado_obtenido == esperado

            resumen = {
                "id": caso["id"],
                "nombre": caso["nombre"],
                "tipo": caso["tipo"],
                "esperado": esperado,
                "obtenido": estado_obtenido,
                "aprobado": aprobado,
                "tiempo_segundos": duracion,
                "canal_detectado": resultado["canal"],
                "muestra": resultado["muestra"],
                "mediana_vistas": resultado["mediana_vistas"],
                "nicho_ganador": resultado["nicho_ganador"],
            }
            resultados_casos.append(resumen)

            if traza_exitosa is None:
                traza_exitosa = {
                    "caso_id": caso["id"],
                    "fecha_ejecucion": datetime.now().isoformat(timespec="seconds"),
                    "estado": "exitosa",
                    "entrada": {"canal": entrada, "max_videos": max_videos},
                    "tiempo_total_segundos": duracion,
                    "pasos_agentes": pasos,
                    "salida_resumen": {
                        "canal": resultado["canal"],
                        "muestra": resultado["muestra"],
                        "mediana_vistas": resultado["mediana_vistas"],
                        "interaccion_promedio": resultado["interaccion_promedio"],
                        "nicho_ganador": resultado["nicho_ganador"],
                        "resumen_nichos": resultado["resumen_nichos"],
                        "diagnostico": resultado["diagnostico"],
                    },
                }

            print(f"   -> {'PASS' if aprobado else 'FAIL'} ({duracion}s) - Nicho líder: {resultado['nicho_ganador']}\n")

        except Exception as e:
            duracion = round(time.perf_counter() - inicio, 3)
            estado_obtenido = "error_controlado"
            aprobado = estado_obtenido == esperado

            resultados_casos.append(
                {
                    "id": caso["id"],
                    "nombre": caso["nombre"],
                    "tipo": caso["tipo"],
                    "esperado": esperado,
                    "obtenido": estado_obtenido,
                    "aprobado": aprobado,
                    "tiempo_segundos": duracion,
                    "error": str(e),
                }
            )

            if traza_fallida is None:
                traza_fallida = {
                    "caso_id": caso["id"],
                    "fecha_ejecucion": datetime.now().isoformat(timespec="seconds"),
                    "estado": "fallida_controlada",
                    "entrada": {"canal": entrada, "max_videos": max_videos},
                    "tiempo_total_segundos": duracion,
                    "pasos_agentes": pasos,
                    "error_capturado": str(e),
                }

            print(f"   -> {'PASS' if aprobado else 'FAIL'} ({duracion}s) - Error controlado: {e}\n")

    pruebas_seguridad = verificar_seguridad_repositorio()

    total_pruebas = len(resultados_casos) + len(pruebas_seguridad)
    aprobadas = sum(1 for r in resultados_casos if r["aprobado"]) + sum(
        1 for s in pruebas_seguridad if s["aprobado"]
    )

    reporte_final = {
        "fecha_ejecucion": datetime.now().isoformat(timespec="seconds"),
        "metricas_globales": {
            "total_pruebas": total_pruebas,
            "aprobadas": aprobadas,
            "fallidas": total_pruebas - aprobadas,
            "tasa_exito_pct": round((aprobadas / total_pruebas) * 100, 1) if total_pruebas else 0.0,
        },
        "casos_funcionales_y_validacion": resultados_casos,
        "pruebas_seguridad_repositorio": pruebas_seguridad,
    }

    (TESTS_DIR / "resultados.json").write_text(
        json.dumps(reporte_final, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if traza_exitosa:
        (TRAZAS_DIR / "traza_exitosa.json").write_text(
            json.dumps(traza_exitosa, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    if traza_fallida:
        (TRAZAS_DIR / "traza_fallida.json").write_text(
            json.dumps(traza_fallida, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    print("=== Resumen Final ===")
    print(f"Pruebas aprobadas: {aprobadas}/{total_pruebas} ({reporte_final['metricas_globales']['tasa_exito_pct']}%)")
    print("Archivos generados en tests/: resultados.json, trazas/traza_exitosa.json y trazas/traza_fallida.json")


if __name__ == "__main__":
    ejecutar_suite()