# --- Remark ---
This is a group project from the course Concepts and Models of Knowledge Engineering at the University of Vienna.
I, Enis Settouf, was one of five contributors to this project.



# CMKE Group 9 Project Implementation
# Smart Bicycle City Vienna – QA Application

This project is a Question Answering (QA) application for Vienna's bicycle infrastructure, built using a Retrieval-Augmented Generation (RAG) architecture. It leverages four main Docker containers: **frontend**, **backend**, **ollama**, and **chroma**. The system enables users to ask questions via a web-based chatbot, which retrieves and generates answers using semantic search and large language models.

A detailed report explaining our design process is in `CMKE_Technical_Report.pdf`.

---

## How to Run the Application

### Prerequisites

- [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/) installed

### 1. Clone / Import the Repository

```sh
cd cmke-ws2025-group9
```

### 2. Build and Start All Containers

```sh
docker compose up --build
```

This will start all four containers: frontend, backend, ollama, and chroma. This process will probably take 20+ minutes due to 1. installing large libraries, 2. pulling the ollama model and 3. due to calculating the vector embedding representations and storing them in the chromadb.

### 3. Access the Chatbot

Open your browser and go to:  
[http://localhost:7860](http://localhost:7860)

---

## Data Processing & Storage

### 1. Data Structuring

The `data_structuring_readable` folder contains a Dockerfile for processing raw data into a machine-readable format. This step has been executed on the example data contained in backend/data.

To run the data structuring step:

```sh
docker compose run --rm data-processor
```

Processed files will be available in `/backend/data`.

### 2. Storing Data in ChromaDB

The `storeData.py` script Connects to the ChromaDB container, loads and splits documents using LangChain’s unstructured loader and embeds and stores them in the vector database. It is executed when running the main `compose.yaml` 

---

## Additional Notes

- The backend FastAPI endpoint is available at [http://localhost:8001/chat](http://localhost:8001/chat).
- The Ollama LLM uses the `llama3` model and the `nomic-embed-text` embedding model.
- The application supports a variety of data formats: .pdf, .json, .txt, .csv & png. Although we did not use .png files for production, but they can be stored as embeddings and should be used for answer generation.

---

## Architecture Overview

![Architecture Diagram](diagrams/architecture_diagram.png)

- **Frontend**: Web-based Gradio chatbot interface for user interaction.
- **Backend**: FastAPI server handling retrieval and answer generation logic.
- **Ollama LLM**: Provides language model inference and embeddings.
- **Chroma Vector Store**: Stores vectorized document chunks for semantic search.

---

## Data Pipeline

![Data Pipeline](diagrams/rag_data_pipeline.png)

1. **Raw Data Processing**: The `data_structuring_readable` container processes initial input data, making it machine-readable for Ollama. Processed files are stored in `/backend/data`.
2. **Data Storage**: The `storeData.py` module loads these files, splits them into chunks, and stores them in ChromaDB using Ollama's embedding model.

---

## Retrieval & Generation Flow

![Retrieval Generation](diagrams/rag_retrieval_generation.png)

- User submits a question via the frontend.
- Backend retrieves relevant document chunks from ChromaDB.
- The context and question are sent to the LLM (Ollama) for answer generation.
- The answer is returned to the user.

---

## Licence

By default this project has the [MIT Licence](./LICENCE).