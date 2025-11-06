# Transcript Agent

トランスクリプトファイルの処理、要約、見出し作成、キーワード抽出を行うエージェントシステム

## 特徴

- 📊 階層的なデータモデル（Event → Section → Utterance）
- 🤖 LangChainエージェントによる自動分析
- 📝 目を引くタイトル生成
- 📋 エグゼクティブサマリー作成
- 🔑 キーワード・トピック抽出
- 📄 Markdown形式での出力

## インストール

```bash
# 依存関係のインストール
uv sync

# 開発用依存関係も含める場合
uv sync --group dev
```

## 環境設定

LangChainエージェント機能を使用する場合、OpenAI APIキーが必要です。

1. `.env.example`をコピーして`.env`ファイルを作成:
```bash
cp .env.example .env
```

2. `.env`ファイルにOpenAI APIキーを設定:
```
OPENAI_API_KEY=your_openai_api_key_here
```

## 基本的な使い方

### 1. トランスクリプトのパースとMarkdown出力

```python
from pathlib import Path
from src.parser import TranscriptParser
from src.markdown_formatter import MarkdownFormatter

# CSVファイルをパース
event = TranscriptParser.parse_csv("data/transcripts/sample.csv")

# Markdown形式に変換
markdown = MarkdownFormatter.format_event(event, include_metadata=True)

# ファイルに保存
Path("output.md").write_text(markdown, encoding="utf-8")
```

### 2. LangChainエージェントによる自動分析

```python
from src.agents import TranscriptAnalysisAgent
from src.parser import TranscriptParser

# トランスクリプトをパース
event = TranscriptParser.parse_csv("data/transcripts/sample.csv")

# エージェントを初期化
agent = TranscriptAnalysisAgent()

# 自動分析を実行
processed_event = agent.analyze(event)

# 結果にアクセス
print(f"タイトル: {processed_event.headings.main_heading}")
print(f"サマリー: {processed_event.summary.summary_text}")
print(f"キーポイント: {processed_event.summary.key_points}")
print(f"キーワード: {processed_event.keywords.keywords}")
```

## サンプルスクリプトの実行

### 基本的な使い方

```bash
uv run python -m examples.basic_usage
```

### Markdown出力

```bash
uv run python -m examples.markdown_export
```

### LangChainエージェント分析（要: OpenAI APIキー）

```bash
uv run python -m examples.agent_analysis
```

## LangChainエージェントの機能

`TranscriptAnalysisAgent`は以下の4つのタスクを自動で実行します：

1. **目を引くタイトル生成**
   - 決算内容から最も注目すべき点を抽出
   - 簡潔で印象的なタイトルを作成

2. **エグゼクティブサマリー作成**
   - 3-4パラグラフの簡潔なサマリー
   - 業績ハイライト、事業展開、見通しを含む

3. **キーポイント抽出**
   - 5-7個の重要なポイントを抽出
   - 具体的な数値を含む

4. **キーワード・トピック抽出**
   - 5-10個の関連キーワード
   - 3-5個の主要トピック

### エージェントのワークフロー

LangGraphを使用したシーケンシャルな処理：

```
タイトル生成 → サマリー作成 → キーポイント抽出 → キーワード抽出
```

### 使用するLLMの変更

デフォルトは`gpt-4o-mini`ですが、カスタマイズ可能です：

```python
from langchain_openai import ChatOpenAI
from src.agents import TranscriptAnalysisAgent

# カスタムLLMを使用
llm = ChatOpenAI(model="gpt-4o", temperature=0.5)
agent = TranscriptAnalysisAgent(llm=llm)
```

## データモデル

### Event
トランスクリプトイベント全体を表現

- `metadata`: イベント情報（ID、日時、国、RIC）
- `sections`: セクションのリスト（Presentation、Q&A）
- `all_speakers`: 全発言者のリスト
- `full_text`: 全テキスト

### ProcessedEvent
分析結果を含むイベント

- `event`: 元のEventオブジェクト
- `summary`: サマリーとキーポイント
- `keywords`: キーワードとトピック
- `headings`: タイトルと見出し
- `processed_at`: 処理日時

## テストの実行

```bash
# 全テストを実行
uv run pytest

# 詳細な出力で実行
uv run pytest -v

# 特定のテストファイルのみ実行
uv run pytest tests/test_parser.py
```

## プロジェクト構造

```
transcript-agent/
├── src/
│   ├── __init__.py
│   ├── models.py              # Pydanticドメインモデル
│   ├── parser.py              # CSVパーサー
│   ├── markdown_formatter.py  # Markdown変換
│   └── agents.py              # LangChainエージェント
├── tests/
│   ├── __init__.py
│   └── test_parser.py
├── examples/
│   ├── basic_usage.py         # 基本的な使い方
│   ├── markdown_export.py     # Markdown出力
│   └── agent_analysis.py      # エージェント分析
├── data/
│   └── transcripts/           # トランスクリプトCSVファイル
├── output/                    # 出力ファイル
├── .env.example               # 環境変数の例
├── pyproject.toml
└── README.md
```

## コスト概算

OpenAI APIの使用料金（gpt-4o-miniの場合）：
- 1トランスクリプトあたり: 約$0.01-0.05
- 主にトークン数に依存（トランスクリプトの長さによる）

## トラブルシューティング

### OpenAI APIエラー

```
❌ Error: OPENAI_API_KEY not found
```

→ `.env`ファイルにAPIキーが設定されているか確認

### モジュールが見つからない

```
ModuleNotFoundError: No module named 'src'
```

→ `uv run python -m examples.script_name`の形式で実行

## 今後の予定

- [ ] Ollama対応（ローカルLLM）
- [ ] バッチ処理機能
- [ ] Webインターフェース
- [ ] 感情分析
- [ ] エンティティ抽出

## ライセンス

内部使用のみ
