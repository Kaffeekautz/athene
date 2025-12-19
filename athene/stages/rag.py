"""
RAG Ingest Stage
"""
from athene.models.document import Document
from athene.config import Config
import uuid
from datetime import datetime
import os
import re
if Config.RAGCTIVATED:
    import chromadb
    from chromadb.utils import embedding_functions

CHROMA_DATA_PATH = "db/"
EMBED_MODEL = "all-MiniLM-L6-v2"
COLLECTION_NAME = "knowledge"

def generate_unique_id():
    # Generate a random UUID (Universally unique identifier)
    unique_id = str(uuid.uuid4())
    return unique_id

def save_input_as_file(unique_id, input_text):
    dir = Config.PROJECT_ROOT / "verarbeitung" / "knowledge"
    if not os.path.exists(dir):
        os.makedirs(dir)
    filepath = dir / f"{unique_id}.md"
    with open(filepath, 'w', encoding='utf-8') as file:
        current_time = datetime.now()
        file.write(f"{current_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        file.write(input_text)
    return str(filepath)

def get_or_create_collection(client,embedding_func):
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_func,
        metadata={"hnsw:space": "cosine"},
    )
    return collection

def get_client():
    return chromadb.PersistentClient(path=CHROMA_DATA_PATH)

def get_embedding_function():
    return embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBED_MODEL
    )

def vector_search(input, amount,client=None,get_embedding_function=None):
    if client is None:
        client = get_client()
    if get_embedding_function is None:
        get_embedding_function = get_embedding_function()
    collection = get_or_create_collection(client,get_embedding_function)
    query_results = collection.query(
        query_texts=[input],
        n_results=amount,
    )
    organized_results = []
    for i in range(len(query_results['ids'][0])):
        element = {
            'id': query_results['ids'][0][i],
            'document': query_results['documents'][0][i],
            'date': query_results['metadatas'][0][i]['date'],
            'time': query_results['metadatas'][0][i]['time'],
            'timestamp': query_results['metadatas'][0][i]['timestamp'],
            'filepath': query_results['metadatas'][0][i]['filepath'],
            'distance': query_results['distances'][0][i]
        }
        organized_results.append(element)
    markdown_output = ""
    for element in organized_results:
        markdown_output += f"### ID: {element['id']} - Distance: {element['distance']}\n"
        markdown_output += f"**Document:** {element['document']}\n\n"
        markdown_output += f"**Date:** {element['date']} **Time:** {element['time']}  \n"
        markdown_output += f"[Go to source]({element['filepath']})\n\n\n\n"
    return markdown_output

def chunk_text(text, chunk_length=1000, overlap=100):
    """
    Intelligently chunk text while preserving semantic boundaries (sentences/paragraphs).
    
    Args:
        text: The text to chunk
        chunk_length: Target chunk length in words (approximate)
        overlap: Number of words to overlap between chunks
    """

    
    # Split text into sentences while preserving the original text
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if not sentences:
        return [text]
    
    chunks = []
    current_chunk = []
    current_word_count = 0
    
    for sentence in sentences:
        sentence_word_count = len(sentence.split())
        
        # If adding this sentence would exceed chunk_length, start a new chunk
        if current_word_count + sentence_word_count > chunk_length and current_chunk:
            chunk_text_str = " ".join(current_chunk)
            chunks.append(chunk_text_str)
            
            # Add overlap: include the last sentence(s) from previous chunk
            overlap_words = 0
            overlap_sentences = []
            for s in reversed(current_chunk):
                s_words = len(s.split())
                if overlap_words + s_words <= overlap:
                    overlap_sentences.insert(0, s)
                    overlap_words += s_words
                else:
                    break
            
            current_chunk = overlap_sentences
            current_word_count = overlap_words
        
        current_chunk.append(sentence)
        current_word_count += sentence_word_count
    
    # Add the last chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    
    return chunks if chunks else [text]

def run(doc: Document) -> Document:
    if Config.RAGCTIVATED:
        print("RAG Ingest called")
        text = doc.ocr_text
        texts = chunk_text(text, chunk_length=1000, overlap=100)
        print(f"Text chunked into {len(texts)} parts for ingestion.")
        print(texts)
        client = get_client()
        embedding_func = get_embedding_function()

        try:
            for text_ in texts:
                id = generate_unique_id()
                filepath = save_input_as_file(id, text_)
                print("savedfilepath:", filepath)
                timestamp = datetime.now().timestamp()
                time = datetime.now().strftime('%H:%M:%S')
                date = datetime.now().strftime('%Y-%m-%d')
                collection = get_or_create_collection(client,embedding_func)
                metadata = {
                    'filepath': filepath,
                    'timestamp': timestamp,
                    'time': time,
                    'date': date
                }
                collection.add(
                    documents=[text_],
                    ids=[id],
                    metadatas=[metadata]
                )
        except Exception as e:
            print(f"Failed because of {e}")
            doc.status = "failed"
            doc.error = f"RAG Ingest failed: {e}"
    return doc
    