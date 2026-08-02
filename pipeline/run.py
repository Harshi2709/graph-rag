import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from pipeline.chunker import chunk_text
from pipeline.extractor import extract_graph
from pipeline.loader import clear_graph, load_graph
from utils.logger import get_logger

logger = get_logger("pipeline.run")


def run_pipeline(file_path: str | None = None) -> None:
    root_dir = Path(__file__).resolve().parents[1]
    path = Path(file_path or "data/sample_judgment.txt")
    if not path.is_absolute():
        path = root_dir / path

    logger.info("Starting pipeline with input file: %s", path)
    clear_graph()
    chunks = chunk_text(str(path))
    for chunk in chunks:
        graph_data = extract_graph(chunk)
        load_graph(graph_data)
        logger.info("Loaded %s entities and %s relationships", len(graph_data.get("entities", [])), len(graph_data.get("relationships", [])))

    logger.info("Pipeline completed successfully")


if __name__ == "__main__":
    run_pipeline()
