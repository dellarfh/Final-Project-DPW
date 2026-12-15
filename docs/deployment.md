# CI/CD dan Deployment

## Alur perubahan kode
1. Ubah kode, lalu `git commit` dan `git push`.
2. GitHub Actions (CI) menjalankan ruff dan pytest.
3. Bila lolos, CI membangun image Docker dan menguji DAG.
4. Bila semua hijau, deploy manual di komputer tujuan:

       git pull
       docker compose up --build -d

## Konfigurasi
Salin `.env.example` menjadi `.env` bila memakai webhook. File `.env` tidak di-commit.