from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS

import os

#Get the Database path
DB_PATH = os.getenv("DB_PATH") or "./data/faiss_db"

#Initialize embedding model
embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001"
    )

def upload_document(file_path):

    """
    Store given document into vector database to be used in rag_tool
    Args :
        file_path : the path of the document to be saved.
    """

    #Initialize splitter
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)

    #Initialize document loader
    loader = PyPDFLoader(file_path)
    document = loader.load()

    #Chunking process
    chunks = splitter.split_documents(document)

    #Store it in vector database
    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(DB_PATH)

def get_retriever():
    vector_store = FAISS.load_local(
        folder_path=DB_PATH,
        embeddings=embeddings,
        allow_dangerous_deserialization=True
    )

    return vector_store.as_retriever(search_type='similarity', search_kwargs = {'k' : 3})

if (__name__ == "__main__"):
    pass