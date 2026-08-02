# legal-graphrag Project Overview

This project builds a lightweight legal knowledge graph pipeline. It reads a legal text file, splits it into smaller chunks, sends those chunks to an LLM through Ollama for entity and relationship extraction, stores the extracted graph data in Neo4j, and finally allows querying the graph for relevant context.

## What the project does

1. **Chunk legal text**
   - The chunker reads a text file and splits it into manageable chunks.
   - It tries to keep each chunk close to a target size while preserving sentence boundaries.
   - This step is implemented in [pipeline/chunker.py](pipeline/chunker.py).

2. **Extract entities and relationships**
   - Each text chunk is sent to an LLM prompt designed for legal knowledge extraction.
   - The model is expected to return structured JSON containing entities and relationships.
   - The extractor validates the output and sanitizes malformed data before passing it onward.
   - This step is implemented in [pipeline/extractor.py](pipeline/extractor.py).

3. **Load the graph into Neo4j**
   - The loader connects to a Neo4j database and inserts entities as nodes.
   - Relationships are inserted as typed edges between nodes.
   - The loader can also clear the existing graph before reloading data.
   - This step is implemented in [pipeline/loader.py](pipeline/loader.py).

4. **Query the graph**
   - A query module retrieves relevant graph nodes and neighbors based on a keyword.
   - The retrieved subgraph is used as context for generating answers with an LLM.
   - This step is implemented in [pipeline/query.py](pipeline/query.py).

5. **Run the full pipeline**
   - The orchestration entrypoint calls the chunking, extraction, and loading steps in sequence.
   - It is designed to run from the project root or from the pipeline folder.
   - This step is implemented in [pipeline/run.py](pipeline/run.py).

## Main components

### Configuration
- [config/settings.py](config/settings.py) loads environment variables for Neo4j and Ollama.
- Settings include the Neo4j URI, credentials, Ollama endpoint, and default model name.

### Data flow
- Input text is read from [data/sample_judgment.txt](data/sample_judgment.txt).
- The text is chunked.
- Each chunk is passed to the extractor.
- Extracted graph data is loaded into Neo4j.
- Queries can be issued against the resulting graph.

### Logging
- Logging is handled through [utils/logger.py](utils/logger.py).
- Runtime activity is written to [logs/app.log](logs/app.log) so the pipeline behavior can be reviewed later.

## Technologies used

- Python
- Neo4j graph database
- Ollama for LLM-based extraction and answering
- Requests for HTTP calls
- python-dotenv for environment configuration

## Typical workflow

1. Make sure Neo4j and Ollama are running.
2. Set the required environment variables in the project .env file.
3. Run the pipeline entrypoint.
4. Review the written logs in [logs/app.log](logs/app.log).
5. Use the query module to ask questions based on the loaded graph.

## Notes

This is a prototype-style project focused on demonstrating a simple legal graph extraction workflow. It is useful for experimentation and learning, rather than being a production-grade deployment system.
