# 🔑 AI APIセットアップ詳細ガイド

各AIプロバイダーの詳細なセットアップ方法をご説明します。

## 📋 目次

1. [Google Gemini API](#google-gemini-api)
2. [Ollama（ローカル）](#ollamaローカル)
3. [Claude API](#claude-api)
4. [設定の確認](#設定の確認)

## 🟢 Google Gemini API

### メリット
- ✅ **無料枠**: 1,500リクエスト/日
- ✅ **高品質**: 優秀な日英翻訳性能
- ✅ **高速**: レスポンスが早い
- ✅ **簡単**: セットアップが簡単

### セットアップ手順

#### 1. Google AI Studioにアクセス

1. **ブラウザで開く**: [https://makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)
2. **Googleアカウント**でログイン（Gmailアカウント等）

#### 2. APIキーを作成

1. **「Create API Key」**ボタンをクリック
2. **プロジェクト選択**:
   - 既存プロジェクトを選択
   - または「Create API key in new project」で新規作成
3. **APIキー生成**: 自動的にAPIキーが生成される
4. **コピー**: 🔑 **重要**: 生成されたAPIキーをコピー（後で見れません）

#### 3. セキュリティ設定（推奨）

APIキー作成後:
1. **Application restrictions**: Noneのままでも可（開発用）
2. **API restrictions**: 必要に応じてGenerative AI APIのみに制限

#### 4. AIdestに設定

**方法A: 環境変数（推奨）**
```bash
# ~/.bashrc または ~/.zshrc に追加
export GEMINI_API_KEY="your_actual_api_key_here"

# 設定を反映
source ~/.bashrc  # またはsource ~/.zshrc
```

**方法B: 設定ファイル**
```bash
# 設定ファイルをコピー
cp config/ai_providers.yaml.example config/ai_providers.yaml

# エディターで編集
nano config/ai_providers.yaml
```

```yaml
gemini:
  enabled: true
  api_key: "your_actual_api_key_here"  # ここにAPIキーをペースト
  model: "gemini-1.5-flash"            # 無料枠で使用可能
  temperature: 0.3
```

#### 5. 動作確認

```bash
# テスト翻訳
aidest translate "Hello world"
# 期待される出力: 🇯🇵 こんにちは世界

# 詳細ログで確認
aidest --verbose translate "test"
# [Manager] Attempting translation with gemini が表示されればOK
```

### 制限事項

- **1日1,500リクエスト**（無料枠）
- **1分あたり15リクエスト**
- 制限に達した場合は自動的にOllamaにフォールバック

---

## 🏠 Ollama（ローカル）

### メリット
- ✅ **完全無料**: 制限なし
- ✅ **プライバシー**: データが外部に送信されない
- ✅ **オフライン**: インターネット不要
- ✅ **多言語対応**: Aya 23Bモデル対応

### セットアップ手順

#### 1. Ollamaのインストール

**Linux/macOS:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
1. [https://ollama.ai/download](https://ollama.ai/download) にアクセス
2. Windows用インストーラーをダウンロード
3. インストーラーを実行

#### 2. モデルのダウンロード

```bash
# 推奨: Aya 23B（多言語対応・日本語優秀）
ollama pull aya:23b

# 軽量版: Aya 8B（スペックが低い場合）
ollama pull aya:8b

# 確認
ollama list
```

#### 3. Ollamaサービス起動

```bash
# バックグラウンドで起動
ollama serve &

# または前面で起動（デバッグ時）
ollama serve
```

#### 4. 動作確認

```bash
# APIエンドポイント確認
curl http://localhost:11434/api/tags

# モデル一覧が表示されればOK
```

#### 5. AIdestで確認

```bash
# Ollamaが利用可能か確認
aidest --verbose translate "test"
# [Manager] ollama: ✓ が表示されればOK
```

### システム要件

- **RAM**: 16GB以上推奨（8GBでも動作可能）
- **ストレージ**: モデルサイズ分（Aya 23B: ~13GB）
- **CPU**: 任意（GPUなしでも動作）

### トラブルシューティング

```bash
# Ollamaプロセス確認
ps aux | grep ollama

# ポート確認
netstat -tlnp | grep 11434

# ログ確認
ollama logs

# 再起動
killall ollama
ollama serve
```

---

## 🤖 Claude API

### メリット
- ✅ **最高品質**: 78%の優秀な翻訳率
- ✅ **詳細解説**: 非常に詳しい文法説明
- ❌ **有料**: 従量課金制

### セットアップ手順

#### 1. Anthropic Consoleアクセス

1. **アクセス**: [https://console.anthropic.com/](https://console.anthropic.com/)
2. **アカウント作成**: メールアドレスで登録
3. **認証**: メール認証完了

#### 2. APIキー取得

1. **ダッシュボード**にログイン
2. **API Keys**セクションに移動
3. **「Create Key」**をクリック
4. **名前設定**: "AIdest" など分かりやすい名前
5. **キーをコピー**: 🔑 生成されたAPIキーをコピー

#### 3. 請求設定（必要に応じて）

1. **Billing**セクションで支払い方法を設定
2. 初回$5の無料クレジットあり

#### 4. AIdestに設定

```bash
# 環境変数
export CLAUDE_API_KEY="your_claude_api_key_here"
```

または設定ファイル:
```yaml
claude:
  enabled: true
  api_key: "your_claude_api_key_here"
  model: "claude-3-5-sonnet-20241022"
```

### 料金

- **入力**: $5 / 100万トークン
- **出力**: $20 / 100万トークン
- **目安**: 短文翻訳1回あたり約$0.001

---

## ✅ 設定の確認

### 全体確認

```bash
# 設定とプロバイダー状態を確認
aidest --verbose persona

# 出力例:
# [Manager] gemini: ✓
# [Manager] ollama: ✓  
# [Manager] claude: ✗
# 📊 2 of 3 providers available
# 🎯 Primary: Gemini
```

### 個別プロバイダー確認

```bash
# Gemini
echo $GEMINI_API_KEY
# 設定されていれば値が表示される

# Ollama
curl -s http://localhost:11434/api/tags | jq '.models[].name'
# ["aya:23b"] などが表示される

# Claude
echo $CLAUDE_API_KEY
# 設定されていれば値が表示される
```

### 設定ファイル確認

```bash
# 現在の設定内容を表示
cat config/ai_providers.yaml

# 設定例をもう一度確認
cat config/ai_providers.yaml.example
```

## 🔄 優先順位の変更

```yaml
# config/ai_providers.yaml
provider_priority:
  - gemini   # 最初に試行
  - ollama   # Gemini失敗時
  - claude   # 最後の手段
```

## 🆘 トラブル時の対処

### 共通トラブル

```bash
# すべてのプロバイダーが失敗する場合
aidest --verbose translate "test"

# エラー内容を確認して以下をチェック:
# 1. APIキーが正しく設定されているか
# 2. インターネット接続が正常か
# 3. Ollamaサービスが起動しているか
```

### ログファイルでの詳細確認

```bash
# ログファイルを指定して実行
export AIDEST_LOG_FILE=/tmp/aidest_debug.log
aidest translate "test"
cat /tmp/aidest_debug.log
```

---

**設定完了!** 🎉 これでAIdestの強力なAI翻訳機能をフルに活用できます。