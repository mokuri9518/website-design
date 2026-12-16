#!/bin/bash
# ==============================================================================
# Codespaces 專案快速建置腳本 (遵循 /12-16 與 .venv 結構規範)
# 用法: bash setup.sh [資料夾名稱，預設為 12-16]
# ==============================================================================

PROJECT_DIR=${1:-"12-16"}
APP_DIR="$PROJECT_DIR/hotel_backend"

echo "🚀 [1/5] 安裝與啟動 PostgreSQL 服務..."
if ! command -v psql &> /dev/null; then
    sudo apt-get update -qq && sudo apt-get install -y -qq postgresql postgresql-contrib libpq-dev
fi

# 設定本機免密碼登入 (trust) 並重啟服務
PG_HBA=$(find /etc/postgresql -name "pg_hba.conf" | head -n 1)
if [ -n "$PG_HBA" ]; then
    sudo sed -i 's/scram-sha-256/trust/g; s/md5/trust/g; s/peer/trust/g' "$PG_HBA"
fi
sudo service postgresql restart

echo "🗄️ [2/5] 建立資料庫 my_hotel..."
psql -U postgres -tc "SELECT 1 FROM pg_database WHERE datname = 'my_hotel'" | grep -q 1 || psql -U postgres -c "CREATE DATABASE my_hotel;"

echo "📁 [3/5] 建立標準專案目錄結構 ($APP_DIR)..."
mkdir -p "$APP_DIR/static" "$APP_DIR/templates/layout"

cat << 'REQ' > "$APP_DIR/requirements.txt"
Flask
Flask-SQLAlchemy
psycopg2-binary
REQ

echo "🐍 [4/5] 建立 .venv 虛擬環境並安裝 Python 套件..."
python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/python" -m pip install --upgrade pip -q
"$APP_DIR/.venv/bin/python" -m pip install -r "$APP_DIR/requirements.txt" -q

# 確保 .gitignore 排除 .venv 避免 git push 異常
if [ ! -f .gitignore ] || ! grep -q ".venv/" .gitignore; then
    echo -e "\n.venv/\n__pycache__/" >> .gitignore
fi

echo "🛠️ [5/5] 初始化資料庫資料表..."
if [ -f "$APP_DIR/app.py" ]; then
    (cd "$APP_DIR" && .venv/bin/python -c "from app import app, db; app.app_context().push(); db.create_all()")
    echo "✅ 建置與資料表初始化完成！"
else
    echo "⚠️ 已建立資料夾與 .venv，請放入 app.py 後執行建表。"
fi

echo "------------------------------------------------------------------"
echo "👉 啟動虛擬環境: source $APP_DIR/.venv/bin/activate"
echo "👉 啟動後端服務: $APP_DIR/.venv/bin/python $APP_DIR/app.py"
echo "------------------------------------------------------------------"
