# AIdest 使用方法ガイド

AIdestを実際に使用するための詳細な手順をご紹介します。

## 📋 目次

1. [インストール](#インストール)
2. [AI APIキーの設定](#ai-apiキーの設定)
3. [基本的な使い方](#基本的な使い方)
4. [高度な機能](#高度な機能)
5. [トラブルシューティング](#トラブルシューティング)

## 🛠️ インストール

### 必要要件
- Python 3.10以上
- Git

### インストール手順

```bash
# 1. リポジトリのクローン
git clone https://github.com/your-username/AIdest.git
cd AIdest

# 2. 仮想環境の作成（推奨）
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# 3. 依存関係のインストール
pip install -e .

# 4. インストール確認
aidest --version
```

## 🔑 AI APIキーの設定

AIdestは複数のAIプロバイダーに対応しています。少なくとも1つのAPIキーを設定してください。

### Google Gemini API（推奨・無料枠あり）

#### 1. APIキーの取得

1. [Google AI Studio](https://makersuite.google.com/app/apikey)にアクセス
2. Googleアカウントでログイン
3. 「Create API Key」をクリック
4. プロジェクトを選択または新規作成
5. 生成されたAPIキーをコピー

#### 2. 環境変数での設定（推奨）

```bash
# .bashrc, .zshrc, または .profile に追加
export GEMINI_API_KEY="your_gemini_api_key_here"

# 設定を反映
source ~/.bashrc  # または該当するシェル設定ファイル
```

#### 3. 設定ファイルでの設定

```bash
# 設定ファイルをコピー
cp config/ai_providers.yaml.example config/ai_providers.yaml

# エディターで編集
nano config/ai_providers.yaml
```

```yaml
# config/ai_providers.yaml
gemini:
  enabled: true
  api_key: "your_gemini_api_key_here"  # ここにAPIキーを入力
  model: "gemini-1.5-flash"
  temperature: 0.3
```

### Ollama（ローカル・完全無料）

#### 1. Ollamaのインストール

```bash
# Linux/macOS
curl -fsSL https://ollama.ai/install.sh | sh

# Windows
# https://ollama.ai/download からインストーラーをダウンロード
```

#### 2. 多言語モデルのダウンロード

```bash
# 日本語対応の多言語モデル（Aya 23B）をダウンロード
ollama pull aya:23b

# または軽量版
ollama pull aya:8b
```

#### 3. 設定確認

```bash
# Ollamaが正常に動作しているか確認
curl http://localhost:11434/api/tags
```

### Claude API（オプション・有料・最高品質）

#### 1. APIキーの取得

1. [Anthropic Console](https://console.anthropic.com/)にアクセス
2. アカウント作成・ログイン
3. API Keysセクションで新しいキーを作成

#### 2. 環境変数で設定

```bash
export CLAUDE_API_KEY="your_claude_api_key_here"
```

## 🚀 基本的な使い方

### シングルショット翻訳

```bash
# 英語を日本語に翻訳
aidest translate "Hello, how are you today?"
# 出力: 🇯🇵 こんにちは、今日はお元気ですか？

# 日本語を英語に翻訳
aidest translate "今日はいい天気ですね"
# 出力: 🇺🇸 It's nice weather today.
```

### インタラクティブモード（推奨）

```bash
# インタラクティブモードで起動
aidest translate

# または単に
aidest
```

```
🎯 AIdest Interactive Mode
Type your text to translate, or 'quit' to exit.
Commands: exp <text> (explanation), anki <id> (save to Anki)

 > Hello, how are you?
[1] 🇯🇵 こんにちは、元気ですか？

 > 今日はいい天気ですね
[2] 🇺🇸 It's nice weather today.

 > exp complicated sentence structure
[3] 📚 **Explanation for:** 🇺🇸 "complicated sentence structure"

**Translation**: 複雑な文構造

**Grammar Analysis**: 
- "complicated" は形容詞として "sentence structure" を修飾
- 形容詞 + 名詞 + 名詞の構造

**Vocabulary**:
- complicated: 複雑な、込み入った
- sentence: 文、センテンス
- structure: 構造、仕組み

...

 > quit
👋 Goodbye!
```

### 解説モード

特定のテキストについて詳細な解説を受ける場合：

```bash
# インタラクティブモード内で
exp "I would have done it differently"

# または直接コマンドで（近日実装予定）
aidest explain "I would have done it differently"
```

## 🎛️ 高度な機能

### ペルソナ設定

学習レベルと専門分野を設定して、より適切な翻訳と解説を受けられます：

```bash
# 現在の設定を表示
aidest persona

# 学習レベルを設定
aidest persona --level advanced

# 専門分野を設定
aidest persona --focus business --focus technical

# 複合設定
aidest persona --level intermediate --focus business --focus academic
```

**利用可能なレベル:**
- `beginner`: 初心者
- `intermediate`: 中級者
- `advanced`: 上級者

**利用可能な専門分野:**
- `business`: ビジネス英語
- `technical`: 技術・IT英語
- `academic`: 学術英語
- `casual`: 日常会話

### セッション管理

```bash
# 最近のセッション履歴を表示
aidest session --list

# セッション履歴をクリア
aidest session --clear
```

### 設定ファイルの指定

```bash
# カスタム設定ファイルを使用
aidest --config /path/to/custom/config.yaml translate "Hello"

# 詳細ログを有効化
aidest --verbose translate "Hello"
```

## 🔧 トラブルシューティング

### よくある問題

#### 1. "All providers failed" エラー

**原因**: APIキーが設定されていない、またはOllamaが起動していない

**解決方法**:
```bash
# API キーの確認
echo $GEMINI_API_KEY

# Ollamaの状態確認
curl http://localhost:11434/api/tags

# 設定ファイルの確認
cat config/ai_providers.yaml
```

#### 2. Gemini API quota exceeded

**原因**: 無料枠の制限（1,500req/日）に達した

**解決方法**:
- 明日まで待つ
- Ollamaに切り替え
- Claude APIの利用を検討

#### 3. 日本語の文字化け

**原因**: ターミナルの文字エンコーディング

**解決方法**:
```bash
# UTF-8を確認・設定
echo $LANG
export LANG=ja_JP.UTF-8
```

#### 4. Ollama接続エラー

**原因**: Ollamaが起動していない

**解決方法**:
```bash
# Ollamaを起動
ollama serve

# 別ターミナルでモデル確認
ollama list
```

### デバッグモード

問題の詳細な情報が必要な場合：

```bash
# 詳細ログで実行
aidest --verbose translate "test"

# 設定の確認
aidest --verbose persona
```

### ログの確認

```bash
# システムログの確認（Linux）
journalctl --user -u aidest

# ログファイルの指定
export AIDEST_LOG_FILE=/tmp/aidest.log
aidest translate "test"
cat /tmp/aidest.log
```

## 🔄 アップデート

```bash
# 最新版を取得
git pull origin main

# 依存関係を更新
pip install -e . --upgrade
```

## 📞 サポート

問題が解決しない場合：

1. [GitHub Issues](https://github.com/your-username/AIdest/issues) で既知の問題を確認
2. 新しいissueを作成（エラーメッセージとログを含める）
3. [README.md](../README.md) の詳細情報を確認

---

**AIdest** - あなたの英語学習を次のレベルへ 🚀