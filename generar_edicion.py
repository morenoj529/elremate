import datetime as dt
import html
import json
import os
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import feedparser
import requests

TZ = ZoneInfo("America/Mazatlan")
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
ARCHIVE_DIR = DATA_DIR / "archivo"
LATEST_PATH = DATA_DIR / "latest.json"
INDEX_PATH = ARCHIVE_DIR / "index.json"
FEEDS_PATH = ROOT / "feeds.json"

LAT_MOCHIS = 25.7905
LON_MOCHIS = -108.9901

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; ElRemateBot/1.0)"
}

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]

SECCIONES_VALIDAS = {
    "#portada", "#clima", "#noticias", "#deportes",
    "#limites", "#nota-ligera", "#trivia",
}

KEYWORDS_DEPORTES = (
    "américa", "america", "real madrid", "brighton", "liga mx",
    "premier league", "championship", "league one", "league two",
    "efl", "champions", "europa league", "libertadores", "concachampions",
    "laliga", "serie a", "bundesliga", "ligue 1",
)

TEMAS_LIMITES = [
    ("Física y cosmología", "Qué sabemos del universo temprano, la materia oscura y dónde chocan relatividad y mecánica cuántica."),
    ("Memoria y conciencia", "Por qué recordar no es reproducir una grabación fiel y qué sigue sin explicación sobre la experiencia subjetiva."),
    ("Matemáticas y computación", "Los problemas abiertos sobre complejidad, límites de la verificación formal y qué no puede resolver un algoritmo."),
    ("Origen de la vida", "De la química prebiótica a la primera célula: hipótesis en disputa y vacíos experimentales."),
    ("Lenguaje y pensamiento", "Cuánto moldea el idioma la percepción y por qué seguimos debatiendo cómo aprende lenguaje un cerebro humano."),
    ("Clima y sistemas complejos", "Por qué podemos anticipar tendencias generales pero los fenómenos caóticos siguen teniendo un horizonte corto de predicción."),
    ("Urbanismo y movilidad", "Por qué algunas ciudades logran calor más tolerable y mejor transporte mientras otras agravan sus propios cuellos de botella."),
    ("Historia y arqueología", "Qué zonas enteras del pasado humano seguimos reconstruyendo con evidencia fragmentaria."),
    ("Economía y decisiones", "Por qué los modelos racionales fallan al predecir pánicos, burbujas y cooperación cotidiana."),
    ("Neurociencia del sueño", "Sabemos que dormir es vital, pero aún discutimos todos los mecanismos de consolidación y limpieza cerebral."),
    ("Inteligencia artificial", "Dónde termina la predicción estadística avanzada y dónde empieza el razonamiento causal y la comprensión real."),
    ("Energía y materiales", "Los obstáculos prácticos de almacenamiento energético, fusión controlada y materiales sostenibles a gran escala."),
]

WMO_CODIGO = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Neblina",
    48: "Niebla con escarcha",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna densa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia fuerte",
    71: "Nieve ligera",
    80: "Chubascos ligeros",
    81: "Chubascos moderados",
    82: "Chubascos fuertes",
    95: "Tormenta eléctrica",
    96: "Tormenta con granizo",
    99: "Tormenta fuerte con granizo",
}

ACOTACIONES_RE = re.compile(
    r"\s*\[(?:pausa\vert{}m[úu]sica\vert{}cortinilla\vert{}r[íi]e\vert{}risas\vert{}suspira\vert{}silencio\vert{}" r"tono\s+[^\]]+|efecto[^\]]*|aplausos?)\]\s*",
    re.IGNORECASE,
)


