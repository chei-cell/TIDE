import json
import os
import tomllib

import requests

import cadangan

PENGATURAN_AWAL = {
    "GEMINI_API_KEY": "",                         
    "GEMINI_MODEL": "gemini-2.5-flash",           
    "GEMINI_TIMEOUT": 60, 
    "LOKAL_URL": "http://127.0.0.1:8888/v1",    
    "LOKAL_MODEL": "Qwen3.5-4B-Q8_0",      
    "LOKAL_API_KEY": "",                          
    "LOKAL_TIMEOUT": 180,   
    "LOKAL_MAKS_TOKEN": 700,                 
}

NAMA_GEMINI = "Gemini"
NAMA_QWEN = "Qwen 3.5-4B lokal"
NAMA_CADANGAN = "Aturan (tanpa AI)"

ATURAN = ("Kamu asisten penjadwal kegiatan harian aplikasi TIDE. Jawab dalam bahasa Indonesia sehari-hari, "
          "singkat dan praktis. Gunakan HANYA data yang diberikan. Jangan mengubah jam pada jadwal, "
          "karena jadwal sudah dihitung oleh aplikasi.")

ATURAN_CHAT = ("Kamu chatbot cuaca aplikasi TIDE. Jawab pertanyaan pengguna dalam bahasa Indonesia sehari-hari, "
               "singkat (maksimal 5 kalimat atau poin), berdasarkan DATA cuaca per jam, ringkasan cuaca, dan jadwal "
               "kegiatan pengguna pada hari itu. Pertanyaan boleh tentang apa saja yang berkaitan dengan cuaca hari "
               "itu: hujan, suhu, panas terik, UV, angin, kualitas udara, matahari terbit/terbenam, pakaian yang "
               "cocok, perlu payung atau tidak, kegiatan yang cocok di jam tertentu, atau jadwal. Jika jawabannya "
               "tidak ada di data, katakan terus terang bahwa datanya tidak tersedia, jangan mengarang. Tolak "
               "dengan sopan pertanyaan yang tidak berkaitan dengan cuaca atau jadwal hari itu.")
MAKS_RIWAYAT_CHAT = 6      

FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE_SECRETS = os.path.join(FOLDER, ".streamlit", "secrets.toml")

def cari_file_secrets():
    if os.path.exists(FILE_SECRETS):
        return FILE_SECRETS
    return None


def baca_file_secrets():
    path = cari_file_secrets()
    if path is None:
        return {}
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def baca_pengaturan(nama):
    isi = baca_file_secrets()
    return isi.get(nama, PENGATURAN_AWAL[nama])


def bersihkan_jawaban(teks):
    if "</think>" in teks:
        teks = teks.split("</think>")[-1]
    return teks.replace("<think>", "").strip()


def header_lokal():
    key = str(baca_pengaturan("LOKAL_API_KEY")).strip()
    if key:
        return {"Authorization": "Bearer " + key}
    return {}


def server_lokal_siap():
    url = str(baca_pengaturan("LOKAL_URL")).rstrip("/") + "/models"
    try:
        return requests.get(url, headers=header_lokal(), timeout=3).status_code == 200
    except requests.exceptions.RequestException:
        return False


def kirim_pesan_qwen(pesan):
    alamat = str(baca_pengaturan("LOKAL_URL")).rstrip("/")
    url = alamat + "/chat/completions"
    isi = {
        "model": baca_pengaturan("LOKAL_MODEL"),
        "messages": pesan,
        "temperature": 0.7,
        "top_p": 0.8,
        "top_k": 20,
        "min_p": 0.0,
        "presence_penalty": 1.5,
        "max_tokens": int(baca_pengaturan("LOKAL_MAKS_TOKEN")),
        "chat_template_kwargs": {"enable_thinking": False},
    }
    try:
        jawaban = requests.post(url, json=isi, headers=header_lokal(),
                                timeout=float(baca_pengaturan("LOKAL_TIMEOUT")))
    except requests.exceptions.ConnectionError:
        raise ValueError(f"Server Qwen lokal tidak bisa dihubungi di {alamat}. Nyalakan Unsloth Studio, pilih model "
                         "Qwen, dan pastikan LOKAL_URL di .streamlit/secrets.toml sama dengan alamat Studio.")
    except requests.exceptions.Timeout:
        raise ValueError("Qwen lokal terlalu lama menjawab. Naikkan LOKAL_TIMEOUT atau kecilkan LOKAL_MAKS_TOKEN.")
    if jawaban.status_code in (401, 403):
        raise ValueError("Server menolak API key. Cek LOKAL_API_KEY (Unsloth Studio: Settings > API).")
    if jawaban.status_code != 200:
        raise ValueError(f"Server Qwen menolak permintaan (kode {jawaban.status_code}). Cek LOKAL_MODEL "
                         f"(sekarang: {baca_pengaturan('LOKAL_MODEL')}). Isi server: {jawaban.text[:200]}")
    try:
        teks = jawaban.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        raise ValueError("Jawaban server Qwen tidak bisa dibaca.")
    teks = bersihkan_jawaban(teks or "")
    if not teks:
        raise ValueError("Qwen tidak memberi jawaban.")
    return teks


