"""
CLI entry point for Athene pipeline.
"""
import argparse
import logging
from pathlib import Path
from athene.config import Config
from athene.logging_config import setup_logging
from athene.pipeline import process_document
from athene.models.agents import baseagent
from athene.models.static import search_prompt

# Gradio UI imports
import gradio as gr
if Config.RAGCTIVATED:
    from athene.stages.rag import vector_search, get_client, get_embedding_function


def run_ocr_ui(file, folder):
    print("OCR UI called", file, folder)
    input_paths = folder if folder else file
    results = []

    for input_path in input_paths:
        input_path = Path(input_path)

        if input_path.is_file() and input_path.suffix.lower() == ".pdf":
            doc = process_document(input_path)
            results.append(f"Processed: {doc.source_path} -> {doc.status}")
        else:
            results.append(f"Input path not found or no valid PDF files: {input_path}")
    return "\n".join(results)

def rag_search_ui(query):
    global rag_client, rag_embedding_func
    print("RAG Search UI called", query)
    vector_results = vector_search(query, 5, client=rag_client, get_embedding_function=rag_embedding_func)
    print("Vector Results:", vector_results)
    if not Config.AICTIVATED:
       return vector_results
    prompt = search_prompt.format(user_input=query,results=vector_results)
    return baseagent.query(prompt)

def source_lookup_ui(source_id):
    dir = Config.PROJECT_ROOT / "verarbeitung" / "knowledge"
    try:
        with open(dir / f"{source_id}.md", "r") as f:
            return f.read()
    except FileNotFoundError:
        return f"# File {dir}/{source_id}.md not found."

def launch_gradio(client=None, embedding_func=None):
    global rag_client, rag_embedding_func
    rag_client = client
    rag_embedding_func = embedding_func
    with gr.Blocks() as demo:
        with gr.Tab("OCR"):
            with gr.Row():
                with gr.Column():
                    file = gr.File(label="Select PDF File", file_count="multiple", file_types=[".pdf"])
                with gr.Column():
                    folder = gr.File(label="Select Folder", file_count="directory", file_types=[".pdf"])
            ocr_btn = gr.Button("Run OCR")
            ocr_output = gr.Markdown(label="Output")
            ocr_btn.click(fn=run_ocr_ui, inputs=[file,folder], outputs=ocr_output)
        with gr.Tab("RAG"):
            rag_query = gr.Textbox(label="Search Query")
            rag_btn = gr.Button("Search")
            rag_output = gr.Markdown(label="Result")
            rag_btn.click(fn=rag_search_ui, inputs=rag_query, outputs=rag_output)
        with gr.Tab("SOURCE"):
            source_id = gr.Textbox(label="Source ID")
            source_btn = gr.Button("Get Source")
            source_output = gr.Markdown(label="Result")
            source_btn.click(fn=source_lookup_ui, inputs=source_id, outputs=source_output)
    demo.launch()

def main():
    parser = argparse.ArgumentParser(description="Athene Document OCR Pipeline")
    parser.add_argument("input", type=str, nargs="?", help="Path to input file or directory")
    args = parser.parse_args()
    setup_logging(Config.LOG_LEVEL)
    Config.validate()
    if args.input:
        input_path = Path(args.input)
        print(f"Processing input: {input_path}")
        if input_path.is_file() and input_path.suffix.lower() == ".pdf":
            doc = process_document(input_path)
            print(f"Processed: {doc.source_path} -> {doc.status}")
        elif input_path.is_dir():
            for file in input_path.iterdir():
                if file.is_file() and file.suffix.lower() == ".pdf":
                    doc = process_document(file)
                    print(f"Processed: {doc.source_path} -> {doc.status}")
        else:
            logging.error(f"Input path not found or no valid PDF files: {input_path}")
    else:
        client = None
        embedding_func = None
        if Config.RAGCTIVATED:
            print("Launching Gradio UI with RAG functionality...")
            client = get_client()
            embedding_func = get_embedding_function()
        launch_gradio(client, embedding_func)

if __name__ == "__main__":
    main()
