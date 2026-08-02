from pathlib import Path

from utils.logger import get_logger

logger = get_logger("pipeline.chunker")


def chunk_text(filepath, chunk_size=800):
    """Split a text file into chunks of roughly chunk_size characters,
    breaking on sentence boundaries where possible."""
    path = Path(filepath)
    with path.open("r", encoding="utf-8") as f:
        text = f.read()

    sentences = text.replace("\n", " ").split(". ")
    chunks = []
    current = ""

    for sentence in sentences:
        if len(current) + len(sentence) < chunk_size:
            current += sentence + ". "
        else:
            chunks.append(current.strip())
            current = sentence + ". "
    if current:
        chunks.append(current.strip())

    logger.info("Chunked %s into %s chunks", filepath, len(chunks))
    return chunks


if __name__ == "__main__":
    chunks = chunk_text("data/sample_judgment.txt")
    for i, c in enumerate(chunks):
        logger.info("Chunk %s: %s", i, c)