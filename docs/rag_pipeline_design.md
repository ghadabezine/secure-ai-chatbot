# RAG Pipeline Design

## Objective

The goal of the RAG pipeline is to allow the AI chatbot to answer questions using uploaded company documents.

The chatbot will not rely only on the LLM knowledge. It will first search the documents, retrieve the most relevant parts, and then generate an answer using those parts.

## First version

For the MVP, the chatbot will support PDF documents only.

## Pipeline

1. Upload PDF document.
2. Extract text from the PDF.
3. Clean the extracted text.
4. Split the text into small chunks.
5. Convert each chunk into embeddings.
6. Store the embeddings in a vector database.
7. When the user asks a question, search the vector database.
8. Retrieve the most relevant chunks.
9. Send the user question and retrieved chunks to the LLM.
10. Return an answer with sources.

## Tools

PDF extraction: PyMuPDF  
Vector database: ChromaDB  
Embeddings: sentence-transformers/all-MiniLM-L6-v2  
Backend: FastAPI  
LLM: Existing LLM such as OpenAI, Mistral, Llama, or Qwen