def limpiar_html(texto: str, max_len: int = 240) -> str:
    limpio = html.unescape(texto or "")
    limpio = re.sub(r"<[^>]+>", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    if len(limpio) > max_len:
        limpio = limpio[: max_len - 1].rsplit(" ", 1)[0] + "…"
    return limpio


def limpiar_acotaciones(obj):
    if isinstance(obj, str):
        texto = ACOTACIONES_RE.sub(" ", obj)
        return re.sub(r"\s{2,}", " ", texto).strip()
    if isinstance(obj, list):
        return [limpiar_acotaciones(x) for x in obj]
    if isinstance(obj, dict):
        return {k: limpiar_acotaciones(v) for k, v in obj.items()}
    return obj


def determinar_tipo_edicion(now_local: dt.datetime) -> str:
    raw = (os.getenv("TIPO_EDICION") or "auto").strip().lower()
    if raw in ("matutina", "vespertina", "dominical"):
        return raw
    if now_local.weekday() == 6:
        return "dominical"
    return "matutina" if now_local.hour < 13 else "vespertina"


def obtener_clima(now_local: dt.datetime, tipo_edicion: str) -> dict:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": LAT_MOCHIS,
        "longitude": LON_MOCHIS,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,weather_code,wind_speed_10m",
        "daily": "temperature_2m_min,temperature_2m_max,weather_code",
        "timezone": "America/Mazatlan",
        "forecast_days": 2,
    }
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()

    hourly = data["hourly"]
    daily = data["daily"]
    times = hourly["time"]

    hoy = now_local.strftime("%Y-%m-%d")
    manana = (now_local + dt.timedelta(days=1)).strftime("%Y-%m-%d")

    if tipo_edicion == "vespertina":
        definicion = [
            ("Noche", hoy, 19, 23, "19:00 – 23:00"),
            ("Mañana sig.", manana, 7, 11, "07:00 – 11:00"),
            ("Mediodía sig.", manana, 11, 15, "11:00 – 15:00"),
            ("Tarde sig.", manana, 15, 19, "15:00 – 19:00"),
        ]
        dia_minmax_idx = 1 if len(daily["time"]) > 1 else 0
    else:
        definicion = [
            ("Mañana", hoy, 7, 11, "07:00 – 11:00"),
            ("Mediodía", hoy, 11, 15, "11:00 – 15:00"),
            ("Tarde", hoy, 15, 19, "15:00 – 19:00"),
            ("Noche", hoy, 19, 23, "19:00 – 23:00"),
        ]
        dia_minmax_idx = 0

    def avg(vals, default=0):
        valid = [v for v in vals if v is not None]
        return round(sum(valid) / len(valid)) if valid else default

    def mx(vals, default=0):
        valid = [v for v in vals if v is not None]
        return round(max(valid)) if valid else default

    tramos = []
    for nombre, fecha_iso, h_ini, h_fin, horario in definicion:
        idxs = []
        for i, t in enumerate(times):
            if t.startswith(fecha_iso):
                hora = int(t[11:13])
                if h_ini <= hora < h_fin:
                    idxs.append(i)
        temps = [hourly["temperature_2m"][i] for i in idxs]
        hums = [hourly["relative_humidity_2m"][i] for i in idxs]
        rains = [hourly["precipitation_probability"][i] for i in idxs]
        winds = [hourly["wind_speed_10m"][i] for i in idxs]
        codes = [hourly["weather_code"][i] for i in idxs if hourly["weather_code"][i] is not None]
        code_rep = max(set(codes), key=codes.count) if codes else 0

        tramos.append({
            "nombre": nombre,
            "horario": horario,
            "temperatura": f"{avg(temps)} °C",
            "condicion": WMO_CODIGO.get(code_rep, "Variable"),
            "lluvia": f"{mx(rains)} %",
            "viento": f"{avg(winds)} km/h",
            "humedad": f"{avg(hums)} %",
        })

    tmin = round(daily["temperature_2m_min"][dia_minmax_idx])
    tmax = round(daily["temperature_2m_max"][dia_minmax_idx])
    wcode_day = daily["weather_code"][dia_minmax_idx]
    cond_general = WMO_CODIGO.get(wcode_day, "Condición variable")
    sufijo = " (referencia para mañana)" if tipo_edicion == "vespertina" else ""

    return {
        "ciudad": "Los Mochis, Sinaloa",
        "autor": "Plorba",
        "resumen": f"{cond_general}, mínima de {tmin} °C y máxima de {tmax} °C{sufijo}.",
        "minima": f"{tmin} °C",
        "maxima": f"{tmax} °C",
        "tramos": tramos,
        "nota": f"Se espera ambiente {cond_general.lower()} en Los Mochis, con valores entre {tmin} °C y {tmax} °C.",
    }


def intercalar(grupos: list[list[dict]], limite: int) -> list[dict]:
    resultado = []
    max_len = max((len(g) for g in grupos), default=0)
    for i in range(max_len):
        for g in grupos:
            if i < len(g):
                resultado.append(g[i])
                if len(resultado) >= limite:
                    return resultado
    return resultado


def recolectar_feeds() -> dict:
    if not FEEDS_PATH.exists():
        return {"general": [], "deportes": []}
    feeds = json.loads(FEEDS_PATH.read_text(encoding="utf-8"))
    grupos_general = []
    grupos_deportes = []

    for f in feeds:
        if not f.get("activo", True):
            continue
        nombre = f["nombre"]
        categoria = f.get("categoria", "sociedad")
        url = f["url"]
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                print(f"[RSS {r.status_code}] Omitiendo {nombre}")
                continue
            parsed = feedparser.parse(r.content)
            items_feed = []
            for e in (parsed.entries or [])[:8]:
                titulo = limpiar_html(e.get("title", ""), 120)
                resumen = limpiar_html(e.get("summary") or e.get("description") or "", 120)
                fecha = (e.get("published") or e.get("updated") or "").strip()[:28]
                if not titulo:
                    continue
                item = {
                    "fuente": nombre,
                    "categoria": categoria,
                    "fecha": fecha,
                    "titulo": titulo,
                    "resumen": resumen,
                }
                if categoria.startswith("deportes"):
                    texto_busq = f"{titulo} {resumen}".lower()
                    item["prioridad"] = 1 if any(k in texto_busq for k in KEYWORDS_DEPORTES) else 0
                items_feed.append(item)

            if items_feed:
                if categoria.startswith("deportes"):
                    items_feed.sort(key=lambda x: x.get("prioridad", 0), reverse=True)
                    for it in items_feed:
                        it.pop("prioridad", None)
                    grupos_deportes.append(items_feed)
                else:
                    grupos_general.append(items_feed)
        except Exception as exc:
            print(f"[RSS ERROR] {nombre}: {exc}")

    # Reparto intercalado (round-robin) para que ningún medio monopolice el cupo
    return {
        "general": intercalar(grupos_general, 10),
        "deportes": intercalar(grupos_deportes, 8),
    }


def formatear_titulares(items: list[dict]) -> str:
    if not items:
        return "(sin titulares disponibles)"
    lineas = []
    for it in items:
        resumen = f" — {it['resumen']}" if it.get("resumen") else ""
        lineas.append(f"- [{it['fuente']} | {it['categoria']}] {it['titulo']}{resumen}")
    return "\n".join(lineas)


def cargar_archivo_actual() -> tuple[dict | None, list[dict]]:
    prev_latest = None
    if LATEST_PATH.exists():
        try:
            prev_latest = json.loads(LATEST_PATH.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"[AVISO] No se pudo leer latest.json previo: {exc}")

    index_list = []
    if INDEX_PATH.exists():
        try:
            loaded = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                index_list = loaded
        except Exception as exc:
            print(f"[AVISO] No se pudo leer index.json previo: {exc}")

    return prev_latest, index_list


