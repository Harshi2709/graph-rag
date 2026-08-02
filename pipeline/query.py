import requests
from neo4j import GraphDatabase

from config.settings import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, OLLAMA_URL, DEFAULT_MODEL
from utils.logger import get_logger

logger = get_logger("pipeline.query")


driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(NEO4J_USER, NEO4J_PASSWORD),
)


def get_relevant_subgraph(keyword, limit=15):
    """Naive retrieval: find nodes matching a keyword, plus their neighbors"""
    with driver.session() as session:
        result = session.run(
            """
            MATCH (n:Entity)
            WHERE toLower(n.name) CONTAINS toLower($keyword)
            OPTIONAL MATCH (n)-[r]-(neighbor)
            RETURN n.name AS node, type(r) AS rel_type, r.type AS relation,
                   neighbor.name AS neighbor
            LIMIT $limit
            """,
            keyword=keyword, limit=limit
        )
        return [record.data() for record in result]


def format_context(rows):
    lines = []
    for row in rows:
        if row["neighbor"]:
            lines.append(f"{row['node']} --[{row['relation']}]--> {row['neighbor']}")
    return "\n".join(lines) if lines else "No relevant graph data found."


def answer_question(question, keyword, model=None):
    model = model or DEFAULT_MODEL
    logger.info("Querying graph for keyword %s", keyword)
    rows = get_relevant_subgraph(keyword)
    context = format_context(rows)

    prompt = f"""Answer the question using ONLY the graph relationships below.

Graph relationships:
{context}

Question: {question}

Answer:"""

    response = requests.post(OLLAMA_URL, json={
        "model": model,
        "prompt": prompt,
        "stream": False
    })
    answer = response.json()["response"]
    logger.info("Answer generated for question: %s", question)
    return answer


if __name__ == "__main__":
    question = "Who established the doctrine?"
    answer = answer_question(question, keyword="doctrine")
    logger.info("Final answer: %s", answer)
    driver.close()