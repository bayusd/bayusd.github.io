#!/usr/bin/env bash
# Deploy website-gratis ke GitHub Pages (bayusd.github.io).
# Jalankan HANYA setelah Boss menyetujui deploy. Idempotent: aman dijalankan ulang.
set -euo pipefail
cd "$(dirname "$0")"

REPO="bayusd/bayusd.github.io"
URL="https://bayusd.github.io/"

echo "== Cek login GitHub =="
gh auth status >/dev/null
LOGIN="$(gh api user --jq .login)"
[ "$LOGIN" = "bayusd" ] || { echo "Login bukan bayusd ($LOGIN), berhenti."; exit 1; }

echo "== Siapkan repo lokal =="
if [ ! -d .git ]; then git init -b main >/dev/null; fi
git add index.html 404.html favicon.svg robots.txt sitemap.xml README.md og.png
if ! git diff --cached --quiet; then
  git -c user.name="bayusd" -c user.email="353935841+bayusd@users.noreply.github.com" \
    commit -m "Website portofolio Bayu (GitHub Pages)" >/dev/null
  echo "Commit lokal dibuat."
else
  echo "Tidak ada perubahan untuk di-commit."
fi
git branch -M main

echo "== Buat repo GitHub bila belum ada =="
if gh repo view "$REPO" >/dev/null 2>&1; then
  echo "Repo $REPO sudah ada."
else
  gh repo create "$REPO" --public --description "Website portofolio Bayu — bayusd.github.io"
  echo "Repo $REPO dibuat."
fi

echo "== Push =="
git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$REPO.git"
git push -u origin main

echo "== Aktifkan GitHub Pages (branch main, root) =="
if gh api "repos/$REPO/pages" >/dev/null 2>&1; then
  echo "Pages sudah aktif."
else
  gh api -X POST "repos/$REPO/pages" -f "source[branch]=main" -f "source[path]=/" >/dev/null
  echo "Pages diaktifkan."
fi

echo "== Tunggu build selesai =="
for i in $(seq 1 30); do
  STATUS="$(gh api "repos/$REPO/pages" --jq .status 2>/dev/null || echo unknown)"
  echo "  status: $STATUS"
  [ "$STATUS" = "built" ] && break
  sleep 10
done

echo "== Hasil =="
gh api "repos/$REPO/pages" --jq '{status, html_url}'
echo "Website: $URL"
echo "Catatan: demo proyek (mis. /nyebrang/) tetap jalan — user site dan project site hidup berdampingan."
