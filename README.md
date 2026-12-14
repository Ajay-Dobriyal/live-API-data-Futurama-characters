<div align="center">
  <h1>Futurama Live Data RAG</h1>
  <p><strong>Turn a live character feed into a searchable, question-answering knowledge base.</strong></p>
  <p>
    <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white">
    <img alt="Kafka" src="https://img.shields.io/badge/Apache%20Kafka-231F20?style=for-the-badge&logo=apachekafka&logoColor=white">
    <img alt="FAISS" src="https://img.shields.io/badge/FAISS-2563EB?style=for-the-badge">
    <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white">
  </p>
</div>

---

## Overview

The producer fetches Futurama character data from a public API and publishes it to Kafka. The consumer embeds incoming text and stores the vectors in FAISS. A Streamlit app retrieves relevant context and sends questions to a local Ollama model.

## Data pipeline

```text
Futurama API  ->  Producer  ->  Kafka  ->  Consumer and embeddings  ->  FAISS  ->  RAG assistant
```

## Prerequisites

- Python 3.10+
- Docker with Docker Compose
- Ollama with the `mistral` model available locally
- Enough disk space for the embedding and language models

## Run locally

Install Python dependencies and start Kafka:

```bash
python -m pip install -r requirements.txt
docker compose -f docker/docker-compose.yaml up -d
```

Run the producer and consumer in separate terminals:

```bash
python producer/producer.py
```

```bash
python consumer/consumer.py
```

After the consumer has populated the local index, start the assistant:

```bash
streamlit run app.py
```

The Ollama executable path is currently configured in `rag/rag_search.py`; update it for your machine before asking questions. The producer and consumer run continuously; stop them with `Ctrl+C`.

## Repository map

| Path | Role |
| --- | --- |
| `producer/` | Fetches character data and publishes messages |
| `consumer/` | Embeds messages and persists the FAISS index |
| `rag/` | Retrieval, index, and text store |
| `query/` | Command-line question-answering entry point |
| `docker/` | Kafka and ZooKeeper services |



