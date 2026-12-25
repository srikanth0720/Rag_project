def split_text(text, chunk_size=700, overlap=100):
    """Split text into readable pieces with a small overlap."""
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end]).strip()

        if chunk:
            chunks.append(chunk)

        start = end - overlap

    return chunks
