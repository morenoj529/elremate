import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Mazatlan")
ROOT = Path(__file__).resolve().parent
LATEST_PATH = ROOT / "data" / "latest.json"
INDEX_PATH = ROOT / "data" / "archivo" / "index.json"

WORKFLOW_GENERADOR = os.getenv("WORKFLOW_GENERADOR", "generar-edicion.yml").strip()
MAX_INTENTOS_VENTANA = int(os.getenv("MAX_INTENTOS_VENTANA", "6"))
MIN_PALABRAS = 1800
COOLDOWN_SCHEDULE_SEG = 300

ESTADOS_ACTIVOS = {"queued", "in_progress", "waiting", "requested", "pending"}
FRASES_RESPALDO = ("edición de respaldo", "modo de respaldo", "pausa técnica")


def contar_palabras(texto: str) -> int:
    return len(re.findall(r"\S+", str(texto or "")))


def parse_utc(iso_str: str) -> dt.datetime:
    return dt.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))


def determinar_tipo_esperado(now_local: dt.datetime) -> str:
    raw = (os.getenv("TIPO_EDICION") or "auto").strip().lower()
    if raw in ("matutina", "vespertina", "dominical"):
        return raw
    if now_local.weekday() == 6:
        return "dominical"
    return "matutina" if now_local.hour < 13 else "vespertina"


def validar_archivos(tipo_esperado: str, expected_id: str) -> list[str]:
    errores: list[str] = []

    if not LATEST_PATH.exists():
        return [f"No existe {LATEST_PATH.name}."]

    try:
        data = json.loads(LATEST_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"data/latest.json no es JSON válido: {exc}"]

    if not isinstance(data, dict):
        return ["data/latest.json no contiene un objeto JSON."]

    actual_id = str(data.get("id") or "")
    if actual_id != expected_id:
        return [f"Edición desactualizada o faltante: esperada '{expected_id}', encontrada '{actual_id or '(vacía)'}'."]

    claves = ("apertura", "clima", "noticias", "deportes", "limitesConocimiento", "notaLigera", "trivia")
    for k in claves:
        if not isinstance(data.get(k), dict):
            errores.append(f"Falta la sección obligatoria '{k}'.")
    if errores:
        return errores

    apertura = data["apertura"]
    clima = data["clima"]
    noticias = data["noticias"]
    deportes = data["deportes"]
    limites = data["limitesConocimiento"]
    nota_ligera = data["notaLigera"]
    trivia = data["trivia"]

    texto_cabecera = f"{apertura.get('titulo', '')} {noticias.get('introduccion', '')}".lower()
    if any(f in texto_cabecera for f in FRASES_RESPALDO):
        errores.append("Se publicó una edición de respaldo sin redacción IA.")

    ap_p = [p for p in (apertura.get("parrafos") or []) if str(p).strip()]
    if len(ap_p) < 3:
        errores.append(f"apertura tiene solo {len(ap_p)} párrafo(s) (mínimo 3).")

    tramos = clima.get("tramos") or []
    resumen_clima = str(clima.get("resumen") or "").lower()
    if len(tramos) < 4 or "temporalmente no disponible" in resumen_clima:
        errores.append("clima incompleto o sin pronóstico por tramos.")
    elif "último reporte disponible" in resumen_clima:
        print("[AVISO] El clima usa el último pronóstico guardado; no bloquea la edición.")

    arts = [a for a in (noticias.get("articulos") or []) if isinstance(a, dict) and str(a.get("titulo") or "").strip()]
    min_arts = 3 if tipo_esperado == "dominical" else 4
    if len(arts) < min_arts:
        errores.append(f"noticias tiene {len(arts)} artículo(s); se esperan al menos {min_arts}.")
    for i, a in enumerate(arts, start=1):
        secs = [
            s for s in (a.get("secciones") or [])
            if isinstance(s, dict) and any(str(p).strip() for p in (s.get("parrafos") or []))
        ]
        if len(secs) < 2:
            errores.append(f"noticias.articulos[{i}] tiene menos de 2 subsecciones con texto.")

    dep_p = [p for p in ((deportes.get("cronica") or {}).get("parrafos") or []) if str(p).strip()]
    if len(dep_p) < 3:
        errores.append(f"deportes.cronica tiene solo {len(dep_p)} párrafo(s) (mínimo 3).")

    lim_p = [p for p in (limites.get("parrafos") or []) if str(p).strip()]
    if len(lim_p) < 3:
        errores.append(f"limitesConocimiento tiene solo {len(lim_p)} párrafo(s) (mínimo 3).")
    if not (limites.get("puntos") or []):
        errores.append("limitesConocimiento no incluye 'puntos'.")

    nl_p = [p for p in (nota_ligera.get("parrafos") or []) if str(p).strip()]
    if len(nl_p) < 2:
        errores.append(f"notaLigera tiene solo {len(nl_p)} párrafo(s) (mínimo 2).")

    if not str(trivia.get("pregunta") or "").strip() or not str(trivia.get("respuesta") or "").strip():
        errores.append("trivia incompleta.")

    total_palabras = sum(contar_palabras(p) for p in ap_p + dep_p + lim_p + nl_p)
    for a in arts:
        total_palabras += contar_palabras(a.get("resumen"))
        for s in a.get("secciones") or []:
            if isinstance(s, dict):
                total_palabras += sum(contar_palabras(p) for p in (s.get("parrafos") or []))
    if total_palabras < MIN_PALABRAS:
        errores.append(f"Texto total insuficiente ({total_palabras} palabras; mínimo {MIN_PALABRAS}).")

    if not INDEX_PATH.exists():
        errores.append("No existe data/archivo/index.json.")
    else:
        try:
            idx = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
            if not isinstance(idx, list) or not idx:
                errores.append("data/archivo/index.json está vacío o no es lista.")
            else:
                primero = idx[0]
                if primero.get("id") != expected_id or primero.get("archivo") != "./data/latest.json":
                    errores.append(
                        f"index.json desincronizado (primera entrada: {primero.get('id')} -> {primero.get('archivo')})."
                    )
        except Exception as exc:
            errores.append(f"data/archivo/index.json no es JSON válido: {exc}")

    if not errores:
        print(f"[OK] Edición '{expected_id}' verificada sin errores ({total_palabras} palabras).")
    return errores


