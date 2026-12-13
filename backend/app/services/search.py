import os, re, csv, io, threading

os.environ.update(
    USE_TF="0", ANONYMIZED_TELEMETRY="False", TOKENIZERS_PARALLELISM="false"
)
from pathlib import Path
from .campus import source
import chromadb, pymupdf, torch
from sentence_transformers import SentenceTransformer
from fastapi import HTTPException
from ..models.db import Document, Metadata, root
from ..security.guards import unsafe

torch.set_num_threads(2)
lock = threading.RLock()
encoder = SentenceTransformer(
    "runtime/encoder"
    if Path("runtime/encoder").exists()
    else "sentence-transformers/all-MiniLM-L6-v2",
    device="cpu",
)
index = chromadb.PersistentClient(path=str(root / "vectors")).get_or_create_collection(
    "campus", metadata={"hnsw:space": "cosine"}, embedding_function=None
)
size = int(os.getenv("CHUNK_SIZE", 700))
overlap = int(os.getenv("CHUNK_OVERLAP", 100))
k = int(os.getenv("TOP_K", 3))
threshold = float(os.getenv("RELEVANCE_THRESHOLD", 0.41))
assert 0 <= overlap < size and k > 0


def clean(text):
    return " ".join(text.split())


def extract(name, data):
    ext = Path(name).suffix.lower()
    if not data or len(data) > 5000000 or ext not in [".pdf", ".txt", ".csv"]:
        raise HTTPException(415, "Choose a PDF, CSV or TXT up to 5 MB.")
    try:
        if ext == ".pdf":
            if not data.startswith(b"%PDF-") or re.search(
                rb"/(JavaScript|JS|Launch|EmbeddedFile|OpenAction)\b", data
            ):
                raise ValueError
            with pymupdf.open(stream=data, filetype="pdf") as pdf:
                if (
                    not pdf.is_pdf
                    or pdf.needs_pass
                    or len(pdf) > 100
                    or pdf.embfile_count()
                ):
                    raise ValueError
                pages = [clean(p.get_text()) for p in pdf]
        else:
            text = data.decode("utf-8-sig")
            if re.search(r"[\x00-\x08]", text):
                raise ValueError
            if ext == ".csv":
                rows = list(csv.reader(io.StringIO(text), strict=True))
                if any(
                    v.lstrip().startswith(("=", "+", "@", "-"))
                    for row in rows
                    for v in row
                ):
                    raise ValueError
                text = " | ".join(" ".join(row) for row in rows)
            pages = [clean(text)]
        validate(name, pages)
        return pages
    except Exception:
        raise HTTPException(
            422,
            "Unreadable, unsafe or oversized content. Use plain public campus information.",
        )


def validate(title, pages):
    text = " ".join(pages)
    if not text.strip() or len(text) > 150000 or unsafe.search(title + " " + text):
        raise HTTPException(422, "Provide safe public text up to 150000 characters.")


def vectors(texts):
    return encoder.encode(texts, normalize_embeddings=True).tolist()


def process(s, d):
    validate(d.title, d.pages)
    d.status = "Processing"
    s.add(d)
    s.commit()
    with lock:
        try:
            parts = [
                (i + 1, p[j : j + size])
                for i, p in enumerate(d.pages)
                for j in range(0, len(p), size - overlap)
                if (j == 0 or j + overlap < len(p)) and p[j:].strip()
            ]
            texts = [t for _, t in parts]
            emb = vectors([d.title + " " + t for t in texts])
            index.delete(where={"document": d.id})
            index.add(
                ids=[f"{d.id}-{i}" for i in range(len(parts))],
                documents=texts,
                embeddings=emb,
                metadatas=[
                    dict(
                        document=d.id,
                        title=d.title,
                        page=p,
                        category=d.category,
                        date=str(d.updated),
                        sample=d.sample,
                    )
                    for p, _ in parts
                ],
            )
            s.query(Metadata).filter_by(document=d.id).update({"chunks": len(parts)})
            d.status = "Ready"
        except Exception:
            d.status = "Failed"
            raise
        finally:
            s.commit()


from functools import lru_cache

@lru_cache(maxsize=1)
def examples():
    with open("knowledge_base/synthetic/campus.csv") as file:
        return [dict(id=-i, title=row["title"], pages=[row["body"]],
                     category=row["category"], sample=True)
                for i, row in enumerate(csv.DictReader(file), 1)]

@lru_cache(maxsize=1)
def example_index():
    # A separate in-memory collection keeps fictional evidence out of ITM searches.
    collection = chromadb.EphemeralClient().get_or_create_collection(
        "fictional_campus", metadata={"hnsw:space": "cosine"}, embedding_function=None)
    docs = examples()
    collection.upsert(
        ids=[str(d["id"]) for d in docs],
        embeddings=vectors([d["title"]+" "+d["pages"][0] for d in docs]),
        documents=[d["pages"][0] for d in docs],
        metadatas=[dict(document=d["id"],title=d["title"],page=1,
                        category=d["category"],date="Synthetic",sample=True) for d in docs])
    return collection

def retrieve(query, intent=None, *, demo=False):
    with lock:
        collection = example_index() if demo else index
        if not collection.count():
            return []
        emb = vectors([query])
        matches = {}
        for where in [{"category": intent}, None] if intent else [None]:
            r = collection.query(
                query_embeddings=emb, n_results=min(k, collection.count()), where=where
            )
            for key, m, t, dist in zip(
                r["ids"][0], r["metadatas"][0], r["documents"][0], r["distances"][0]
            ):
                if 1 - dist >= threshold:
                    matches[key] = dict(
                        **m, **source(m["title"], t), text=t, score=round(1 - dist, 4)
                    )
        ranked = sorted(
            matches.values(),
            key=lambda a: a["score"] + 0.045 * (a["category"] == intent),
            reverse=True,
        )
        return [m for m in ranked if m["score"] >= ranked[0]["score"] - 0.12][:k]