def calcular_numero_edicion(prev_latest: dict | None, index_list: list[dict], new_id: str) -> str:
    if prev_latest and prev_latest.get("id") == new_id and prev_latest.get("numeroEdicion"):
        return str(prev_latest["numeroEdicion"])
    max_num = 0
    for item in ([prev_latest] if prev_latest else []) + index_list:
        val = str((item or {}).get("numeroEdicion", ""))
        m = re.search(r"(\d+)", val)
        if m:
            max_num = max(max_num, int(m.group(1)))
    return f"Ed. {max_num + 1:03d}"


def listar_archivos_referenciables(prev_latest: dict | None, index_list: list[dict], new_id: str) -> list[dict]:
    """Devuelve hasta 4 ediciones previas que SÍ existirán en ./data/archivo/ tras publicar."""
    candidatos = []
    vistos = set()

    if prev_latest and prev_latest.get("id") and prev_latest["id"] != new_id:
        pid = prev_latest["id"]
        candidatos.append({
            "id": pid,
            "numeroEdicion": prev_latest.get("numeroEdicion", ""),
            "titulo": (prev_latest.get("apertura") or {}).get("titulo", ""),
            "archivo": f"./data/archivo/{pid}.json",
        })
        vistos.add(pid)

    for entry in index_list:
        eid = entry.get("id")
        if not eid or eid == new_id or eid in vistos:
            continue
        candidatos.append({
            "id": eid,
            "numeroEdicion": entry.get("numeroEdicion", ""),
            "titulo": entry.get("titulo", ""),
            "archivo": f"./data/archivo/{eid}.json",
        })
        vistos.add(eid)
        if len(candidatos) >= 4:
            break

    return candidatos


def construir_proveedores() -> list[dict]:
    defs = [
        ("PRIMARY", "AI_API_KEY_PRIMARY", "AI_BASE_URL_PRIMARY", "AI_MODEL_PRIMARY"),
        ("FALLBACK_1", "AI_API_KEY_FALLBACK", "AI_BASE_URL_FALLBACK", "AI_MODEL_FALLBACK"),
        ("FALLBACK_2", "AI_API_KEY_FALLBACK_2", "AI_BASE_URL_FALLBACK_2", "AI_MODEL_FALLBACK_2"),
    ]
    proveedores = []
    for nombre, k_key, k_url, k_model in defs:
        api_key = (os.getenv(k_key) or "").strip()
        base_url = (os.getenv(k_url) or "").strip().rstrip("/")
        model = (os.getenv(k_model) or "").strip()
        if api_key and base_url and model:
            if not base_url.endswith("/chat/completions"):
                base_url = base_url + "/chat/completions"
            proveedores.append({
                "nombre": nombre,
                "api_key": api_key,
                "url": base_url,
                "model": model,
            })
    return proveedores


def extraer_json(texto: str) -> dict:
    s = (texto or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s, flags=re.IGNORECASE)
        s = re.sub(r"\s*```$", "", s)
    inicio = s.find("{")
    fin = s.rfind("}")
    if inicio == -1 or fin == -1 or fin <= inicio:
        raise ValueError("La respuesta de IA no contiene un objeto JSON válido.")
    return json.loads(s[inicio : fin + 1])


def llamar_ia(proveedor: dict, system_prompt: str, user_prompt: str, max_tokens: int) -> dict:
    headers = {
        "Authorization": f"Bearer {proveedor['api_key']}",
        "Content-Type": "application/json",
    }
    if "openrouter" in proveedor["url"].lower():
        headers["HTTP-Referer"] = "[https://el-remate.local](https://el-remate.local)"
        headers["X-Title"] = "El remate"

    payload_base = {
        "model": proveedor["model"],
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.65,
        "max_tokens": max_tokens,
    }

    for usar_json_mode in (True, False):
        payload = dict(payload_base)
        if usar_json_mode:
            payload["response_format"] = {"type": "json_object"}
        r = requests.post(proveedor["url"], headers=headers, json=payload, timeout=120)
        if r.status_code == 400 and usar_json_mode:
            continue
        r.raise_for_status()
        data = r.json()
        usage = data.get("usage")
        if isinstance(usage, dict):
            print(
                f"Tokens {proveedor['nombre']} -> "
                f"entrada: {usage.get('prompt_tokens')}, "
                f"salida: {usage.get('completion_tokens')}, "
                f"total: {usage.get('total_tokens')}"
            )
        contenido = data["choices"][0]["message"]["content"]
        return extraer_json(contenido)

    raise RuntimeError("No se obtuvo respuesta utilizable del proveedor.")


