
import json
import faiss
from pathlib import Path

from config import INDEXES_DIR, CHUNKS_DIR, EMBEDDING_DIMENSION
from modules.embeddings import embed_texts


def _safe_stem(filename):
    return Path(filename).name


def _paths(filename):
    stem = _safe_stem(filename)
    return (
        INDEXES_DIR / f"{stem}.faiss",
        CHUNKS_DIR / f"{stem}.json"
    )


def save_document_index(client, filename, chunks):
    vectors = embed_texts(
        client, chunks, "RETRIEVAL_DOCUMENT"
    )

    index = faiss.IndexFlatIP(EMBEDDING_DIMENSION)
    index.add(vectors)

    index_path, _ = _paths(filename)
    faiss.write_index(index, str(index_path))


def search_documents(client, question, document_names, top_k=3):
    query_vector = embed_texts(
        client, [question], "RETRIEVAL_QUERY"
    )

    results = []

    for filename in document_names:
        index_path, chunks_path = _paths(filename)

        if not index_path.exists() or not chunks_path.exists():
            continue

        index = faiss.read_index(str(index_path))

        payload = json.loads(
            chunks_path.read_text(encoding="utf-8")
        )

        chunks = payload.get("chunks", [])

        if not chunks or index.ntotal == 0:
            continue

        count = min(top_k, index.ntotal)

        scores, indices = index.search(query_vector, count)

        for score, idx in zip(scores[0], indices[0]):

            if idx < 0 or idx >= len(chunks):
                continue

            raw_text = chunks[int(idx)]

            page = None
            passage = raw_text

            # Extract PDF page number from chunk metadata
            if raw_text.startswith("[Page:"):
                header, separator, body = raw_text.partition("\n")

                if separator:
                    page_value = header.replace(
                        "[Page:", ""
                    ).replace("]", "").strip()

                    if page_value.isdigit():
                        page = int(page_value)

                    passage = body.strip()

            results.append({
                "document": filename,
                "page": page,
                "text": passage,
                "score": float(score)
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:max(top_k, top_k * len(document_names))]


def delete_document_index(filename):
    index_path, chunks_path = _paths(filename)

    index_path.unlink(missing_ok=True)