def consultar_corridas(repo: str) -> list[dict]:
    cmd = [
        "gh", "run", "list",
        "--workflow", WORKFLOW_GENERADOR,
        "--repo", repo,
        "--limit", "20",
        "--json", "status,conclusion,createdAt,databaseId",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout or "[]")


def main() -> None:
    now_local = dt.datetime.now(TZ)
    now_utc = dt.datetime.now(dt.timezone.utc)
    tipo_esperado = determinar_tipo_esperado(now_local)
    expected_id = f"{now_local.strftime('%Y-%m-%d')}-{tipo_esperado}"

    print(f"Verificando edición esperada: {expected_id} ({now_local.strftime('%Y-%m-%d %H:%M')} MST)")
    errores = validar_archivos(tipo_esperado, expected_id)
    if not errores:
        return

    print(f"[ERRORES DETECTADOS] {len(errores)} problema(s):")
    for e in errores:
        print(f"  - {e}")

    repo = (os.getenv("GITHUB_REPOSITORY") or "").strip()
    if not repo:
        print("[ERROR] GITHUB_REPOSITORY no definido; no se puede disparar el workflow.", file=sys.stderr)
        sys.exit(1)

    runs = consultar_corridas(repo)
    activos = [r for r in runs if r.get("status") in ESTADOS_ACTIVOS]
    if activos:
        print(
            f"[EN ESPERA] {WORKFLOW_GENERADOR} ya tiene una corrida activa/en cola "
            f"(ID {activos[0].get('databaseId')}). No se duplica."
        )
        return

    hora_inicio = 13 if tipo_esperado == "vespertina" else 0
    inicio_ventana_utc = now_local.replace(hour=hora_inicio, minute=0, second=0, microsecond=0).astimezone(dt.timezone.utc)
    runs_ventana = [r for r in runs if r.get("createdAt") and parse_utc(r["createdAt"]) >= inicio_ventana_utc]

    if len(runs_ventana) >= MAX_INTENTOS_VENTANA:
        print(
            f"[ALERTA] Se alcanzó el máximo de {MAX_INTENTOS_VENTANA} intentos para '{expected_id}' "
            f"y la edición sigue sin validarse. Revisa el log de {WORKFLOW_GENERADOR}.",
            file=sys.stderr,
        )
        sys.exit(1)

    evento = (os.getenv("GITHUB_EVENT_NAME") or "").strip()
    if evento == "schedule" and runs_ventana:
        ultimo = max(runs_ventana, key=lambda r: parse_utc(r["createdAt"]))
        seg_desde_ultimo = (now_utc - parse_utc(ultimo["createdAt"])).total_seconds()
        if seg_desde_ultimo < COOLDOWN_SCHEDULE_SEG:
            print(f"[EN ESPERA] Último intento hace {int(seg_desde_ultimo)}s; esperando siguiente ciclo.")
            return

    ref = (os.getenv("GITHUB_REF_NAME") or "main").strip()
    print(
        f"Disparando {WORKFLOW_GENERADOR} (rama {ref}, tipo_edicion={tipo_esperado}, "
        f"intento {len(runs_ventana) + 1}/{MAX_INTENTOS_VENTANA})..."
    )
    subprocess.run(
        [
            "gh", "workflow", "run", WORKFLOW_GENERADOR,
            "--repo", repo,
            "--ref", ref,
            "-f", f"tipo_edicion={tipo_esperado}",
        ],
        check=True,
    )
    print(f"[RELANZADO] {WORKFLOW_GENERADOR} iniciado correctamente.")


if __name__ == "__main__":
    main()