def construir_prompts(
    tipo_edicion: str,
    numero_edicion: str,
    fecha_larga: str,
    clima: dict,
    noticias_raw: dict,
    referenciables: list[dict],
    iso_week: int,
    tema_limites: tuple[str, str],
) -> tuple[str, str]:
    area_limites, enfoque_limites = tema_limites

    system_prompt = (
        "Eres la mesa editorial de 'El remate', un periódico en línea en español con tono sobrio, "
        "cercano, analítico y ocasionalmente de humor seco. "
        "DEVUELVES ÚNICAMENTE un objeto JSON válido, sin texto fuera del JSON.\n"
        "REGLAS ESTRICTAS:\n"
        "1. PROHIBIDO usar formato de guion, diálogo o radio (nada de 'Nombre: texto' ni 'Conversación de apertura'). "
        "Todo va redactado como artículos, crónicas, columnas y apuntes editoriales reales.\n"
        "2. PROHIBIDO usar acotaciones escénicas entre corchetes como [pausa], [música] o [cortinilla].\n"
        "3. PROHIBIDO mencionar ciencia ficción, aliens, espacio, laboratorios, experimentos o comentar que los nombres son inusuales.\n"
        "4. Únicas firmas permitidas: Kragor (editorial/portada/sociedad/nota ligera), Plorba (clima), "
        "Vrak (deportes; aficionado del América, Real Madrid y Brighton), Zibix (ciencia, tecnología y Límites del Conocimiento).\n"
        "5. PROHIBIDO inventar marcadores, goles, horarios de partidos o hechos noticiosos que NO aparezcan explícitamente en los datos recibidos. "
        "Si no hay marcador final exacto en los titulares, deja deportes.resultados como [] y deportes.proximos como [].\n"
        "6. No inventes enlaces de archivo: para campos 'archivo' usa ÚNICAMENTE rutas exactas de ARCHIVOS_DISPONIBLES; "
        "si no hay, usa 'seccion' con uno de: #portada, #clima, #noticias, #deportes, #limites, #nota-ligera, #trivia.\n"
        "7. Mantén todos los campos 'imagen' en null.\n"
        "8. EXTENSIÓN REAL: redacta con sustancia periodística, no resúmenes de una frase. Desarrolla contexto, implicaciones y cierre propio.\n"
        "9. FUENTES Y CLIMA EXACTOS: en cada artículo, 'fuente' debe copiar EXACTAMENTE el nombre entre corchetes del titular usado "
        "(prohibido cambiar de medio o mezclar dos fuentes). En clima.nota escribe exactamente 'Los Mochis' y no contradigas "
        "los datos recibidos (si los tramos dicen 'Despejado' y '0 %', no inventes nubosidad ni lluvia).\n"
        "10. SIN DATOS INVENTADOS EN COLUMNAS NI TRIVIA: en 'notaLigera' escribe una reflexión cultural o estampa cotidiana conectada "
        "con la temporada o los temas del día, sin inventar noticias con familias, edades o estadísticas sin fuente. "
        "En 'limitesConocimiento.cita' no pongas años ni títulos bibliográficos si no estás totalmente seguro; prefiere una idea conceptual clara. "
        "En 'trivia' usa únicamente hechos comprobables y evita mitos populares falsos.\n"
        "11. FILTRO EDITORIAL: en 'noticias.articulos' evita publirreportajes, ofertas, guías de compra o FAQ de productos/marcas. "
        "En 'deportes' no trates rumores como salidas confirmadas ni repitas un mismo partido con nombres distintos "
        "(por ejemplo, Rayadas y Monterrey Femenil son el mismo equipo).\n"
        "12. JSON LIMPIO: cierra cada lista antes de abrir la siguiente clave; nunca metas 'apunteEditorial' dentro de 'parrafos'."
    )

    if tipo_edicion == "dominical":
        instruccion_tipo = (
            "EDICIÓN DOMINICAL (extensa en ensayo, sobria en diaria):\n"
            "- apertura.parrafos: 3 párrafos (45–70 palabras c/u) con los temas reales del día.\n"
            "- noticias.articulos: 2 artículos bien desarrollados (2 subsecciones por artículo, 2 párrafos de 45–65 palabras por subsección).\n"
            "- deportes.cronica.parrafos: 3 párrafos (45–70 palabras c/u) basados solo en titulares reales.\n"
            "- limitesConocimiento: 5 a 6 párrafos profundos (55–75 palabras c/u), 3 puntos en 'puntos' (2 oraciones c/u) y 2 preguntas abiertas concretas.\n"
            "- notaLigera.parrafos: 3 párrafos (45–65 palabras c/u)."
        )
    elif tipo_edicion == "vespertina":
        instruccion_tipo = (
            "EDICIÓN VESPERTINA (cierre del día completo y desarrollado):\n"
            "- apertura.parrafos: 3 párrafos (45–70 palabras c/u) nombrando temas reales de los titulares del día.\n"
            "- noticias.articulos: exactamente 4 artículos variando medios y categorías (Tecnología, Ciencia, Sociedad si hay titulares). "
            "Cada artículo lleva 'resumen' de 2 oraciones, 2 subsecciones distintas con 2 párrafos de 45–65 palabras cada una, 'remate' y 'apunteEditorial' de 2 oraciones.\n"
            "- deportes.cronica.parrafos: 3 párrafos (45–70 palabras c/u) priorizando Liga MX y clubes seguidos si aparecen en los titulares.\n"
            "- limitesConocimiento: 3 a 4 párrafos (50–70 palabras c/u), 3 puntos en 'puntos' (2 oraciones c/u) y 2 preguntas abiertas concretas.\n"
            "- notaLigera.parrafos: 3 párrafos (45–65 palabras c/u).\n"
            "- clima.nota: enfócate en esta noche y mañana en Los Mochis."
        )
    else:
        instruccion_tipo = (
            "EDICIÓN MATUTINA (apertura del día completa y desarrollada):\n"
            "- apertura.parrafos: 3 párrafos (45–70 palabras c/u) nombrando temas reales de los titulares del día.\n"
            "- noticias.articulos: exactamente 4 artículos variando medios y categorías (Tecnología, Ciencia, Sociedad si hay titulares). "
            "Cada artículo lleva 'resumen' de 2 oraciones, 2 subsecciones distintas con 2 párrafos de 45–65 palabras cada una, 'remate' y 'apunteEditorial' de 2 oraciones.\n"
            "- deportes.cronica.parrafos: 3 párrafos (45–70 palabras c/u) priorizando Liga MX y clubes seguidos si aparecen en los titulares.\n"
            "- limitesConocimiento: 3 a 4 párrafos (50–70 palabras c/u), 3 puntos en 'puntos' (2 oraciones c/u) y 2 preguntas abiertas concretas.\n"
            "- notaLigera.parrafos: 3 párrafos (45–65 palabras c/u).\n"
            "- clima.nota: enfócate en las próximas horas de hoy en Los Mochis."
        )

    esquema = {
        "apertura": {
            "titulo": "str",
            "bajada": "str",
            "parrafos": ["str", "str", "str"],
            "apunteEditorial": {"etiqueta": "Apunte editorial", "texto": "str", "autor": "Kragor"},
            "relacionado": {"etiqueta": "En este número", "texto": "str", "seccion": "#noticias"},
        },
        "enSeguimiento": [
            {"nota": "Serie semanal:", "titulo": "str", "seccion": "#limites"},
            {"nota": "str", "titulo": "str", "seccion": "#noticias"},
        ],
        "clima": {
            "nota": "1 párrafo práctico de 60–85 palabras para Los Mochis fiel a los tramos",
        },
        "noticias": {
            "titulo": "Noticias y artículos",
            "introduccion": "1 oración concreta sobre los temas incluidos",
            "articulos": [
                {
                    "destacado": True,
                    "categoria": "Tecnología|Ciencia|Sociedad",
                    "autor": "Zibix|Kragor",
                    "titulo": "str",
                    "resumen": "2 oraciones",
                    "secciones": [
                        {"subtitulo": "str", "parrafos": ["str", "str"]},
                        {"subtitulo": "str", "parrafos": ["str", "str"]},
                    ],
                    "remate": "str",
                    "apunteEditorial": {"etiqueta": "Opinión", "texto": "2 oraciones", "autor": "Zibix|Kragor"},
                    "fuente": "nombre exacto entre corchetes",
                    "relacionado": {"texto": "str", "seccion": "#portada"},
                    "imagen": None,
                }
            ],
        },
        "deportes": {
            "cronica": {"titulo": "str", "parrafos": ["str", "str", "str"]},
            "resultados": [],
            "proximos": [],
            "apunteCronista": {"etiqueta": "Apunte del cronista", "texto": "2 oraciones", "autor": "Vrak"},
            "relacionado": {"texto": "str", "seccion": "#portada"},
        },
        "limitesConocimiento": {
            "titulo": "str",
            "subtitulo": "str",
            "parrafos": ["str", "str", "str", "str"],
            "cita": "frase o concepto veraz sin inventar años ni fuentes",
            "puntos": [
                {"titulo": "str", "descripcion": "2 oraciones"},
                {"titulo": "str", "descripcion": "2 oraciones"},
                {"titulo": "str", "descripcion": "2 oraciones"},
            ],
            "preguntasAbiertas": {"titulo": "Preguntas abiertas", "texto": "2 preguntas concretas"},
            "relacionado": {"texto": "str", "seccion": "#noticias"},
        },
        "notaLigera": {
            "categoria": "Columna cultural",
            "titulo": "str",
            "parrafos": ["str", "str", "str"],
            "apunteEditorial": {"etiqueta": "Dato al margen", "texto": "1–2 oraciones", "autor": "Kragor"},
        },
        "trivia": {
            "pregunta": "str",
            "respuesta": "str",
            "nota": "1–2 oraciones comprobables",
        },
    }

    archivos_txt = json.dumps(referenciables, ensure_ascii=False) if referenciables else "[]"

    user_prompt = (
        f"FECHA: {fecha_larga}\n"
        f"EDICIÓN: {tipo_edicion.capitalize()} ({numero_edicion})\n\n"
        f"{instruccion_tipo}\n\n"
        f"TEMA SEMANAL DE LÍMITES (Semana {iso_week}): {area_limites} — {enfoque_limites}\n\n"
        f"CLIMA REAL OPEN-METEO (NO alterar números ni condiciones):\n{json.dumps(clima['tramos'], ensure_ascii=False)}\n"
        f"Mínima: {clima['minima']} | Máxima: {clima['maxima']} | Resumen oficial: {clima['resumen']}\n\n"
        f"ARCHIVOS_DISPONIBLES (únicos válidos para 'archivo'): {archivos_txt}\n\n"
        f"TITULARES RSS GENERALES [Fuente | categoría] (copia el nombre exacto de Fuente):\n"
        f"{formatear_titulares(noticias_raw['general'])}\n\n"
        f"TITULARES RSS DEPORTES [Fuente | categoría]:\n"
        f"{formatear_titulares(noticias_raw['deportes'])}\n\n"
        f"Devuelve un JSON con exactamente esta estructura (si hay marcador final exacto en titulares deportivos, puedes llenar resultados/proximos; si no, déjalos en []):\n"
        f"{json.dumps(esquema, ensure_ascii=False)}"
    )
    return system_prompt, user_prompt


