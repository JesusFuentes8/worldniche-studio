import os
import re
from dotenv import load_dotenv
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

load_dotenv()


def _get_youtube_client():
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise ValueError("Falta YOUTUBE_API_KEY en el archivo .env")
    return build("youtube", "v3", developerKey=api_key)


def _extraer_identificador(entrada: str) -> tuple[str, str]:
    """Devuelve (tipo, valor) donde tipo es 'handle', 'channel_id' o 'username'."""
    texto = entrada.strip().rstrip("/")

    # @handle directo
    if texto.startswith("@"):
        return "handle", texto

    # URL con /@handle
    m_handle = re.search(r"youtube\.com/(@[A-Za-z0-9._-]+)", texto, re.IGNORECASE)
    if m_handle:
        return "handle", m_handle.group(1)

    # URL con /channel/UC...
    m_channel = re.search(r"youtube\.com/channel/(UC[A-Za-z0-9_-]+)", texto, re.IGNORECASE)
    if m_channel:
        return "channel_id", m_channel.group(1)

    # URL con /user/nombre o /c/nombre
    m_user = re.search(r"youtube\.com/(?:user|c)/([A-Za-z0-9._-]+)", texto, re.IGNORECASE)
    if m_user:
        return "username", m_user.group(1)

    raise ValueError("No se pudo reconocer el canal. Usa una URL de YouTube o un @handle válido.")


def _resolver_canal(youtube, entrada: str) -> dict:
    tipo, valor = _extraer_identificador(entrada)

    if tipo == "handle":
        req = youtube.channels().list(part="snippet,contentDetails,statistics", forHandle=valor)
    elif tipo == "channel_id":
        req = youtube.channels().list(part="snippet,contentDetails,statistics", id=valor)
    else:
        req = youtube.channels().list(part="snippet,contentDetails,statistics", forUsername=valor)

    res = req.execute()
    items = res.get("items", [])

    # Respaldo por búsqueda si /c/ o /user/ no devolvió resultado directo
    if not items and tipo == "username":
        search_res = youtube.search().list(
            part="snippet", q=valor, type="channel", maxResults=1
        ).execute()
        search_items = search_res.get("items", [])
        if search_items:
            cid = search_items[0]["snippet"]["channelId"]
            res = youtube.channels().list(
                part="snippet,contentDetails,statistics", id=cid
            ).execute()
            items = res.get("items", [])

    if not items:
        raise ValueError(f"No se encontró ningún canal de YouTube para: {entrada}")

    ch = items[0]
    return {
        "channel_id": ch["id"],
        "titulo": ch["snippet"]["title"],
        "handle": ch["snippet"].get("customUrl", valor),
        "uploads_playlist_id": ch["contentDetails"]["relatedPlaylists"]["uploads"],
        "suscriptores": int(ch["statistics"].get("subscriberCount", 0)),
    }


def recolectar_videos_canal(entrada_canal: str, max_videos: int = 30) -> dict:
    """
    Agente 1 (Recolector):
    Obtiene los datos básicos del canal y las métricas de sus últimos `max_videos`.
    """
    try:
        youtube = _get_youtube_client()
        canal = _resolver_canal(youtube, entrada_canal)
        uploads_id = canal["uploads_playlist_id"]

        # 1. Obtener IDs de los últimos N videos desde la playlist de subidas (cuesta 1 unidad por página)
        video_ids = []
        next_page = None
        while len(video_ids) < max_videos:
            faltan = min(50, max_videos - len(video_ids))
            pl_res = youtube.playlistItems().list(
                part="contentDetails",
                playlistId=uploads_id,
                maxResults=faltan,
                pageToken=next_page,
            ).execute()

            for item in pl_res.get("items", []):
                video_ids.append(item["contentDetails"]["videoId"])

            next_page = pl_res.get("nextPageToken")
            if not next_page:
                break

        if not video_ids:
            raise ValueError(f"El canal '{canal['titulo']}' no tiene videos públicos disponibles.")

        # 2. Obtener detalles y estadísticas en bloques de 50
        videos = []
        for i in range(0, len(video_ids), 50):
            lote = video_ids[i : i + 50]
            vid_res = youtube.videos().list(
                part="snippet,statistics",
                id=",".join(lote),
            ).execute()

            for v in vid_res.get("items", []):
                snippet = v.get("snippet", {})
                stats = v.get("statistics", {})
                vistas = int(stats.get("viewCount", 0))
                likes = int(stats.get("likeCount", 0))
                comentarios = int(stats.get("commentCount", 0))
                interaccion = round(((likes + comentarios) / vistas) * 100, 2) if vistas > 0 else 0.0

                videos.append(
                    {
                        "video_id": v["id"],
                        "titulo": snippet.get("title", ""),
                        "descripcion": (snippet.get("description", "") or "")[:300],
                        "tags": snippet.get("tags", [])[:10],
                        "fecha": (snippet.get("publishedAt", "") or "")[:10],
                        "vistas": vistas,
                        "likes": likes,
                        "comentarios": comentarios,
                        "interaccion": interaccion,
                        "url": f"https://www.youtube.com/watch?v={v['id']}",
                        "nicho_ia": "Sin clasificar",
                    }
                )

        return {
            "canal_info": canal,
            "videos": videos,
        }

    except HttpError as e:
        raise RuntimeError(f"Error de YouTube API ({e.resp.status}): {e._get_reason()}") from e