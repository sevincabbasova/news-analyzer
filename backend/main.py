
from contextlib import asynccontextmanager
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from rss_reader import main as fetch_rss_news

import json
from pathlib import Path
import time
import requests

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from db import get_rss_news, get_rss_news_by_id
from scraper import get_full_article
from vector_db import search_news


# Ollama API ünvanı
OLLAMA_URL = "http://localhost:11434/api/generate"

MAX_DISTANCE = 10.0


# RSS scheduler
scheduler = BackgroundScheduler()


# Request modeli
class AskRequest(BaseModel):
    question: str


# Frontend faylının yolu
FRONTEND_FILE = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "index.html"
)


# FastAPI lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):

    print("LIFESPAN BASLADI")

    scheduler.add_job(
        fetch_rss_news,
        trigger="interval",
        minutes=30,
        id="rss_news_update",
        replace_existing=True,
        next_run_time=datetime.now(),
        max_instances=1,
        coalesce=True,
    )

    print("RSS JOB ELAVE EDILDI")

    scheduler.start()

    print("SCHEDULER START OLDU")

    yield

    print("LIFESPAN DAYANDIRILIR")

    scheduler.shutdown(wait=False)

    print("RSS AVTOMATIK YENILENME SISTEMI DAYANDI")


# FastAPI tətbiqi
app = FastAPI(
    title="News Analyzer",
    lifespan=lifespan
)


# Ana səhifə
@app.get("/")
def home():

    print("Frontend yolu:", FRONTEND_FILE)
    print("Fayl mövcuddur:", FRONTEND_FILE.exists())

    if not FRONTEND_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Fayl tapılmadı: {FRONTEND_FILE}"
        )

    return FileResponse(FRONTEND_FILE)


# Son xəbərlər
@app.get("/news")
def get_news():

    try:
        news = get_rss_news()

        print("SON XƏBƏRLƏRİN SAYI:", len(news))

        return {
            "news": news
        }

    except Exception as error:

        print("GET NEWS XƏTASI:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Xəbərləri bazadan yükləmək mümkün olmadı."
        )


# Xəbərin tam məlumatı
@app.get("/news/{news_id}")
def get_news_detail(news_id: int):

    try:
        news = get_rss_news_by_id(news_id)

        if news is None:
            raise HTTPException(
                status_code=404,
                detail="Xəbər tapılmadı."
            )

        article = get_full_article(
            news["url"],
            news["source"]
        )

        return {
            **news,
            "body": article["body"],
            "image_url": (
                article.get("image_url")
                or news.get("image_url")
            ),
            "from_database": article.get("from_database")
        }

    except HTTPException:
        raise

    except Exception as error:

        print("GET NEWS DETAIL XETASI:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Xəbərin tam məlumatını yükləmək mümkün olmadı."
        )


# Xəbərləri stream formatında göndərən generator
def generate_news_stream(results):

    for item in results:

        news_id = int(item["id"])

        news = get_rss_news_by_id(news_id)

        if news is None:
            continue

        news["score"] = item["score"]

        yield json.dumps(
            news,
            ensure_ascii=False
        ) + "\n"


# /ask endpoint-i
@app.post("/ask")
def ask_question(request: AskRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Sual boş ola bilməz."
        )

    try:
        print("\n========== ASK ENDPOINT ==========")
        print("SUAL:", question)

        # 1. Hybrid Search + Reranking
        search_start = time.perf_counter()

        results = search_news(
            question,
            limit=5
        )

        search_time = time.perf_counter() - search_start

        print("Tapılan xəbər sayı:", len(results))
        print(
            f"Search + Reranking vaxtı: {search_time:.3f} saniyə"
        )

        # 2. Uyğun xəbər tapılmadıqda
        if not results:
            raise HTTPException(
                status_code=404,
                detail="Bu suala uyğun xəbər tapılmadı."
            )

        # 3. AI cavabını hissə-hissə göndəririk
        return StreamingResponse(
            generate_answer(question, results),
            media_type="text/plain; charset=utf-8"
        )

    except HTTPException:
        raise

    except Exception as error:

        print("ASK XETASI:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Sualın cavablandırılması zamanı xəta baş verdi."
        )


# /stream endpoint-i
@app.post("/stream")
def stream_news(request: AskRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Sual boş ola bilməz."
        )

    try:
        print("\n========== STREAM ENDPOINT ==========")
        print("STREAM SUALI:", question)

        # 1. Hybrid Search + Reranking
        results = search_news(
            question,
            limit=5
        )

        print("Tapılan xəbər sayı:", len(results))

        # 2. Uyğun xəbər tapılmadıqda
        if not results:
            raise HTTPException(
                status_code=404,
                detail="Bu suala uyğun xəbər tapılmadı."
            )

        # 3. Xəbərləri bir-bir stream edirik
        return StreamingResponse(
            generate_news_stream(results),
            media_type="application/x-ndjson"
        )

    except HTTPException:
        raise

    except Exception as error:

        print("STREAM XETASI:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Xəbərlərin axtarışı zamanı xəta baş verdi."
        )


# Ollama ilə AI cavabı yaradan generator
def generate_answer(question, results):

    # 1. Axtarış nəticələrindən kontekst hazırlayırıq
    context = "\n\n".join(
        item["document"][:1200]
        for item in results[:3]
    )

    # 2. LLM üçün prompt hazırlayırıq
    prompt = f"""
    Sən xəbər analiz köməkçisisən.
    Yalnız verilən xəbərlərə əsaslanaraq Azərbaycan dilində qısa cavab ver.

    Xəbərlər:
    {context}

    Sual:
    {question}

    Cavab:
    """

    try:
        # 3. Ollama-ya streaming sorğusu göndəririk
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": "llama3.1",
                "prompt": prompt,
                "stream": True,
                "keep_alive": "30m",
                "options": {
                    "num_predict": 120,
                    "num_ctx": 2048
                }
            },
            stream=True,
            timeout=300
        )

        # 4. HTTP xətasını yoxlayırıq
        response.raise_for_status()

        # 5. Ollama-dan gələn hissələri oxuyuruq
        for line in response.iter_lines():

            if line:
                data = json.loads(line)

                # Ollama xətasını yoxlayırıq
                if data.get("error"):
                    raise HTTPException(
                        status_code=502,
                        detail="Ollama: " + data["error"]
                    )

                # Cavabın cari hissəsini götürürük
                chunk = data.get("response", "")

                # Hissəni dərhal ötürürük
                if chunk:
                    yield chunk

                # Cavab tamamlanıbsa, dövrü dayandırırıq
                if data.get("done"):
                    break

    except requests.exceptions.Timeout:

        raise HTTPException(
            status_code=504,
            detail="Ollama 5 dəqiqə ərzində cavab qaytarmadı."
        )

    except requests.exceptions.RequestException as error:

        print("OLLAMA XETASI:", repr(error))

        raise HTTPException(
            status_code=502,
            detail="Ollama ilə əlaqə yaratmaq mümkün olmadı."
        )

    except json.JSONDecodeError as error:

        print("JSON XETASI:", repr(error))

        raise HTTPException(
            status_code=502,
            detail="Ollama-dan düzgün JSON məlumatı alınmadı."
        )


 

