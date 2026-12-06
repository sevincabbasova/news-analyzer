
import time
import chromadb
from sentence_transformers import SentenceTransformer
from sentence_transformers import CrossEncoder


# Embedding modeli
model = SentenceTransformer("all-MiniLM-L6-v2")

# Reranker modeli
reranker = CrossEncoder("BAAI/bge-reranker-v2-m3")


# ChromaDB bazasını yaratmaq
client = chromadb.PersistentClient(path="./chroma_db")


# Xəbərlər üçün kolleksiya yaratmaq
collection = client.get_or_create_collection(
    name="news"
)


# Xəbəri ChromaDB-yə əlavə etmək
def add_news(news_id: int, title: str, summary: str, url: str):

    text = f"{title}\n{summary}"

    embedding = model.encode(text).tolist()

    collection.upsert(
        ids=[str(news_id)],
        documents=[text],
        embeddings=[embedding],
        metadatas=[{
            "news_id": news_id,
            "title": title,
            "url": url
        }]
    )


# Keyword Search
def keyword_search(query: str, limit: int = 20):

    data = collection.get(
        include=["documents", "metadatas"]
    )

    results = []

    query_words = query.lower().split()

    for news_id, document, metadata in zip(
        data["ids"],
        data["documents"],
        data["metadatas"]
    ):

        document_lower = document.lower()

        matched_words = sum(
            1 for word in query_words
            if word in document_lower
        )

        if matched_words > 0:
            results.append({
                "id": news_id,
                "document": document,
                "metadata": metadata,
                "keyword_score": matched_words
            })

    results.sort(
        key=lambda x: x["keyword_score"],
        reverse=True
    )

    return results[:limit]


# Reranking
def rerank_news(query: str, results: dict, limit: int = 5):

    documents = results["documents"][0]
    ids = results["ids"][0]
    metadatas = results["metadatas"][0]

    pairs = [
        [query, document]
        for document in documents
    ]

    scores = reranker.predict(
        pairs,
        batch_size=5,
        show_progress_bar=False
    )

    ranked_results = sorted(
        zip(ids, documents, metadatas, scores),
        key=lambda x: x[3],
        reverse=True
    )

    return [
        {
            "id": news_id,
            "document": document,
            "metadata": metadata,
            "score": float(score)
        }
        for news_id, document, metadata, score in ranked_results[:limit]
    ]


# Relevance Filtering
def filter_relevant_news(results):

    sorted_results = sorted(
        results,
        key=lambda item: item["score"],
        reverse=True
    )

    # Minimum uyğunluq balı
    MIN_SCORE = 0.5

    filtered_results = [
        item
        for item in sorted_results
        if item["score"] >= MIN_SCORE
    ]

    print(
        "Ən yüksək score:",
        sorted_results[0]["score"] if sorted_results else None
    )

    print("Minimum score:", MIN_SCORE)

    return filtered_results


# Hybrid Search + Reranking + Relevance Filtering
def search_news(query: str, limit: int = 5):

    total_start = time.perf_counter()

    # 1. Semantic Search - Embedding
    stage_start = time.perf_counter()

    query_embedding = model.encode(query).tolist()

    print(
        "Embedding vaxtı:",
        round(time.perf_counter() - stage_start, 3),
        "saniyə"
    )

    # 2. Semantic Search - ChromaDB
    stage_start = time.perf_counter()

    semantic_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=20
    )

    print(
        "Semantic Search xəbər sayı:",
        len(semantic_results["ids"][0])
    )

    print(
        "ChromaDB vaxtı:",
        round(time.perf_counter() - stage_start, 3),
        "saniyə"
    )

    # 3. Keyword Search
    stage_start = time.perf_counter()

    keyword_results = keyword_search(
        query=query,
        limit=5
    )

    print(
        "Keyword Search xəbər sayı:",
        len(keyword_results)
    )

    print(
        "Keyword Search vaxtı:",
        round(time.perf_counter() - stage_start, 3),
        "saniyə"
    )

    # 4. Nəticələri birləşdirmək
    stage_start = time.perf_counter()

    combined_ids = []
    combined_documents = []
    combined_metadatas = []

    seen_ids = set()

    # Semantic nəticələrini əlavə etmək
    for news_id, document, metadata in zip(
        semantic_results["ids"][0],
        semantic_results["documents"][0],
        semantic_results["metadatas"][0]
    ):

        if news_id not in seen_ids:
            seen_ids.add(news_id)
            combined_ids.append(news_id)
            combined_documents.append(document)
            combined_metadatas.append(metadata)

    # Keyword nəticələrini əlavə etmək
    for item in keyword_results:

        news_id = item["id"]

        if news_id not in seen_ids:
            seen_ids.add(news_id)
            combined_ids.append(news_id)
            combined_documents.append(item["document"])
            combined_metadatas.append(item["metadata"])

    print("Birləşdirilmiş xəbər sayı:", len(combined_ids))

    print(
        "Birləşdirmə vaxtı:",
        round(time.perf_counter() - stage_start, 3),
        "saniyə"
    )

    # 5. Reranker üçün nəticələri hazırlamaq
    combined_results = {
        "ids": [combined_ids],
        "documents": [combined_documents],
        "metadatas": [combined_metadatas]
    }

    # 6. Reranking
    stage_start = time.perf_counter()

    # 5. Reranker üçün nəticələri hazırlamaq
    RERANK_CANDIDATES = 10

    combined_results = {
        "ids": [combined_ids[:RERANK_CANDIDATES]],
        "documents": [combined_documents[:RERANK_CANDIDATES]],
        "metadatas": [combined_metadatas[:RERANK_CANDIDATES]]
    }

    print(
        "Reranker-ə göndərilən xəbər sayı:",
        len(combined_results["ids"][0])
    )

    # 6. Reranking
    stage_start = time.perf_counter()

    ranked_results = rerank_news(
        query=query,
        results=combined_results,
        limit=limit
    )

    print(
        "Reranking vaxtı:",
        round(time.perf_counter() - stage_start, 3),
        "saniyə"
    )
    # 7. Relevance Filtering
    stage_start = time.perf_counter()

    filtered_results = filter_relevant_news(ranked_results)

    print(
        "Filtering-dən sonra xəbər sayı:",
        len(filtered_results)
    )

    print(
        "Relevance Filtering vaxtı:",
        round(time.perf_counter() - stage_start, 3),
        "saniyə"
    )

    # Ümumi vaxt
    print(
        "ÜMUMİ SEARCH NEWS VAXTI:",
        round(time.perf_counter() - total_start, 3),
        "saniyə"
    )

    return filtered_results
