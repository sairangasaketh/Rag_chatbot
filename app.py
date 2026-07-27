import os
import gradio as gr
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

vector_store = None
retriever = None
llm = None
prompt = None


def ensure_api_key() -> bool:
    """Ensure one of the supported Gemini API key env vars is available."""
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        return False

    # Standardize on GOOGLE_API_KEY because most libraries check it first.
    os.environ["GOOGLE_API_KEY"] = api_key
    return True

def process_file(file):
    global vector_store, retriever, llm, prompt
    if file is None:
        return "Please upload a valid PDF file."

    if not ensure_api_key():
        return "Missing API key. Set GOOGLE_API_KEY (or GEMINI_API_KEY) in .env for local runs, or in your hosting platform secrets."

    # 1. Load document
    loader = PyPDFLoader(file.name)
    docs = loader.load()

    # 2. Split document into chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)

    # 3. Create Vector Store with Embeddings
    embedding_model = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")
    embeddings = GoogleGenerativeAIEmbeddings(model=embedding_model)
    vector_store = Chroma.from_documents(documents=splits, embedding=embeddings)

    # 4. Setup Retriever and LLM
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    llm_model = os.getenv("LLM_MODEL", "gemini-2.5-flash")
    llm = ChatGoogleGenerativeAI(model=llm_model, temperature=0.3)

    system_prompt = (
        "You are an assistant for question-answering tasks. "
        "Use the following pieces of retrieved context to answer "
        "the question. If you don't know the answer, say that you "
        "don't know. Keep the answer concise.\n\n"
        "{context}"
    )
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("human", "{input}"),
        ]
    )

    return f"Successfully processed '{os.path.basename(file.name)}'! You can now ask questions."

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def respond(message, history):
    global retriever, llm, prompt
    if not ensure_api_key():
        return "Missing API key. Set GOOGLE_API_KEY (or GEMINI_API_KEY) in .env for local runs, or in your hosting platform secrets."

    if retriever is None:
        return "Please upload and process a PDF document first!"
    
    # RAG pipeline execution via LCEL
    retrieved_docs = retriever.invoke(message)
    context_text = format_docs(retrieved_docs)
    
    chain = prompt | llm
    response = chain.invoke({"context": context_text, "input": message})
    return response.content

# Build Gradio Interface
with gr.Blocks(title="Document RAG Chatbot") as demo:
    gr.Markdown("# 📄 Document Q&A Chatbot (RAG)")
    
    with gr.Row():
        file_input = gr.File(label="Upload PDF", file_types=[".pdf"])
        status_output = gr.Textbox(label="Status", interactive=False)
    
    upload_button = gr.Button("Process Document")
    upload_button.click(fn=process_file, inputs=file_input, outputs=status_output)

    gr.ChatInterface(fn=respond, title="Ask questions about your PDF")

if __name__ == "__main__":
    server_port = int(os.getenv("PORT", "7860"))
    # Use localhost for local development; switch to 0.0.0.0 on hosted platforms.
    default_server_name = "0.0.0.0" if os.getenv("PORT") else "127.0.0.1"
    server_name = os.getenv("SERVER_NAME", default_server_name)
    share_link = os.getenv("GRADIO_SHARE", "false").lower() in {"1", "true", "yes"}
    demo.launch(server_name=server_name, server_port=server_port, share=share_link)