# 🚀 AIdest クイックスタート

最短5分でAIdestを使い始める方法をご紹介します。

## ⚡ 最短セットアップ

### ステップ1: インストール

```bash
git clone https://github.com/your-username/AIdest.git
cd AIdest
pip install -e .
```

### ステップ2: APIキー設定（2つの選択肢）

#### 🟢 選択肢A: Google Gemini（推奨・無料）

```bash
# 1. https://makersuite.google.com/app/apikey でAPIキー取得
# 2. 環境変数に設定
export GEMINI_API_KEY="your_api_key_here"
```

#### 🟢 選択肢B: Claude API（最高品質・有料）

```bash
# 1. https://console.anthropic.com/ でAPIキー取得
# 2. 環境変数に設定
export CLAUDE_API_KEY="your_claude_api_key_here"
```

### ステップ3: 動作確認

```bash
# バージョン確認
aidest --version

# 翻訳テスト
aidest translate "Hello world"
```

## 🎯 5分で使える基本コマンド

```bash
# インタラクティブモード開始
aidest

# 英日翻訳
> Hello, how are you?
[1] 🇯🇵 こんにちは、元気ですか？

# 日英翻訳  
> 今日はいい天気ですね
[2] 🇺🇸 It's nice weather today.

# 詳細解説
> exp I would have done it
[3] 📚 **Explanation for:** 🇺🇸 "I would have done it"
[詳細な文法解説...]

# 終了
> quit
```

## 🔧 トラブル時のチェック

```bash
# プロバイダー状況確認
aidest --verbose translate "test"

# 設定確認
cat config/ai_providers.yaml

# Claude確認（使用時）
echo $CLAUDE_API_KEY
```

## 📖 詳細情報

- [完全な使用方法](HOW_TO_USE.md)
- [プロジェクト概要](../README.md)
- [設定オプション](../config/ai_providers.yaml.example)

---

**準備完了！** 今すぐAIdestで英語学習を始めましょう 🎉