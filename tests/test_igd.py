"""Tes halaman IGD (route + database sungguhan)."""
import pytest

from flaskr.db import get_db


def test_index(client, auth):
    response = client.get("/")
    assert response.headers["Location"] == "/auth/login"   # belum login

    auth.login()
    html = client.get("/").data.decode()
    assert "Antrean IGD" in html
    assert "Nyeri dada" in html
    # Sari (kuning) harus tampil sebelum Andi (hijau): urut prioritas
    assert html.index("Demam tinggi") < html.index("Nyeri dada")
    # Polymorphism terlihat di tampilan
    assert "Pasien Anak" in html and "Pasien Dewasa" in html


@pytest.mark.parametrize("path", ("/create", "/1/update", "/panggil", "/1/selesai"))
def test_login_required(client, path):
    response = client.post(path)
    assert response.headers["Location"] == "/auth/login"


def test_create(client, auth, app):
    auth.login()
    assert client.get("/create").status_code == 200
    client.post("/create", data={"nama": "budi", "umur": "45", "jenis_kelamin": "L",
                                 "keluhan": "Luka", "prioritas": "1"})
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(id) FROM kunjungan").fetchone()[0] == 3
        assert db.execute("SELECT nama FROM pasien WHERE id = 3").fetchone()[0] == "Budi"


@pytest.mark.parametrize(("data", "pesan"), (
    ({"nama": "x", "umur": "20", "jenis_kelamin": "L", "keluhan": "a", "prioritas": "1"}, "minimal 2"),
    ({"nama": "Rudi", "umur": "abc", "jenis_kelamin": "L", "keluhan": "a", "prioritas": "1"}, "angka"),
    ({"nama": "Rudi", "umur": "20", "jenis_kelamin": "L", "keluhan": " ", "prioritas": "1"}, "Keluhan"),
    ({"nama": "Rudi", "umur": "20", "jenis_kelamin": "L", "keluhan": "a", "prioritas": "9"}, "Prioritas"),
    ({"nama": "Andi", "umur": "30", "jenis_kelamin": "L", "keluhan": "a", "prioritas": "1"}, "kunjungan aktif"),
))
def test_create_validate(client, auth, data, pesan):
    auth.login()
    response = client.post("/create", data=data)
    assert pesan.encode() in response.data


def test_update(client, auth, app):
    auth.login()
    assert client.get("/1/update").status_code == 200
    client.post("/1/update", data={"nama": "Andi", "umur": "12", "jenis_kelamin": "L",
                                   "keluhan": "Sesak", "prioritas": "1"})
    html = client.get("/").data.decode()
    assert "Sesak" in html
    assert "Pasien Anak" in html          # umur 12 -> kategori ikut berubah


def test_update_404(client, auth):
    auth.login()
    assert client.get("/99/update").status_code == 404


def test_alur_panggil_selesai(client, auth):
    auth.login()
    client.post("/panggil")                          # yang dipanggil: Sari (prioritas 2)
    html = client.get("/").data.decode()
    assert "Sedang Diperiksa" in html
    client.post("/2/selesai", data={"diagnosis": "Demam berdarah"})
    assert "Demam berdarah" in client.get("/").data.decode()


def test_panggil_antrean_kosong(client, auth):
    auth.login()
    client.post("/panggil")
    client.post("/panggil")
    response = client.post("/panggil", follow_redirects=True)
    assert b"Antrean kosong." in response.data


def test_selesai_tanpa_dipanggil(client, auth):
    auth.login()
    response = client.post("/1/selesai", data={"diagnosis": "x"}, follow_redirects=True)
    assert b"harus berstatus DIPERIKSA" in response.data
