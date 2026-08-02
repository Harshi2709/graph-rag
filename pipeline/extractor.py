import json
import re

import requests

from config.settings import OLLAMA_URL, DEFAULT_MODEL
from utils.logger import get_logger

logger = get_logger("pipeline.extractor")

EXTRACTION_PROMPT = """You are an expert legal knowledge graph extraction system.
Your task is to extract a knowledge graph from a legal document.
Follow these rules VERY CAREFULLY.

------------------------------------------------------------
ENTITY RULES
------------------------------------------------------------

Extract only meaningful legal entities.

Allowed entity types:

- Case
- Article
- Amendment
- Doctrine
- Court
- Constitution

Use the FULL OFFICIAL NAME whenever possible.

Examples:

GOOD:
    Justice K.S. Puttaswamy v. Union of India

BAD:
    Puttaswamy

GOOD:
    A.K. Gopalan v. State of Madras

BAD:
    Gopalan

GOOD:
    Kesavananda Bharati v. State of Kerala

BAD:
    Kesavananda matter

------------------------------------------------------------
ALIAS RESOLUTION
------------------------------------------------------------

If multiple names refer to the SAME case,
ALWAYS use the first full official case name.

Example:

Justice K.S. Puttaswamy v. Union of India

Later mentions:

Puttaswamy
the Puttaswamy judgment
the nine-judge bench

ALL should become

Justice K.S. Puttaswamy v. Union of India

Similarly,

Kesavananda matter

becomes

Kesavananda Bharati v. State of Kerala

Do NOT create duplicate entities.

------------------------------------------------------------
RELATIONSHIP RULES
------------------------------------------------------------

Extract relationships ONLY when they are explicitly supported by the text.

Allowed relations:

CITES
INTERPRETS
OVERRULES
ESTABLISHES
EXPANDS

Relationship direction must always be

SOURCE -----> TARGET

Examples:

"Puttaswamy cited Maneka Gandhi"

↓

{{
"source":"Justice K.S. Puttaswamy v. Union of India",
"relation":"CITES",
"target":"Maneka Gandhi v. Union of India"
}}

------------------------------------------------------------
IMPORTANT
------------------------------------------------------------

Prioritize CASE → CASE relationships.

Only then extract

Case → Article

Case → Doctrine

Amendment → Article

Do NOT invent relationships.

Do NOT infer facts not written.

Do NOT output duplicate entities.

Do NOT output duplicate relationships.

Return ONLY valid JSON.

Format:

{{
    "entities":[
        {{
            "name":"...",
            "type":"..."
        }}
    ],
    "relationships":[
        {{
            "source":"...",
            "relation":"...",
            "target":"..."
        }}
    ]
}}

Text:

{chunk}
"""

VALID_RELATIONS = {"CITES", "INTERPRETS", "OVERRULES", "ESTABLISHES", "EXPANDS"}


def _sanitize(data):
    """Drop malformed entities/relationships instead of letting them reach Neo4j."""
    clean_entities = []
    for e in data.get("entities", []):
        name = e.get("name")
        if isinstance(name, str) and name.strip():
            clean_entities.append({"name": name.strip(), "type": e.get("type") or "Unknown"})
        else:
            logger.warning("Dropping entity with missing/invalid name: %s", e)

    clean_relationships = []
    for r in data.get("relationships", []):
        source, relation, target = r.get("source"), r.get("relation"), r.get("target")
        if not (isinstance(source, str) and source.strip()
                and isinstance(target, str) and target.strip()
                and isinstance(relation, str) and relation.strip()):
            logger.warning("Dropping relationship with missing field: %s", r)
            continue
        relation = relation.strip().upper()
        if relation not in VALID_RELATIONS:
            logger.warning("Dropping relationship with unrecognized type '%s': %s", relation, r)
            continue
        clean_relationships.append({"source": source.strip(), "relation": relation, "target": target.strip()})

    return {"entities": clean_entities, "relationships": clean_relationships}


def extract_graph(chunk, model=None):
    prompt = EXTRACTION_PROMPT.format(chunk=chunk)
    model = model or DEFAULT_MODEL

    logger.info("Sending extraction request for chunk of length %s", len(chunk))
    response = requests.post(OLLAMA_URL, json={
        "model": model,
        "prompt": prompt,
        "stream": False
    })
    data = response.json()
    raw_output = data["response"]
    logger.info("========== RAW MODEL OUTPUT ==========")
    logger.info(raw_output)
    logger.info("======================================")

    logger.info("Prompt tokens: %s", data.get("prompt_eval_count"))
    logger.info("Completion tokens: %s", data.get("eval_count"))
    logger.info("Total tokens: %s", data.get("prompt_eval_count", 0) + data.get("eval_count", 0))
    match = re.search(r"\{.*\}", raw_output, re.DOTALL)
    if not match:
        logger.error("Could not find JSON in model output: %s", raw_output)
        return {"entities": [], "relationships": []}

    try:
        parsed = json.loads(match.group())
    except json.JSONDecodeError:
        logger.error("Failed to parse JSON: %s", match.group())
        return {"entities": [], "relationships": []}

    return _sanitize(parsed)


if __name__ == "__main__":
    from pipeline.chunker import chunk_text

    chunks = chunk_text("data/sample_judgment.txt")
    for chunk in chunks:
        result = extract_graph(chunk)
        logger.info("Extraction result: %s", json.dumps(result, indent=2))