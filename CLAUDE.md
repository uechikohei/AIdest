# CLAUDE.md
必ず日本語で回答してください。

このファイルは、AIdest（AI driven english support tools）リポジトリで作業する際のClaude Codeへの指示を提供します。

## プロジェクト概要

**AIdest** は英語学習者向けのターミナルベースAI会話支援ツールです。
- **目的**: 英語学習の効率化とスキル向上支援
- **対象**: CLI環境に慣れ親しんだ開発者・学習者
- **特徴**: AI駆動の翻訳・解説・Anki連携機能

## セッション開始

1. まず以下のドキュメントを確認：
   - `CLAUDE.md`（全体ルール）
   - `claude/project_context.md`（プロジェクト詳細情報）
   - `claude/session.md`（前回の作業状態）
   - `claude/design.md`（設計詳細・技術仕様）

2. 確認後、以下を報告：
   - 現在の作業状態（どこまで完了しているか）
   - 今回のセッションでやること（具体的なタスク）
   - 今後のスケジュール（残タスク）

3. 作業を開始。以下のルールを適用：

【必須ルール】
□ コード変更時：実装→ローカルテスト実行→結果報告→コミット提案
□ テスト前：全テスト実行（pytest -vv または npm test）→結果報告
□ 15分以上のデバッグ：解決後 `claude/debug.md` に記録
□ 問題発見時：`claude/issues.md` に課題記録
□ **重要な情報更新時は`claude/`配下の管理ファイルを漏れなく更新**

【作業開始】
上記を確認したら、前回の続きから熟考の上作業を進めてください。

## リポジトリ構造

AIdest は英語学習支援のためのPython CLI ツールです。

### プロジェクト構成

#### src/
- **役割**: メインソースコード
- **技術**: Python 3.9+, Click/Typer (CLI framework)
- **目的**: CLI インターフェース、AI API統合、翻訳エンジン

#### tests/
- **役割**: テストコード
- **技術**: pytest, unittest
- **目的**: 単体テスト、統合テスト、API モックテスト

#### docs/
- **役割**: プロジェクトドキュメント
- **技術**: Markdown
- **目的**: API仕様書、ユーザーガイド、開発ドキュメント

#### config/
- **役割**: 設定ファイル管理
- **技術**: YAML, JSON
- **目的**: AI API設定、ユーザー設定、ペルソナ定義

#### scripts/
- **役割**: ユーティリティスクリプト
- **技術**: Python, Shell
- **目的**: 環境構築、デプロイメント、データ変換

#### claude/
- **役割**: プロジェクト管理ファイル
- **技術**: Markdown
- **目的**: セッション管理、設計ドキュメント、課題追跡

## 核となる技術・フレームワーク

### AIdest システム アーキテクチャ
- **言語**: Python 3.10+（型ヒント、f-string対応）
- **CLI Framework**: Click または Typer（実装時に選定）
- **AI API**: Claude API (Anthropic), Gemini API (Google)
- **外部連携**: Anki Connect API
- **設定管理**: YAML設定ファイル
- **セッション管理**: JSONローカル保存

### 開発パターン
- **テスト駆動開発**: pytest による単体・統合テスト
- **型安全性**: Type Hints + mypy による静的型チェック
- **コード品質**: black (フォーマット) + flake8 (リンタ)
- **依存関係管理**: requirements.txt または pyproject.toml

## 共通コマンド

### 開発環境
```bash
# 仮想環境構築
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\\Scripts\\activate   # Windows

# 依存関係インストール
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 開発モードインストール
pip install -e .
```

### テスト実行
```bash
# 全テスト実行
pytest -vv

# カバレッジ付きテスト
pytest --cov=src --cov-report=html

# 特定テストファイル実行
pytest tests/test_translator.py -v
```

### コード品質チェック
```bash
# フォーマット
black src tests

# リント
flake8 src tests

# 型チェック
mypy src
```

### CLI実行（開発中）
```bash
# 基本翻訳
aidest "Hello world"
aidest "こんにちは"

# 解説モード
aidest exp "complicated sentence"

# Anki登録
aidest anki 1

# ペルソナ設定
aidest persona --level intermediate --focus business
```

## 開発ワークフロー

### 前提条件
- Python 3.10+ (推奨: 3.12)
- pip または poetry
- git
- AI API キー (Claude API または Gemini API)

### API キー設定
```bash
# 環境変数設定
export CLAUDE_API_KEY="your-claude-api-key"
export GEMINI_API_KEY="your-gemini-api-key"

# または設定ファイル
# config/api_keys.yaml (gitignore対象)
```

