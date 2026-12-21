import json
from pathlib import Path
import feedparser
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
    "Accept-Language": "es-MX,es;q=0.9,en;q=0.8",
}


def extraer_imagen_https(entry) -> str | None:
    for attr in ("media_content", "media_thumbnail"):
        items = getattr(entry, attr, None) or []
        for item in items:
            url = (item.get("url") or "").strip()
            if url.startswith("https://"):
                return url
    for enc in getattr(entry, "enclosures", None) or []:
        url = (enc.get("href") or enc.get("url") or "").strip()
        mime = (enc.get("type") or "").lower()
        if url.startswith("https://") and ("image" in mime or url.endswith((".jpg", ".jpeg", ".png", ".webp"))):
            return url
    return None


def main() -> None:
    feeds_path = Path("feeds.json")
    feeds = json.loads(feeds_path.read_text(encoding="utf-8"))
    print(f"Probando {len(feeds)} fuentes...\n")

    for feed in feeds:
        nombre = feed["nombre"]
        url = feed["url"]
        if not feed.get("activo", True):
            print(f"[INACTIVO] {nombre}")
            continue
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                print(f"[ERROR {r.status_code}] {nombre} -> {url}")
                continue
            parsed = feedparser.parse(r.content)
            entries = parsed.entries or []
            con_img = sum(1 for e in entries[:10] if extraer_imagen_https(e))
            ultima = entries[0].get("published", "sin fecha") if entries else "sin notas"
            print(f"[OK] {nombre} ({feed['categoria']}): {len(entries)} notas | última: {ultima} | fotos https (primeras 10): {con_img}")
            if entries:
                print(f"     Ejemplo: {entries[0].get('title', '').strip()[:100]}")
        except Exception as exc:
            print(f"[FALLO] {nombre} -> {exc}")


if __name__ == "__main__":
    main()
