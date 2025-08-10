# AIdest

**AI Driven English Support Tools**

AIdestは英語学習者向けのターミナルベースAI会話支援ツールです。ClaudeやGeminiのようなAIを活用して、効率的な英語学習をサポートします。

## 🚀 主な機能

### 基本機能
- **自動言語認識**: 英語・日本語の入力を自動判別
- **双方向翻訳**: 英語⇔日本語の相互翻訳
- **文章補完**: 不完全な文章の自動補完・修正
- **学習者ペルソナ**: カスタマイズ可能な学習者設定

### 特殊機能
- **解説モード** (`exp {text}`): 詳細な文法解説とコロケーション
- **Anki連携** (`anki {応答No}`): 学習内容を自動的にAnkiカードとして登録

## 📋 使用例

```bash
# 基本翻訳
$ aidest "Hello, how are you?"
> こんにちは、元気ですか？

$ aidest "今日はいい天気ですね"
> It's nice weather today.

# 解説モード
$ aidest exp "complicated sentence"
> [詳細な文法解説とコロケーション例文]

# Anki連携
$ aidest anki 1
> 応答1の内容をAnkiに登録しました
```

## 🛠️ インストール

### 必要な環境
- Python 3.10+
- **推奨**: Google Gemini API キー（無料枠1,500req/日）
- **オプション**: Claude API（最高品質・有料）

### インストール手順

```bash
# リポジトリのクローン
git clone https://github.com/your-username/AIdest.git
cd AIdest

# 仮想環境の作成・有効化
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# 依存関係のインストール
pip install -r requirements.txt

# 開発モードでのインストール
pip install -e .
```

### AI プロバイダーの設定

```bash
# 環境変数での設定（推奨）
export GEMINI_API_KEY="your-gemini-api-key"

# または設定ファイル作成
cp config/ai_providers.yaml.example config/ai_providers.yaml
# ai_providers.yamlを編集してプロバイダー設定
```

#### 利用可能なAIプロバイダー
1. **Google Gemini API**（推奨・無料枠あり）
2. **Claude API**（オプション・最高品質・有料）

## 🏗️ 開発状況

**現在の状態**: プロジェクト初期段階（骨組み作成完了）

### 完了済み
- [x] プロジェクト構造の構築
- [x] 設定ファイル・ドキュメント体系
- [x] 開発環境の準備

### 開発予定
- [ ] CLIフレームワークの実装
- [ ] AI API統合
- [ ] 基本翻訳機能
- [ ] 解説モード
- [ ] Anki連携機能

## 📁 プロジェクト構造

```
AIdest/
├── claude/              # プロジェクト管理ファイル
├── src/                 # メインソースコード
├── tests/               # テストコード
├── docs/                # ドキュメント
├── config/              # 設定ファイル
├── requirements.txt     # 本番用依存関係
├── requirements-dev.txt # 開発用依存関係
└── pyproject.toml       # プロジェクト設定
```

## 🧪 テスト

```bash
# 全テスト実行
pytest -vv

# カバレッジ付きテスト
pytest --cov=src --cov-report=html

# 特定テストファイル実行
pytest tests/test_translator.py -v
```

## 🔧 開発

```bash
# コード品質チェック
black src tests          # フォーマット
flake8 src tests         # リント
mypy src                 # 型チェック

# 開発用依存関係のインストール
pip install -r requirements-dev.txt
```

## 📖 ドキュメント

### 📚 ユーザー向けドキュメント
- [🚀 クイックスタート](docs/QUICK_START.md): 5分で使い始める方法
- [📝 使用方法ガイド](docs/HOW_TO_USE.md): 詳細な使用方法とサンプル
- [🔑 API設定ガイド](docs/API_SETUP.md): AI APIの詳細セットアップ手順

### 🛠️ 開発者向けドキュメント
- [CLAUDE.md](CLAUDE.md): Claude Code作業時のルールと手順
- [claude/project_context.md](claude/project_context.md): プロジェクト概要と要件
- [claude/design.md](claude/design.md): 技術仕様と設計詳細
- [claude/session.md](claude/session.md): 開発進捗とセッション管理

## 🤝 コントリビューション

1. このリポジトリをフォーク
2. フィーチャーブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'Add amazing feature'`)
4. ブランチをプッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを作成

## 📄 ライセンス

このプロジェクトはMITライセンスの下で公開されています。詳細は[LICENSE](LICENSE)ファイルをご覧ください。

## 🙋 サポート

質問や提案がある場合は、[Issues](https://github.com/your-username/AIdest/issues)でお気軽にお知らせください。

---

**AIdest** - AI Driven English Support Tools  
あなたの英語学習を次のレベルへ
