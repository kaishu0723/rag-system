# RAG（Retrieval-Augmented Generation）システム

FAQ などにそのまま転用できる、ドキュメント検索型の RAG チャットシステムです。  
テキスト・PDF・CSV をソースにベクトル検索し、Google Gemini で回答を生成します。

## 機能

- **マルチフォーマット対応**: `.txt` / `.pdf` / `.csv` を `data/source/` に置くだけでインデックス可能
- **会話履歴を考慮した検索**: 直前のやりとりを踏まえてクエリを書き換え、関連文書を検索
- **チャットログの保存**: 質問と回答を SQLite（`data/db/logs.db`）に記録

## 必要環境

- Python 3.10 以上
- [Google AI Studio](https://aistudio.google.com/) で API キーを取得し、環境変数に設定

## セットアップ

### 1. 仮想環境と依存関係

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux / macOS

pip install -r requirements.txt
```

### 2. 環境変数

プロジェクトルートに `.env` を用意し、Gemini 用の API キーを設定します。

```env
GOOGLE_API_KEY=your_api_key_here
```

### 3. ソースドキュメントと DB

- 検索対象のファイルを `data/source/` に配置（`.txt`, `.pdf`, `.csv`）
- 初回のみベクトル DB を作成する場合は `src/rag.py` を直接実行（下記「使い方」参照）
- チャットログ用: `data/db/` を作成し、初回のみ SQLite で `chat_logs` テーブルを作成します。

```bash
mkdir -p data/db
sqlite3 data/db/logs.db "CREATE TABLE IF NOT EXISTS chat_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, question TEXT, answer TEXT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP);"
```

（Windows の場合は `mkdir data\db` のうえ、sqlite3 が使える環境で同様に実行してください。）

## 使い方

### 通常のチャット（既存のベクトル DB を使用）

```bash
python main.py
```

プロンプトで質問を入力すると、RAG が回答を返し、ログが DB に保存されます。空 Enter で終了。

### ベクトル DB を再構築してからチャット

`data/source/` の内容を変えたあと、インデックスをやり直す場合:

```bash
python -m src.rag
```

`create_vectordb()` でベクトル DB を再作成したうえで、同じく対話ループが始まります。

## ディレクトリ構成

```
rag/
├── main.py              # エントリポイント（RAG + ログ保存）
├── requirements.txt
├── README.md
├── .env                 # 要作成: GOOGLE_API_KEY
├── src/
│   ├── rag.py           # RAG 本体（インデックス・検索・生成）
│   └── db.py            # SQLite チャットログ
└── data/
    ├── source/          # 検索対象 (.txt, .pdf, .csv)
    ├── vectordb/        # Chroma の永続化先
    └── db/
        └── logs.db      # チャットログ用 SQLite
```

## ライセンス・利用規約

### 本プロジェクト

本リポジトリのソースコードは **Apache License 2.0** で提供されています。  
詳細は [LICENSE](LICENSE) を参照してください。

### 依存ライブラリ

本プロジェクトは以下のオープンソースライブラリを利用しています。いずれも Apache 2.0 と両立する寛容なライセンスです。

| ライブラリ | ライセンス | 備考 |
|-----------|------------|------|
| LangChain (langchain-*) | MIT | 商用・改変・再配布可 |
| ChromaDB | Apache 2.0 | 同ライセンス |
| pypdf | BSD-3-Clause | 再配布時は著作権表示を保持 |
| python-dotenv | BSD-3-Clause | 同上 |

これらは `pip install` で利用するのみであり、本リポジトリにはソースを同梱していません。各ライブラリの利用条件は各プロジェクトの LICENSE に従います。

### Google Gemini API（LLM）

回答生成には **Google Gemini API** を使用しています。

- **コードの公開**: 本プロジェクトを GitHub で公開することは、Gemini の利用規約に反しません。API を「再販売」したり、本プロジェクトが「別の API として提供」するのでなければ問題ありません。利用者は各自で API キーを取得して利用します。
- **商用利用**: Gemini API は商用利用可能です。生成結果の知的財産権は利用者に帰属します（Google の規約による）。
- **遵守事項**: 利用者は [Google AI 利用ポリシー](https://ai.google.dev/gemini-api/docs/usage-policies) に従う必要があります。禁止用途に該当する利用は行わないでください。
- **無料枠**: 無料枠利用時は、送信データが Google のサービス改善に使われる可能性があります。詳細は [Gemini API 追加利用規約](https://ai.google.dev/gemini-api/terms) を確認してください。

本リポジトリの利用者（フォーク・クローンした方）は、Gemini API を利用する際に Google の利用規約に自ら同意する必要があります。
