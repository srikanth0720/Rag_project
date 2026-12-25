from sentence_transformers import SentenceTransformer

# The model is downloaded automatically the first time the app runs.
_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

def create_embeddings(texts):
    model = get_model()
    return model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
