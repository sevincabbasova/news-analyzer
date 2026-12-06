# FastAPI + uv — boş başlanğıc layihəsi

Minimal FastAPI layihəsi. Paketlər `pyproject.toml` faylında idarə olunur, `uv` isə mühiti və asılılıqları idarə edir.

## 1. uv quraşdırılıb-quraşdırılmadığını yoxla

```powershell
uv --version
```

Əgər `uv` yoxdursa, rəsmi quraşdırma təlimatına bax: https://docs.astral.sh/uv/getting-started/installation/

## 2. Asılılıqları quraşdır və virtual mühit yarat

Layihə qovluğunda terminal aç:

```powershell
uv sync
```

Bu əmr `.venv` virtual mühitini yaradır, `pyproject.toml`-dakı paketləri quraşdırır və `uv.lock` faylını yaradır.

## 3. Serveri başlat

```powershell
uv run uvicorn main:app --reload
```

Sonra brauzerdə aç:

- http://127.0.0.1:8000 — əsas endpoint
- http://127.0.0.1:8000/docs — interaktiv API sənədləri
- http://127.0.0.1:8000/health — health yoxlaması

## Fayllar

- `main.py` — FastAPI tətbiqinin kodu.
- `pyproject.toml` — layihə məlumatları və paket siyahısı.
- `uv.lock` — `uv sync` işlədiləndə yaranan dəqiq paket versiyaları.
- `.python-version` — layihə üçün seçilmiş Python versiyası.
- `.venv/` — uv-nin yaratdığı virtual mühit; Git-ə əlavə edilmir.

## Faydalı əmrlər

```powershell
uv add httpx          # layihəyə əsas paket əlavə edir
uv add --dev pytest   # inkişaf/test paketi əlavə edir
uv remove httpx       # paketi silir
uv run python --version
uv run ruff check .
```
