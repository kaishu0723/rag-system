from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyPDFLoader, CSVLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()

class RAG:
    def __init__(self) -> None:
        self.embeddings=GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
        self.model=ChatGoogleGenerativeAI(model='gemini-2.5-flash')
        self.vectordb=Chroma(
            persist_directory='./data/vectordb',
            embedding_function=self.embeddings
        )
        self.chat_history=[]
        self.history_limit=3
    
    def create_vectordb(self):
        documents=[]
        text_loader=DirectoryLoader(
            './data/source/',
            glob='**/*.txt',
            loader_cls=TextLoader,
            loader_kwargs={'encoding':'utf-8'}
        )
        documents.extend(text_loader.load())
        pdf_loader=DirectoryLoader(
            './data/source/',
            glob='**/*.pdf',
            loader_cls=PyPDFLoader
        )
        documents.extend(pdf_loader.load())
        csv_loader=DirectoryLoader(
            './data/source/',
            glob='**/*.csv',
            loader_cls=CSVLoader,
            loader_kwargs={'encoding':'utf-8'}
        )
        documents.extend(csv_loader.load())
        text_splitter=CharacterTextSplitter(chunk_size=100, chunk_overlap=20)
        docs=text_splitter.split_documents(documents)
        self.vectordb=Chroma.from_documents(
            documents=docs,
            embedding=self.embeddings,
            persist_directory='./data/vectordb'
        )
    
    def generate(self, query):
        search_query=self._contextualize_query(query)
        context_docs=self.vectordb.similarity_search(search_query, k=3)
        context_text="\n\n".join([doc.page_content for doc in context_docs])
        prompt=f"""
            以下のコンテキストを参照して質問に対する回答を生成してください。
            コンテキスト：{context_text}
            質問：{query}
        """
        messages=self.chat_history+[HumanMessage(content=prompt)]
        response=self.model.invoke(messages)
        answer=response.content
        self._update_history(query, answer)
        return answer
    
    def _contextualize_query(self, query):
        if not self.chat_history: return query
        contextualize_prompt=(
            "これまでの会話履歴を踏まえて、最新のユーザーの質問を、"
            "それ単体で検索エンジンにかけられる独立した文章に書き換ええください。"
        )
        messages=[HumanMessage(content=contextualize_prompt)]+self.chat_history+[HumanMessage(content=query)]
        reformatted_query=self.model.invoke(messages)
        return reformatted_query.content
    
    def _update_history(self, query, answer):
        self.chat_history.append(HumanMessage(content=query))
        self.chat_history.append(AIMessage(content=answer))
        if len(self.chat_history) > self.history_limit:
            self.chat_history=self.chat_history[-self.history_limit]
            
    
if __name__=="__main__":
    rag=RAG()
    rag.create_vectordb()
    while True:
        query=input('you:')
        if query=='': break
        answer=rag.generate(query)
        print(f'AI:{answer}')