# -*- coding: utf-8 -*-
"""
download_receipts_working.py

Slack Files APIを使って正しいダウンロードURLを取得し、レシート画像を実際にダウンロードするスクリプト
"""
import argparse
import os
import re
import sys
import time
from pathlib import Path
import mimetypes
import requests
import pandas as pd

try:
    import xlsxwriter
except Exception:
    xlsxwriter = None

def slugify(value, maxlen=60):
    s = str(value or "").strip()
    s = re.sub(r"[\s/\\:;|]+", "_", s)
    s = re.sub(r"[^\w\-\._]", "", s)
    if maxlen:
        s = s[:maxlen]
    return s or "item"

def extract_slack_file_id(url):
    """SlackファイルURLからファイルIDを抽出"""
    m = re.search(r"/(F[A-Z0-9]+)(?:/|$)", url)
    return m.group(1) if m else None

def get_slack_download_url(file_id, token):
    """Slack Files APIを使って実際のダウンロードURLとファイル情報を取得"""
    api_url = "https://slack.com/api/files.info"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"file": file_id}
    
    try:
        response = requests.get(api_url, headers=headers, params=params, timeout=30)
        data = response.json()
        
        if data.get("ok"):
            file_info = data.get("file", {})
            download_url = file_info.get("url_private_download")
            filename = file_info.get("name", "unknown")
            mimetype = file_info.get("mimetype", "")
            size = file_info.get("size", 0)
            
            print(f"  📋 ファイル情報: {filename} ({mimetype}, {size} bytes)")
            return download_url, filename, mimetype
        else:
            error = data.get("error", "unknown")
            print(f"  ❌ Files API エラー: {error}")
            return None, None, None
    except Exception as e:
        print(f"  ❌ API 接続エラー: {e}")
        return None, None, None

