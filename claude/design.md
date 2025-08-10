# 設計仕様書

## システム設計概要

### アーキテクチャ設計
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   CLI Interface │    │   Core Engine   │    │  External APIs  │
│                 │    │                 │    │                 │
│ • Input Parser  │────│ • Lang Detector │────│ • Claude API    │
│ • Output Format │    │ • Translator    │    │ • Gemini API    │
│ • Session Mgmt  │    │ • Explainer     │    │ • Anki API      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### データフロー設計
1. **入力処理**: CLI入力 → 言語検出 → コマンド解析
2. **処理実行**: AI API呼び出し → レスポンス処理 → フォーマット
3. **出力処理**: 応答番号付与 → 表示 → セッション記録

## 機能詳細設計

### コマンド体系
| コマンド | 形式 | 機能 | 実装優先度 |
|----------|------|------|------------|
| デフォルト | `{text}` | 英日/日英翻訳 + 補完 | P0 (必須) |
| 解説モード | `exp {text}` | 詳細解説 + 例文提供 | P1 (重要) |
| Anki登録 | `anki {応答No}` | 学習カード作成 | P2 (機能拡張) |
| ペルソナ設定 | `persona {settings}` | 学習者プロファイル | P2 |
| セッション管理 | `session {command}` | 履歴・設定管理 | P3 |

### データモデル設計

#### セッションデータ
```json
{
  "session_id": "uuid4",
  "timestamp": "2025-08-10T10:30:00Z",
  "user_persona": {
    "level": "intermediate",
    "focus_areas": ["business", "technical"],
    "learning_style": "detailed"
  },
  "exchanges": [
    {
      "id": 1,
      "input": "こんにちは",
      "detected_lang": "ja",
      "output": "Hello (translation + context)",
      "mode": "default"
    }
  ]
}
```

#### ユーザーペルソナ
```json
{
  "level": "beginner|intermediate|advanced",
  "focus_areas": ["business", "technical", "casual", "academic"],
  "learning_goals": ["vocabulary", "grammar", "pronunciation"],
  "explanation_depth": "brief|detailed|comprehensive",
  "output_language": "ja|en|both"
}
```

## 外部API統合設計

### AI API統合
- **Primary**: Google Gemini API (無料枠: 1,500req/日)
- **Optional**: Claude API (最高品質・有料)
- **自動フォールバック**: プロバイダー障害時の代替処理

### Anki統合仕様
```python
# Anki Connect API経由での連携
{
  "action": "addNote",
  "params": {
    "note": {
      "deckName": "AIdest_Learning",
      "modelName": "Basic",
      "fields": {
        "Front": "Original Text",
        "Back": "Translation + Explanation"
      }
    }
  }
}
```

## セキュリティ設計
- **API Key管理**: 環境変数 + 暗号化設定ファイル
- **データプライバシー**: ローカル保存 + セッション自動削除
- **入力サニタイゼーション**: 不正コマンド防止

## パフォーマンス設計
- **応答時間目標**: 3秒以内（翻訳）、5秒以内（解説）
- **キャッシュ戦略**: 頻出翻訳結果のローカルキャッシュ
- **非同期処理**: 長時間処理時のプログレス表示

## エラーハンドリング設計
- **ネットワーク障害**: オフライン辞書フォールバック
- **API制限**: レート制限時の待機・再試行
- **不正入力**: 適切なエラーメッセージ表示

## 拡張性設計
- **プラグインシステム**: 機能追加のためのプラグインAPI
- **設定カスタマイズ**: YAML設定ファイルでの柔軟な動作変更
- **多言語対応**: 英日以外の言語ペアへの拡張可能性