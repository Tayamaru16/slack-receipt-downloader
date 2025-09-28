# Slack Receipt Downloader

SlackワークフローのCSVファイルから経費のレシート画像を一括ダウンロードし、画像付きExcelファイルを生成するPythonスクリプトです。

## 🚀 機能

- **SlackファイルAPIを使用**：Slackの正式APIを通じて確実にファイルをダウンロード
- **複数フォーマット対応**：PNG、JPG、JPEG、HEIC、PDF形式のレシート画像に対応
- **自動ファイル名生成**：日時、用途、金額からわかりやすいファイル名を自動生成
- **Excel出力**：画像プレビュー付きのExcelファイルを生成
- **エラーハンドリング**：アクセス失敗や削除済みファイルを適切に処理

## 📋 必要要件

- Python 3.7以上
- Slackユーザートークン（`files:read` 権限）

## 📦 インストール

1. このリポジトリをクローン：
```bash
git clone https://github.com/YOUR_USERNAME/slack-receipt-downloader.git
cd slack-receipt-downloader
```

2. 依存関係をインストール：
```bash
pip install -r requirements.txt
```

## 🔑 Slackトークンの取得

### 1. Slack Appの作成
1. [Slack API](https://api.slack.com/apps) にアクセス
2. **Create New App** → **From scratch** を選択
3. アプリ名（例：Receipt Downloader）とワークスペースを設定

### 2. 権限の設定
1. **OAuth & Permissions** ページへ移動
2. **User Token Scopes** セクションに以下を追加：
   - `files:read` - ファイル読み取り権限

### 3. アプリのインストール
1. **Install to Workspace** をクリック
2. 権限を確認して **Allow**

### 4. トークンの取得
- **User OAuth Token**（`xoxp-` で始まる）をコピー

⚠️ **重要**: ボットトークン（`xoxb-`）ではなく、ユーザートークン（`xoxp-`）を使用してください。

## 🛠️ 使用方法

### 基本的な使用方法

```bash
export SLACK_TOKEN=xoxp-your-token-here

python download_receipts_working.py \
    --input_csv "expenses.csv" \
    --receipt_col "レシート/領収書" \
    --out_dir "receipts" \
    --out_csv "expenses_with_images.csv" \
    --out_xlsx "expenses_with_images.xlsx"
```

### パラメータ説明

| パラメータ | 必須 | 説明 | デフォルト値 |
|-----------|------|------|-------------|
| `--input_csv` | ✅ | 入力CSVファイルのパス | - |
| `--receipt_col` | | レシートURL列名 | `レシート/領収書` |
| `--out_dir` | | ダウンロード先ディレクトリ | `receipts_working` |
| `--out_csv` | | 出力CSV名 | `expenses_with_images_working.csv` |
| `--out_xlsx` | | 出力Excel名 | `expenses_with_images_working.xlsx` |
| `--token` | | Slackトークン | 環境変数 `SLACK_TOKEN` |

### 実行例

```bash
# 環境変数でトークンを設定
export SLACK_TOKEN=xoxp-9308615631667-9359017661090-9601293304404-xxxxx

# スクリプト実行
python download_receipts_working.py \
    --input_csv "経費詳細.csv" \
    --receipt_col "レシート/領収書"
```

## 📊 出力ファイル

### 1. ダウンロードされた画像ファイル
- **場所**: `receipts_working/` フォルダ
- **命名規則**: `日時-用途-金額-連番.拡張子`
- **例**: `2025-09-22T15_53_01Z-移動費-300円-1.PNG`

### 2. CSV ファイル
- **ファイル名**: `expenses_with_images_working.csv`
- **追加列**: `receipt_local_paths` - ダウンロードされたファイル名

### 3. Excel ファイル（画像プレビュー付き）
- **ファイル名**: `expenses_with_images_working.xlsx`
- **機能**: 各行の最初のレシート画像をプレビュー表示

## 🔍 CSVフォーマット要件

入力CSVファイルは以下の列を含む必要があります：

| 列名 | 必須 | 説明 |
|------|------|------|
| レシート/領収書 | ✅ | SlackファイルのURL |
| Submission Timestamp | | 提出日時（ファイル名生成用） |
| 用途 | | 費用の用途（ファイル名生成用） |
| 金額 | | 金額（ファイル名生成用） |

### SlackファイルURLの例
```
https://stepai-workspace.slack.com/files/U099N6FBBUZ/F09GGSB7SR0/img_6161.png
```

## 🚨 トラブルシューティング

### よくある問題

#### 1. `Files API エラー: invalid_arguments`
- **原因**: 不正なAPIパラメータ
- **解決策**: スクリプトを最新版に更新してください

#### 2. `Files API エラー: file_not_found`
- **原因**: ファイルが削除されているか、アクセス権限がない
- **解決策**: Slack内でファイルの存在を確認し、必要に応じて権限を調整

#### 3. `❌ ダウンロードエラー`
- **原因**: ネットワークエラーやファイルアクセスの問題
- **解決策**: インターネット接続を確認し、数分後に再実行

#### 4. `invalid_auth` エラー
- **原因**: 無効なトークンまたは権限不足
- **解決策**: 
  - ユーザートークン（`xoxp-`）を使用しているか確認
  - `files:read` 権限が付与されているか確認

### デバッグモード

詳細なログを確認したい場合は、スクリプトの実行結果を確認してください。各ファイルの処理状況がリアルタイムで表示されます。

## 🔒 セキュリティ

- **トークンの管理**: Slackトークンは環境変数で管理し、コードに直接記述しないでください
- **ファイル権限**: ダウンロードされたファイルの権限設定に注意してください
- **公開リポジトリ**: トークンを含むファイルをGitで管理しないよう注意してください

## 🤝 コントリビューション

バグ報告や機能改善の提案は Issue または Pull Request でお願いします。

## 📄 ライセンス

MIT License

## 🎯 使用ケース

- **経費精算**: Slackワークフローで収集した経費データの画像整理
- **レシート管理**: レシート画像の自動ダウンロードと整理
- **監査対応**: 画像付きExcelファイルでの経費データ提出

---

**注意**: このツールはSlackの利用規約に従って使用してください。大量のファイルを短時間でダウンロードする場合は、レート制限にご注意ください。