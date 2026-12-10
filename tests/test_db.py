import sqlite3

import pytest

from flaskr.db import get_db
from flaskr.kunjungan import Kunjungan
from flaskr.pasien import buat_pasien
from flaskr.repository import SqliteKunjunganRepository


def test_get_close_db(app):
    with app.app_context():
        db = get_db()
        assert db is get_db()

    with pytest.raises(sqlite3.ProgrammingError) as e:
        db.execute("SELECT 1")

    assert "closed" in str(e.value)


def test_init_db_command(runner, monkeypatch):
    class Recorder:
        called = False

    def fake_init_db():
        Recorder.called = True

    monkeypatch.setattr("flaskr.db.init_db", fake_init_db)
    result = runner.invoke(args=["init-db"])
    assert "Initialized" in result.output
    assert Recorder.called

def test_repo_semua_dan_ambil(app):
    with app.app_context():
        repo = SqliteKunjunganRepository(get_db())
        assert [k.pasien.nama for k in repo.semua()] == ["Andi", "Sari"]
        assert repo.ambil(1).keluhan == "Nyeri dada"
        assert repo.ambil(99) is None


def test_repo_tambah_mengisi_id(app):
    with app.app_context():
        repo = SqliteKunjunganRepository(get_db())
        k = Kunjungan(buat_pasien("Budi", 45, "L"), "Luka", 1, nomor_antrean=3)
        repo.tambah(k)
        assert k.id == 3 and k.pasien.id == 3
        assert repo.ambil(3).pasien.nama == "Budi"


def test_repo_perbarui(app):
    with app.app_context():
        repo = SqliteKunjunganRepository(get_db())
        k = repo.ambil(1)
        k.panggil()
        repo.perbarui(k)
        assert repo.ambil(1).status == Kunjungan.DIPERIKSA


def test_indeks_status_ada(app):
    with app.app_context():
        rows = get_db().execute("PRAGMA index_list(kunjungan)").fetchall()
        assert "idx_kunjungan_status" in {r["name"] for r in rows}