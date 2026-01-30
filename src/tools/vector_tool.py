from pathlib import Path
import numpy as np
import faiss
import re
import time

DOCS_DIR = Path("docs")
INDEX_PATH = Path("data/faiss.index")
META_PATH = Path("data/faiss_meta.npy")

DIM = 256  # vector size

def _tokenize(text: str):
    # simple tokenizer: letters+numbers
    return re.findall(r"[a-zA-Z0-9]+", text.lower())

def _hash_embedding(text: str, dim: int = DIM) -> np.ndarray:
    """
    Local embedding (no API needed):
    hashed bag-of-words into fixed-size vector, then L2-normalized.
    Architecture is identical to 'real embeddings' systems.
    """
    vec = np.zeros(dim, dtype=np.float32)
    for tok in _tokenize(text):
        vec[hash(tok) % dim] += 1.0
    norm = np.linalg.norm(vec) + 1e-8
    return vec / norm

def _chunk_text(text: str, chunk_words: int = 180, overlap_words: int = 40):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i:i + chunk_words]
        chunks.append(" ".join(chunk))
        i += max(1, chunk_words - overlap_words)
    return chunks

def build_index():
    docs = []
    for fp in DOCS_DIR.glob("*.md"):
        text = fp.read_text(encoding="utf-8")
        for chunk in _chunk_text(text):
            docs.append({"doc_id": fp.name, "text": chunk})

    if not docs:
        raise RuntimeError("No .md docs found in /docs. Add docs/*.md first.")

    vectors = np.stack([_hash_embedding(d["text"]) for d in docs]).astype(np.float32)
    vectors = np.ascontiguousarray(vectors, dtype=np.float32)

    # inner product works like cosine similarity if vectors are normalized
    index = faiss.IndexFlatIP(DIM)
    index.add(vectors)

    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX_PATH))
    np.save(META_PATH, np.array(docs, dtype=object), allow_pickle=True)

def search(query: str, top_k: int = 4):
    """
    Returns (results, latency_s), where results is list of:
    {doc_id, score, text}
    """
    t0 = time.time()

    if not INDEX_PATH.exists() or not META_PATH.exists():
        build_index()

    index = faiss.read_index(str(INDEX_PATH))
    meta = np.load(META_PATH, allow_pickle=True)

    qv = _hash_embedding(query).reshape(1, -1).astype(np.float32)
    # FAISS expects contiguous arrays sometimes (Windows can be picky)
    qv = np.ascontiguousarray(qv, dtype=np.float32)
    scores, ids = index.search(qv, top_k)

    results = []
    for score, idx in zip(scores[0], ids[0]):
        if idx == -1:
            continue
        item = meta[idx].item() if hasattr(meta[idx], "item") else meta[idx]
        results.append({
            "doc_id": item["doc_id"],
            "score": max(float(score),0.001),
            "text": item["text"]
        })

    return results, (time.time() - t0)
