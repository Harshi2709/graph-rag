from neo4j import GraphDatabase

from config.settings import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
from utils.logger import get_logger

logger = get_logger("pipeline.loader")


driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(NEO4J_USER, NEO4J_PASSWORD),
)


def load_graph(graph_data):
    """graph_data = {"entities": [...], "relationships": [...]}"""
    logger.info("Loading %s entities and %s relationships", len(graph_data.get("entities", [])), len(graph_data.get("relationships", [])))
    with driver.session() as session:
        for entity in graph_data.get("entities", []):
            session.run(
                """
                MERGE (n:Entity {name: $name})
                SET n.type = $type
                """,
                name=entity["name"], type=entity.get("type", "Unknown")
            )

        for rel in graph_data.get("relationships", []):
            session.run(
                """
                MATCH (a:Entity {name: $source})
                MATCH (b:Entity {name: $target})
                MERGE (a)-[r:RELATION {type: $relation}]->(b)
                """,
                source=rel["source"], target=rel["target"], relation=rel["relation"]
            )


def clear_graph():
    """Wipe the graph — useful while testing"""
    logger.info("Clearing Neo4j graph")
    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")


if __name__ == "__main__":
    from pipeline.chunker import chunk_text
    from pipeline.extractor import extract_graph

    clear_graph()
    chunks = chunk_text("data/sample_judgment.txt")
    for chunk in chunks:
        graph_data = extract_graph(chunk)
        load_graph(graph_data)
        logger.info("Loaded %s entities and %s relationships", len(graph_data.get("entities", [])), len(graph_data.get("relationships", [])))

    driver.close()