def download_file(url, dest_path, token, timeout=30):
    """実際にファイルをダウンロード"""
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        with requests.get(url, headers=headers, timeout=timeout, stream=True) as response:
            response.raise_for_status()
            
            # ディレクトリを作成
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            
            # ファイルを保存
            with open(dest_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            return True
    except Exception as e:
        print(f"  ❌ ダウンロードエラー: {e}")
        return False

def parse_links(cell):
    """セルからURLを抽出"""
    if pd.isna(cell):
        return []
    s = str(cell).strip()
    # Slackの「<url|text>」装飾を外す
    s = re.sub(r'<([^>|]+)(?:\|[^>]+)?>', r'\1', s)
    # URLを抽出
    urls = re.findall(r'https://[^\s,]+', s)
    return urls

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input_csv", required=True)
    ap.add_argument("--receipt_col", default="レシート/領収書")
    ap.add_argument("--out_dir", default="receipts_working")
    ap.add_argument("--out_csv", default="expenses_with_images_working.csv")
    ap.add_argument("--out_xlsx", default="expenses_with_images_working.xlsx")
    ap.add_argument("--token", default=os.getenv("SLACK_TOKEN"), help="Slackユーザートークン")
    args = ap.parse_args()

    if not args.token:
        print("❌ Slackトークンが必要です。環境変数 SLACK_TOKEN を設定するか --token で指定してください。")
        return

    # CSVを読み込み
    df = pd.read_csv(args.input_csv, encoding="utf-8-sig")
    print(f"📊 CSVファイル読み込み完了: {len(df)}行")

    # 出力ディレクトリを作成
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 列名を推定
    date_col = "Submission Timestamp" if "Submission Timestamp" in df.columns else None
    purpose_col = "用途" if "用途" in df.columns else None
    amount_col = "金額" if "金額" in df.columns else None

    local_paths_col = []
    download_count = 0

    print(f"🔍 レシート列: {args.receipt_col}")
    print("=" * 50)

    for idx, row in df.iterrows():
        print(f"行 {idx + 1}: ", end="")
        
        # レシートURLを抽出
        receipt_cell = row.get(args.receipt_col, "")
        urls = parse_links(receipt_cell)
        
        if not urls:
            print("レシートなし")
            local_paths_col.append("")
            continue

        saved_files = []
        
        for j, url in enumerate(urls):
            print(f"\n  🔗 URL {j+1}: {url}")
            
            # SlackファイルIDを抽出
            file_id = extract_slack_file_id(url)
            if not file_id:
                print(f"  ⚠️  Slackファイル以外: スキップ")
                continue

            print(f"  🆔 ファイルID: {file_id}")
            
            # ダウンロードURLを取得
            download_url, filename, mimetype = get_slack_download_url(file_id, args.token)
            if not download_url:
                continue

            # 保存ファイル名を生成
            base_parts = []
            if date_col and row.get(date_col):
                base_parts.append(slugify(row.get(date_col)))
            if purpose_col and row.get(purpose_col):
                base_parts.append(slugify(row.get(purpose_col)))
            if amount_col and row.get(amount_col):
                base_parts.append(slugify(row.get(amount_col)))
            
            base_name = "-".join(base_parts) or f"row{idx+1}"
            
            # 元のファイル名から拡張子を取得
            _, ext = os.path.splitext(filename)
            if not ext:
                ext = mimetypes.guess_extension(mimetype) or ".bin"
            
            save_filename = f"{base_name}-{j+1}{ext}"
            dest_path = out_dir / save_filename
            
            print(f"  💾 保存先: {save_filename}")
            
            # ダウンロード実行
            if download_file(download_url, dest_path, args.token):
                saved_files.append(save_filename)
                download_count += 1
                print(f"  ✅ ダウンロード成功!")
            else:
                print(f"  ❌ ダウンロード失敗")

        local_paths_col.append("; ".join(saved_files))
        if not saved_files:
            print("ダウンロード失敗")

    # 結果をCSVに保存
    df["receipt_local_paths"] = local_paths_col
    df.to_csv(args.out_csv, index=False, encoding="utf-8-sig")
    
    print("=" * 50)
    print(f"🎉 処理完了!")
    print(f"📁 ダウンロード済みファイル: {download_count}件")
    print(f"📄 CSV出力: {args.out_csv}")
    print(f"📂 画像ディレクトリ: {args.out_dir}")

    # Excelファイル生成（オプション）
    if xlsxwriter and download_count > 0:
        print(f"📊 Excel生成中...")
        create_excel_with_images(df, local_paths_col, out_dir, args.out_xlsx)
        print(f"📊 Excel出力: {args.out_xlsx}")

def create_excel_with_images(df, local_paths_col, image_dir, excel_path):
    """画像付きExcelファイルを作成"""
    workbook = xlsxwriter.Workbook(excel_path)
    ws = workbook.add_worksheet("expenses")
    
    # ヘッダを書き込み
    headers = list(df.columns) + ["image_preview"]
    for col, header in enumerate(headers):
        ws.write(0, col, header)
    
    # 画像列の幅を設定
    img_col = len(headers) - 1
    ws.set_column(img_col, img_col, 30)
    
    # データ行を処理
    for row_idx, (df_idx, record) in enumerate(df.iterrows(), 1):
        # 通常のデータを書き込み
        for col_idx, header in enumerate(df.columns):
            value = record[header]
            ws.write(row_idx, col_idx, "" if pd.isna(value) else str(value))
        
        # 画像を挿入
        local_paths = local_paths_col[df_idx]
        if local_paths:
            first_image = local_paths.split(";")[0].strip()
            if first_image:
                image_path = image_dir / first_image
                if image_path.exists() and image_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.gif', '.bmp']:
                    ws.set_row(row_idx, 120)
                    ws.insert_image(row_idx, img_col, str(image_path), {
                        'x_scale': 0.3, 'y_scale': 0.3,
                        'x_offset': 5, 'y_offset': 5
                    })
    
    workbook.close()

if __name__ == "__main__":
    main()