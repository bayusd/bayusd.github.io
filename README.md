# Website Gratis — Bayu

Website portofolio satu halaman (HTML + CSS murni, tanpa build step).
Siap deploy gratis ke GitHub Pages atau Cloudflare Pages.

## Isi paket

- `index.html` — halaman utama (layanan, karya, proses, kontak)
- `404.html` — halaman tidak ditemukan
- `favicon.svg`, `robots.txt`, `sitemap.xml` — pelengkap SEO
- `deploy-github.sh` — skrip deploy satu perintah ke GitHub Pages

## Deploy ke GitHub Pages (bayusd.github.io) — rekomendasi

Prasyarat terverifikasi 2 Des 2026: `gh` login sebagai `bayusd`,
root `https://bayusd.github.io/` masih 404 (kosong), demo proyek
seperti `/nyebrang/` live dan tidak terganggu oleh user site.

```bash
bash deploy-github.sh
```

Skrip membuat repo `bayusd/bayusd.github.io` (publik), push, mengaktifkan
Pages dari branch `main`, lalu menunggu status `built`. Hasil akhir:
https://bayusd.github.io/ dengan HTTPS otomatis.

## Deploy ke Cloudflare Pages (*.pages.dev)

Akun Cloudflare sudah connected. Buat project Pages (nama bebas,
mis. `jabrik78` → `jabrik78.pages.dev`), upload folder ini sebagai
direct upload, atau deploy dari repo GitHub di atas. Nama subdomain
baru terkonfirmasi tersedia saat project berhasil dibuat. Deploy
pertama mungkin meminta satu kali persetujuan scope tambahan.

## Upgrade ke domain sendiri nanti

Subdomain gratis tidak dimiliki sendiri. Bila nanti mau domain
`.com` sendiri: beli di registrar (Cloudflare Registrar menjual
sebesar biaya registry, tanpa markup), lalu:

- GitHub Pages: tambah file `CNAME` berisi domain + atur DNS
  (A record ke IP GitHub Pages / CNAME `www` ke `bayusd.github.io`).
- Cloudflare Pages: tambahkan custom domain di project, DNS otomatis.

Isi website tidak perlu berubah.