def validar_enlace(obj: dict | None, archivos_validos: set[str], fallback_seccion: str = "#portada") -> dict:
    if not isinstance(obj, dict):
        return {"texto": "Volver a portada", "seccion": fallback_seccion}
    res = {}
    if "etiqueta" in obj and obj["etiqueta"]:
        res["etiqueta"] = str(obj["etiqueta"])
    if "nota" in obj and obj["nota"]:
        res["nota"] = str(obj["nota"])
    res["texto" if "texto" in obj else "titulo"] = str(obj.get("texto") or obj.get("titulo") or "Continuar lectura")
    arch = obj.get("archivo")
    sec = obj.get("seccion")
    if isinstance(arch, str) and arch in archivos_validos:
        res["archivo"] = arch
    elif isinstance(sec, str) and sec in SECCIONES_VALIDAS:
        res["seccion"] = sec
    else:
        res["seccion"] = fallback_seccion
    return res


def construir_edicion_sin_ia(
    clima: dict,
    noticias_raw: dict,
    referenciables: list[dict],
    tema_limites: tuple[str, str],
) -> dict:
    area, enfoque = tema_limites
    articulos = []
    for i, item in enumerate(noticias_raw["general"][:4]):
        articulos.append({
            "destacado": i == 0,
            "categoria": item["categoria"].capitalize(),
            "autor": "Zibix" if item["categoria"] in ("ciencia", "tecnologia") else "Kragor",
            "titulo": item["titulo"],
            "resumen": item["resumen"] or "Nota recuperada directamente de la fuente RSS.",
            "secciones": [{"subtitulo": "Resumen disponible", "parrafos": [item["resumen"] or item["titulo"]]}],
            "remate": "Edición breve generada sin redacción automática por indisponibilidad temporal de las APIs.",
            "fuente": item["fuente"],
            "imagen": None,
        })

    dep_parrafos = [
        f"{d['titulo']} ({d['fuente']})" for d in noticias_raw["deportes"][:4]
    ] or ["No se recibieron titulares deportivos nuevos en esta pasada."]

    return {
        "apertura": {
            "titulo": "Edición de respaldo con datos en directo",
            "bajada": "Los proveedores de redacción no respondieron en este cierre; publicamos el pronóstico real de Los Mochis y los titulares recibidos.",
            "parrafos": [
                "Para no interrumpir la lectura, esta entrega conserva el parte meteorológico verificado y la selección de titulares directos desde las fuentes RSS configuradas.",
                "La próxima ejecución volverá a intentar la redacción completa en cuanto se restablezca el servicio.",
            ],
            "apunteEditorial": {
                "etiqueta": "Apunte editorial",
                "texto": "Ante cualquier falla externa, primero el dato verificable y luego la opinión.",
                "autor": "Kragor",
            },
            "relacionado": {"etiqueta": "En este número", "texto": "Ir a noticias y titulares", "seccion": "#noticias"},
        },
        "enSeguimiento": [
            {"nota": "Serie semanal:", "titulo": area, "seccion": "#limites"},
        ],
        "clima": {"nota": clima["nota"]},
        "noticias": {
            "titulo": "Noticias y artículos",
            "introduccion": "Selección directa de titulares RSS (modo de respaldo).",
            "articulos": articulos,
        },
        "deportes": {
            "cronica": {"titulo": "Titulares deportivos del corte", "parrafos": dep_parrafos},
            "resultados": [],
            "proximos": [],
            "apunteCronista": {
                "etiqueta": "Apunte del cronista",
                "texto": "Sin redacción extendida en esta pasada; se omiten marcadores no confirmados.",
                "autor": "Vrak",
            },
            "relacionado": {"texto": "Volver a portada", "seccion": "#portada"},
        },
        "limitesConocimiento": {
            "titulo": area,
            "subtitulo": enfoque,
            "parrafos": [enfoque],
            "cita": "Toda buena pregunta sobrevive a los resúmenes breves.",
            "puntos": [{"titulo": "En pausa editorial", "descripcion": "El desarrollo extenso se retomará en la siguiente ejecución con redacción activa."}],
            "preguntasAbiertas": {"titulo": "Preguntas abiertas", "texto": "¿Qué parte de este tema merece revisarse con mayor rigor en el próximo número?"},
        },
        "notaLigera": {
            "categoria": "Columna breve",
            "titulo": "Pausa técnica en la mesa",
            "parrafos": ["Hay días en que hasta la imprenta sale con lo esencial: clima, titulares y cierre limpio."],
            "apunteEditorial": {"etiqueta": "Dato al margen", "texto": "El sistema reintentará automáticamente en el siguiente horario.", "autor": "Kragor"},
        },
        "trivia": {
            "pregunta": "¿Qué huso horario fijo mantiene Sinaloa durante todo el año (UTC)?",
            "respuesta": "UTC-7",
            "nota": "Sin cambio de horario de verano, los cierres matutino y vespertino mantienen siempre la misma referencia solar.",
        },
    }