### テスト戦略
- **単体テスト**: 各モジュール・クラスの個別テスト
- **統合テスト**: AI API連携、Anki連携のモックテスト
- **E2Eテスト**: CLIコマンド全体の動作確認
- **パフォーマンステスト**: 応答時間測定

## プロジェクト固有の注意事項

### AI API統合
- API キーの安全な管理（環境変数・設定ファイル）
- レート制限の適切なハンドリング
- エラー発生時のフォールバック機能
- APIレスポンスの適切なパース・検証

### 多言語対応
- UTF-8エンコーディングの統一
- 日本語・英語の適切な処理
- 文字化け防止対策
- プラットフォーム間での文字コード統一

### CLI ユーザビリティ
- 直感的なコマンド設計
- 適切なヘルプメッセージ
- プログレス表示（長時間処理）
- エラーメッセージの分かりやすさ

### Anki連携
- AnkiConnect の事前インストール確認
- 接続エラーの適切なハンドリング
- カード形式の統一
- デッキ管理の自動化

## 設計方針とアプローチ

### 現在の開発段階

**フェーズ1: 基盤構築** (現在)
詳細な進捗状況は `claude/session.md` を参照してください。

**要点**:
- **目的**: CLIの基本機能とAI API統合の実現
- **手段**: Python CLI框架 + AI API統合 + 基本翻訳機能
- **目標**: 最小viable productの完成

**フェーズ2: 機能拡張**
- 解説モード実装
- Anki連携機能
- ペルソナ機能実装

**フェーズ3: 高度機能**
- オフライン辞書機能
- 学習進捗追跡
- プラグインシステム

## .claude/ ファイル管理

### ファイル構成
- **`claude/session.md`**: セッション管理・進捗状況
- **`claude/design.md`**: 設計方針・技術仕様・データモデル
- **`claude/issues.md`**: 課題・問題・技術的制約
- **`claude/debug.md`**: デバッグ記録（15分以上の問題解決）
- **`claude/project_context.md`**: プロジェクト概要・要件定義

### 更新ルール
**重要な情報変更時は関連ファイルを漏れなく更新**
- 設計変更 → `design.md`
- 進捗更新 → `session.md`
- 問題発見 → `issues.md`
- 長時間デバッグ → `debug.md`
- 要件変更 → `project_context.md`

## Git コミットメッセージ規約

### コミット実行の運用ルール

**Claude Codeはコミット実行を行わず、以下を提供します：**

1. **コミット提案**
   - 変更内容に応じた適切なコミットメッセージ作成
   - ファイル変更の一覧提示
   - コミット範囲の推奨

2. **コミットメッセージの提案**
   - 規約に従ったメッセージ作成
   - タイトル行：英語（50文字以内推奨）
   - 詳細説明：日本語で記載
   - Co-Authored-By行を含める

3. **実行委任**
   - コミット実行はユーザーに委任
   - プッシュ実行もユーザーに委任
   - 完了報告を待って次の作業へ進む

### コミットメッセージ形式

**基本構造**:
```
<type>: <title in English>

<詳細説明は日本語で記載>
- 変更内容の詳細
- 変更理由
- 影響範囲など

🤖 Generated with [Claude Code](https://claude.ai/code)

Co-Authored-By: Claude <noreply@anthropic.com>
```

- **タイトル行**: 英語、50文字以内、命令形（動詞の原形）
- **詳細説明**: 日本語で記載
- **プレフィクス**: 以下のいずれかを使用
  - `feat`: 新機能追加
  - `fix`: バグ修正
  - `refactor`: リファクタリング
  - `test`: テスト追加・修正
  - `docs`: ドキュメント追加・修正
  - `chore`: 設定ファイル・ビルドツール等の変更
  - `style`: フォーマット・スタイル修正

**例:**
```
feat: Add basic CLI translation functionality

基本的なCLI翻訳機能を実装
- 英日・日英の双方向翻訳に対応
- Claude API統合を実装
- 基本的なエラーハンドリングを追加

🤖 Generated with [Claude Code](https://claude.ai/code)

Co-Authored-By: Claude <noreply@anthropic.com>
```

## 重要な注意事項
- ファイルを作成する際は、必要最小限に留める
- 既存ファイルの編集を新規作成より優先する
- 明示的に要求されない限り、ドキュメントファイル（*.md）やREADMEファイルを自動作成しない
- API キーなどの機密情報は絶対にコミットしない
- **ターミナル停止前には必ず関連ファイルの更新状況を確認・完了させる**