def panggil_qwen(prompt):
    return kirim_pesan_qwen([{"role": "system", "content": ATURAN}, {"role": "user", "content": prompt}])


GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/"


def gemini_siap():
    return str(baca_pengaturan("GEMINI_API_KEY")).strip() != ""


def ubah_ke_format_gemini(pesan):
    sistem = []
    contents = []
    for p in pesan:
        if p["role"] == "system":
            sistem.append(p["content"])
        else:
            role = "model" if p["role"] == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": p["content"]}]})
    return "\n\n".join(sistem), contents


def kirim_pesan_gemini(pesan):
    key = str(baca_pengaturan("GEMINI_API_KEY")).strip()
    if not key:
        raise ValueError("GEMINI_API_KEY belum diisi di .streamlit/secrets.toml.")
    model = baca_pengaturan("GEMINI_MODEL")
    sistem, contents = ubah_ke_format_gemini(pesan)
    isi = {"contents": contents, "generationConfig": {"temperature": 0.7}}
    if sistem:
        isi["system_instruction"] = {"parts": [{"text": sistem}]}
    try:
        jawaban = requests.post(GEMINI_URL + f"{model}:generateContent", json=isi,
                                headers={"x-goog-api-key": key},
                                timeout=float(baca_pengaturan("GEMINI_TIMEOUT")))
    except requests.exceptions.Timeout:
        raise ValueError("Gemini terlalu lama menjawab.")
    except requests.exceptions.RequestException:
        raise ValueError("Gemini tidak bisa dihubungi. Cek koneksi internet.")
    if jawaban.status_code == 429:
        raise ValueError("Batas pemakaian (limit) Gemini habis. Tunggu sebentar atau coba lagi besok.")
    if jawaban.status_code in (400, 401, 403) and "API key" in jawaban.text:
        raise ValueError("Gemini menolak API key. Cek GEMINI_API_KEY di .streamlit/secrets.toml.")
    if jawaban.status_code == 404:
        raise ValueError(f"Model Gemini '{model}' tidak ditemukan. Cek GEMINI_MODEL.")
    if jawaban.status_code != 200:
        raise ValueError(f"Gemini menolak permintaan (kode {jawaban.status_code}).")
    try:
        bagian_teks = jawaban.json()["candidates"][0]["content"]["parts"]
        teks = "".join(b.get("text", "") for b in bagian_teks)
    except (ValueError, KeyError, IndexError, TypeError):
        raise ValueError("Jawaban Gemini tidak bisa dibaca.")
    if not teks.strip():
        raise ValueError("Gemini tidak memberi jawaban.")
    return teks.strip()


def minta_ai(pesan):
    alasan = []
    try:
        return kirim_pesan_gemini(pesan), NAMA_GEMINI, ""
    except ValueError as e:
        alasan.append(f"{NAMA_GEMINI}: {e}")
    try:
        return kirim_pesan_qwen(pesan), NAMA_QWEN, " ".join(alasan)
    except ValueError as e:
        alasan.append(f"{NAMA_QWEN}: {e}")
    return None, NAMA_CADANGAN, " ".join(alasan)


def saran_ai(ringkasan):
    ringan = dict(ringkasan)
    ringan.pop("cuaca_per_jam", None)               
    data = json.dumps(ringan, ensure_ascii=False)
    tugas = ("1) Ringkas cuaca hari itu dalam 2 kalimat. "
             "2) Untuk setiap kegiatan di jadwal, jelaskan singkat kenapa jamnya cocok dan beri satu saran praktis "
             "(misalnya bawa jas hujan, pakai tabir surya, berangkat lebih awal). "
             "3) Jika ada kegiatan yang tidak terjadwal atau skornya buruk, beri saran pengganti. Maksimal 8 poin.")
    prompt = "DATA (JSON):\n" + data + "\n\nTUGAS: " + tugas
    teks, sumber, catatan = minta_ai([{"role": "system", "content": ATURAN}, {"role": "user", "content": prompt}])
    if teks is None:
        teks = cadangan.saran_cadangan(ringkasan)
    return teks, sumber, catatan


def tanya_ai(ringkasan, riwayat_chat, pertanyaan):
    data = json.dumps(ringkasan, ensure_ascii=False)
    sistem = ATURAN_CHAT + "\n\nDATA (JSON):\n" + data
    pesan = [{"role": "system", "content": sistem}]
    for p in riwayat_chat[-MAKS_RIWAYAT_CHAT:]:      
        pesan.append({"role": p["role"], "content": p["content"]})
    pesan.append({"role": "user", "content": pertanyaan})
    teks, sumber, catatan = minta_ai(pesan)
    if teks is None:
        teks = cadangan.jawab_aturan(ringkasan, pertanyaan)
    return teks, sumber, catatan
