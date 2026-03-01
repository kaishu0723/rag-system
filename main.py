from src.rag import RAG
from src.db import DB

if __name__=="__main__":
    rag=RAG()
    db=DB()
    while True:
        query=input('you:')
        if query=='': break
        answer=rag.generate(query)
        print(f'AI:{answer}')
        db.insert_into_chat_logs((query, answer))
    db.conn.close()