def ensamblar_edicion(
    raw: dict,
    new_id: str,
    numero_edicion: str,
    tipo_edicion: str,
    fecha_larga: str,
    clima: dict,
    referenciables: list[dict],
    iso_week: int,
) -> dict:
    raw = limpiar_acotaciones(raw)
    archivos_validos = {item["archivo"] for item in referenciables}

    ap = raw.get("apertura") or {}
    apertura = {
        "numeroEdicion": numero_edicion,
        "titulo": str(ap.get("titulo") or "Edición del día"),
        "bajada": str(ap.get("bajada") or ""),
        "autor": "Kragor",
        "imagen": None,
        "parrafos": [str(p) for p in (ap.get("parrafos") or []) if str(p).strip()],
        "apunteEditorial": {
            "etiqueta": "Apunte editorial",
            "texto": str(((ap.get("apunteEditorial") or {}).get("texto")) or ""),
            "autor": "Kragor",
        },
        "relacionado": validar_enlace(ap.get("relacionado"), archivos_validos, "#noticias"),
    }

    seguimiento = []
    for item in (raw.get("enSeguimiento") or [])[:3]:
        if isinstance(item, dict) and item.get("titulo"):
            seg = validar_enlace(item, archivos_validos, "#limites")
            seg.setdefault("nota", "En seguimiento:")
            seguimiento.append(seg)

    cl_ia = raw.get("clima") or {}
    clima_final = {
        "ciudad": "Los Mochis, Sinaloa",
        "autor": "Plorba",
        "resumen": clima["resumen"],
        "minima": clima["minima"],
        "maxima": clima["maxima"],
        "tramos": clima["tramos"],
        "nota": str(cl_ia.get("nota") or clima["nota"]),
    }

    not_ia = raw.get("noticias") or {}
    articulos = []
    for a in not_ia.get("articulos") or []:
        if not isinstance(a, dict) or not a.get("titulo"):
            continue
        autor = a.get("autor") if a.get("autor") in ("Zibix", "Kragor") else "Zibix"
        art = {
            "destacado": len(articulos) == 0,
            "categoria": str(a.get("categoria") or "Actualidad"),
            "autor": autor,
            "titulo": str(a["titulo"]),
            "resumen": str(a.get("resumen") or ""),
            "secciones": [
                {
                    "subtitulo": str(s.get("subtitulo") or ""),
                    "parrafos": [str(p) for p in (s.get("parrafos") or []) if str(p).strip()],
                }
                for s in (a.get("secciones") or [])
                if isinstance(s, dict)
            ],
            "remate": str(a.get("remate") or ""),
            "fuente": str(a.get("fuente") or "Redacción").split("|")[0].strip(),
            "imagen": None,
        }
        if art["destacado"]:
            art["numeroEdicion"] = numero_edicion
        if isinstance(a.get("apunteEditorial"), dict) and a["apunteEditorial"].get("texto"):
            art["apunteEditorial"] = {
                "etiqueta": str(a["apunteEditorial"].get("etiqueta") or "Opinión"),
                "texto": str(a["apunteEditorial"]["texto"]),
                "autor": autor,
            }
        if isinstance(a.get("relacionado"), dict):
            art["relacionado"] = validar_enlace(a["relacionado"], archivos_validos, "#portada")
        articulos.append(art)

    noticias = {
        "titulo": "Noticias y artículos",
        "introduccion": str(not_ia.get("introduccion") or ""),
        "articulos": articulos,
    }

    dep = raw.get("deportes") or {}
    resultados = []
    for r in dep.get("resultados") or []:
        if not isinstance(r, dict):
            continue
        ganador = str(r.get("ganador") or "empate").lower()
        if ganador not in ("local", "visitante", "empate"):
            ganador = "empate"
        resultados.append({
            "competicion": str(r.get("competicion") or ""),
            "estado": str(r.get("estado") or "Final"),
            "equipoLocal": str(r.get("equipoLocal") or ""),
            "marcadorLocal": str(r.get("marcadorLocal") or ""),
            "equipoVisitante": str(r.get("equipoVisitante") or ""),
            "marcadorVisitante": str(r.get("marcadorVisitante") or ""),
            "ganador": ganador,
            "nota": str(r.get("nota") or ""),
        })

    proximos = []
    for p in dep.get("proximos") or []:
        if not isinstance(p, dict):
            continue
        proximos.append({
            "competicion": str(p.get("competicion") or ""),
            "fechaHora": str(p.get("fechaHora") or ""),
            "equipoLocal": str(p.get("equipoLocal") or ""),
            "equipoVisitante": str(p.get("equipoVisitante") or ""),
            "nota": str(p.get("nota") or ""),
        })

    deportes = {
        "titulo": "Deportes",
        "autor": "Vrak",
        "cronica": {
            "titulo": str(((dep.get("cronica") or {}).get("titulo")) or "Crónica deportiva"),
            "parrafos": [str(x) for x in ((dep.get("cronica") or {}).get("parrafos") or []) if str(x).strip()],
        },
        "resultados": resultados,
        "proximos": proximos,
        "apunteCronista": {
            "etiqueta": "Apunte del cronista",
            "texto": str(((dep.get("apunteCronista") or {}).get("texto")) or ""),
            "autor": "Vrak",
        },
    }
    if isinstance(dep.get("relacionado"), dict):
        deportes["relacionado"] = validar_enlace(dep["relacionado"], archivos_validos, "#portada")

    lim = raw.get("limitesConocimiento") or {}
    limites = {
        "serie": "Serie semanal · Límites del Conocimiento",
        "entrega": f"Entrega {iso_week}",
        "titulo": str(lim.get("titulo") or "Límites del conocimiento"),
        "subtitulo": str(lim.get("subtitulo") or ""),
        "autor": "Zibix",
        "imagen": None,
        "parrafos": [str(p) for p in (lim.get("parrafos") or []) if str(p).strip()],
        "cita": str(lim.get("cita") or ""),
        "puntos": [
            {"titulo": str(pt.get("titulo") or ""), "descripcion": str(pt.get("descripcion") or "")}
            for pt in (lim.get("puntos") or [])
            if isinstance(pt, dict) and pt.get("titulo")
        ],
        "preguntasAbiertas": {
            "titulo": "Preguntas abiertas",
            "texto": str(((lim.get("preguntasAbiertas") or {}).get("texto")) or ""),
        },
    }
    if isinstance(lim.get("relacionado"), dict):
        limites["relacionado"] = validar_enlace(lim["relacionado"], archivos_validos, "#noticias")

    nl = raw.get("notaLigera") or {}
    nl_apunte = nl.get("apunteEditorial") or {}
    nl_apunte_texto = str(nl_apunte.get("texto") or "").strip()
    nl_parrafos = []
    for p in nl.get("parrafos") or []:
        s = str(p).strip()
        if not s or s in ("apunteEditorial", ":"):
            continue
        if s.startswith("{") and "etiqueta" in s and "texto" in s:
            if not nl_apunte_texto:
                m = re.search(r"""['"]texto['"]\s*:\s*(['"])(.*?)\1\s*(?:,|})""", s)
                if m:
                    nl_apunte_texto = m.group(2).strip()
            continue
        nl_parrafos.append(s)

    nota_ligera = {
        "categoria": str(nl.get("categoria") or "Columna cultural"),
        "titulo": str(nl.get("titulo") or "Apunte al cierre"),
        "autor": "Kragor",
        "imagen": None,
        "parrafos": nl_parrafos,
        "apunteEditorial": {
            "etiqueta": str(nl_apunte.get("etiqueta") or "Dato al margen"),
            "texto": nl_apunte_texto,
            "autor": "Kragor",
        },
    }

    tr = raw.get("trivia") or {}
    trivia = {
        "pregunta": str(tr.get("pregunta") or ""),
        "respuesta": str(tr.get("respuesta") or ""),
        "nota": str(tr.get("nota") or ""),
    }

    return {
        "id": new_id,
        "numeroEdicion": numero_edicion,
        "tipoEdicion": tipo_edicion.capitalize(),
        "fecha": fecha_larga,
        "apertura": apertura,
        "enSeguimiento": seguimiento,
        "clima": clima_final,
        "noticias": noticias,
        "deportes": deportes,
        "limitesConocimiento": limites,
        "notaLigera": nota_ligera,
        "trivia": trivia,
    }


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

    now_local = dt.datetime.now(TZ)
    tipo_edicion = determinar_tipo_edicion(now_local)
    fecha_iso = now_local.strftime("%Y-%m-%d")
    new_id = f"{fecha_iso}-{tipo_edicion}"
    fecha_corta = f"{now_local.day} de {MESES[now_local.month - 1]} de {now_local.year}"
    fecha_larga = f"{DIAS[now_local.weekday()]}, {fecha_corta}"
    iso_week = now_local.isocalendar()[1]
    tema_limites = TEMAS_LIMITES[iso_week % len(TEMAS_LIMITES)]

    prev_latest, index_list = cargar_archivo_actual()
    numero_edicion = calcular_numero_edicion(prev_latest, index_list, new_id)
    referenciables = listar_archivos_referenciables(prev_latest, index_list, new_id)

    print(f"Generando {new_id} ({numero_edicion}) | Semana {iso_week} -> {tema_limites[0]}")

    clima = obtener_clima(now_local, tipo_edicion)
    noticias_raw = recolectar_feeds()
    print(f"RSS cargados -> generales: {len(noticias_raw['general'])}, deportes: {len(noticias_raw['deportes'])}")

    proveedores = construir_proveedores()
    system_prompt, user_prompt = construir_prompts(
        tipo_edicion, numero_edicion, fecha_larga, clima,
        noticias_raw, referenciables, iso_week, tema_limites,
    )

    raw_edicion = None
    for p in proveedores:
        try:
            es_gemini = "generativelanguage.googleapis.com" in p["url"].lower()
            if es_gemini:
                max_tokens_p = 12000
            else:
                max_tokens_p = 4600 if tipo_edicion == "dominical" else 4400
            print(f"Intentando proveedor {p['nombre']} ({p['model']}, max_tokens={max_tokens_p})...")
            raw_edicion = llamar_ia(p, system_prompt, user_prompt, max_tokens_p)
            print(f"Éxito con {p['nombre']}.")
            break
        except Exception as exc:
            print(f"[FALLO {p['nombre']}] {exc}")

    if raw_edicion is None:
        print("Ningún proveedor respondió. Generando edición de respaldo sin IA.")
        raw_edicion = construir_edicion_sin_ia(clima, noticias_raw, referenciables, tema_limites)

    edicion = ensamblar_edicion(
        raw_edicion, new_id, numero_edicion, tipo_edicion,
        fecha_larga, clima, referenciables, iso_week,
    )

    # Mover la edición anterior a data/archivo/ solo si es distinta a la actual
    if prev_latest and prev_latest.get("id") and prev_latest["id"] != new_id:
        prev_id = prev_latest["id"]
        prev_arch_path = ARCHIVE_DIR / f"{prev_id}.json"
        if not prev_arch_path.exists():
            prev_arch_path.write_text(
                json.dumps(prev_latest, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        encontrado = False
        for entry in index_list:
            if entry.get("id") == prev_id:
                entry["archivo"] = f"./data/archivo/{prev_id}.json"
                encontrado = True
        if not encontrado:
            prev_fecha = str(prev_latest.get("fecha") or "")
            if ", " in prev_fecha:
                prev_fecha = prev_fecha.split(", ", 1)[1]
            index_list.insert(0, {
                "id": prev_id,
                "numeroEdicion": prev_latest.get("numeroEdicion", ""),
                "fecha": prev_fecha,
                "tipoEdicion": prev_latest.get("tipoEdicion", ""),
                "titulo": (prev_latest.get("apertura") or {}).get("titulo", ""),
                "archivo": f"./data/archivo/{prev_id}.json",
            })

    # Quitar duplicado del mismo id si se relanza el mismo turno
    index_list = [e for e in index_list if e.get("id") != new_id]
    index_list.insert(0, {
        "id": new_id,
        "numeroEdicion": numero_edicion,
        "fecha": fecha_corta,
        "tipoEdicion": tipo_edicion.capitalize(),
        "titulo": edicion["apertura"]["titulo"],
        "archivo": "./data/latest.json",
    })

    LATEST_PATH.write_text(json.dumps(edicion, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    INDEX_PATH.write_text(json.dumps(index_list, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Publicado en {LATEST_PATH} y actualizado {INDEX_PATH}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[ERROR FATAL] {exc}", file=sys.stderr)
        sys.exit(1)
