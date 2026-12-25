import faiss
import numpy as np
from sqlalchemy import func, select
from models import Chunk, Document
from services.embeddings import create_embeddings

# Chunks and vectors live in the database. This cache only holds a ready-made
# FAISS index per user so searches stay fast. It is rebuilt from the database.
_cache = {}  # user_id -> (faiss index, list of (text, source filename))


def save_chunks(db, user_id, document, chunks):
    """Embed the chunks and store them in the database (caller commits)."""
    vectors = create_embeddings(chunks).astype("float32")
    for position, (text, vector) in enumerate(zip(chunks, vectors)):
        db.add(Chunk(
            document_id=document.id,
            user_id=user_id,
            position=position,
            text=text,
            embedding=vector.tobytes(),
        ))
    _cache.pop(user_id, None)


def forget_user_index(user_id):
    _cache.pop(user_id, None)


def _load_index(db, user_id):
    if user_id in _cache:
        return _cache[user_id]

    rows = db.execute(
        select(Chunk.text, Chunk.embedding, Document.filename)
        .join(Document, Document.id == Chunk.document_id)
        .where(Chunk.user_id == user_id)
        .order_by(Chunk.id)
    ).all()
    if not rows:
        return None

    vectors = np.stack([np.frombuffer(row.embedding, dtype="float32") for row in rows])
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    _cache[user_id] = (index, [(row.text, row.filename) for row in rows])
    return _cache[user_id]

def search_chunks(db, user_id, question, limit=4):
    loaded = _load_index(db, user_id)
    if loaded is None:
        return []

    index, items = loaded
    query_vector = create_embeddings([question]).astype("float32")
    scores, positions = index.search(query_vector, min(limit, len(items)))

    results = []
    for score, position in zip(scores[0], positions[0]):
        if position >= 0:
            text, source = items[position]
            results.append({"text": text, "source": source, "score": float(score)})
    return results


def get_document_count(db, user_id):
    return db.scalar(select(func.count(Chunk.id)).where(Chunk.user_id == user_id)) or 0


def get_document_names(db, user_id):
    names = db.scalars(select(Document.filename).where(Document.user_id == user_id)).all()
    return sorted(set(names))
