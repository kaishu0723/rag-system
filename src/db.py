import sqlite3

class DB:
    def __init__(self) -> None:
        self.conn=sqlite3.connect('./data/db/logs.db')
        self.cur=self.conn.cursor()
    
    def insert_into_chat_logs(self, data):
        self.cur.execute('INSERT INTO chat_logs (question, answer) VALUES (?, ?)',data)
        self.conn.commit()
        
if __name__=='__main__':
    db=DB()
    db.insert_into_chat_logs(('このシステムは？', 'FAQなどにそのまま転移できるRAGシステムです。'))
    db.conn.close()