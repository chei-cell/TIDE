def saran_cadangan(ringkasan):
    c = ringkasan["ringkasan_cuaca"]
    baris = [f"- Cuaca {ringkasan['kota']}: umumnya {str(c['kondisi_umum']).lower()}, "
             f"suhu {c['suhu_min']}-{c['suhu_maks']} °C, peluang hujan maksimum {c['hujan_maks']}%."]
    for j in ringkasan["jadwal"]:
        baris.append("- " + j)
    if c["jam_rawan_hujan"]:
        baris.append(f"- Rawan hujan mulai sekitar {c['jam_rawan_hujan'][0]}: siapkan payung atau jas hujan.")
    if c["uv_maks"] is not None and c["uv_maks"] >= 8:
        baris.append(f"- UV tinggi sekitar {c['jam_uv_maks']}: pakai topi atau tabir surya jika keluar.")
    if c["pm25_rata2"] is not None and c["pm25_rata2"] >= 35:
        baris.append("- Kualitas udara kurang baik, kurangi aktivitas berat di luar ruangan.")
    for t in ringkasan["tidak_terjadwal"]:
        baris.append(f"- {t} belum mendapat tempat. Kurangi durasinya, perpanjang jam selesai, "
                     "atau pindahkan ke hari lain.")
    return "\n".join(baris)


KATA_KUNCI = {
    "hujan": "hujan", "payung": "hujan", "jas": "hujan", "basah": "hujan", "gerimis": "hujan",
    "suhu": "suhu", "panas": "suhu", "dingin": "suhu", "gerah": "suhu", "derajat": "suhu", "jaket": "suhu",
    "uv": "uv", "terik": "uv", "sunscreen": "uv", "sunblock": "uv", "tabir": "uv",
    "angin": "angin", "kencang": "angin",
    "udara": "udara", "masker": "udara", "polusi": "udara", "pm2.5": "udara", "asap": "udara",
    "terbit": "matahari", "terbenam": "matahari", "sunrise": "matahari", "sunset": "matahari",
    "jadwal": "jadwal", "kegiatan": "jadwal", "acara": "jadwal",
}


def jam_dari_pertanyaan(teks):
    kata = teks.lower().replace("?", " ").replace(",", " ").split()
    for i in range(len(kata)):
        k = kata[i]
        angka = k.replace(":", ".").split(".")[0]
        sebelum = kata[i - 1] if i > 0 else ""
        if angka.isdigit() and (sebelum in ("jam", "pukul") or ":" in k):
            jam = int(angka)
            sesudah = kata[i + 1] if i + 1 < len(kata) else ""
            if sesudah in ("sore", "malam") and jam < 12:
                jam += 12
            elif sesudah == "siang" and jam < 11:      
                jam += 12
            if 0 <= jam <= 23:
                return jam
    return None


def jawab_aturan(ringkasan, pertanyaan):
    teks = pertanyaan.lower()
    c = ringkasan["ringkasan_cuaca"]
    topik = []
    for kata, t in KATA_KUNCI.items():
        if kata in teks and t not in topik:
            topik.append(t)
    jawaban = []
    jam = jam_dari_pertanyaan(pertanyaan)
    if jam is not None and jam < len(ringkasan["cuaca_per_jam"]):
        jawaban.append("Cuaca jam " + ringkasan["cuaca_per_jam"][jam] + ".")
    for t in topik:
        if t == "hujan":
            if c["jam_rawan_hujan"]:
                jawaban.append(f"Rawan hujan pada jam {', '.join(c['jam_rawan_hujan'])} "
                               f"(peluang maks {c['hujan_maks']}%). Sebaiknya bawa payung atau jas hujan.")
            else:
                jawaban.append(f"Peluang hujan maksimum {c['hujan_maks']}%, kemungkinan kecil hujan.")
        elif t == "suhu":
            jawaban.append(f"Suhu {c['suhu_min']}-{c['suhu_maks']} °C, terasa paling panas {c['terasa_maks']} °C.")
        elif t == "uv":
            jawaban.append(f"UV maksimum {c['uv_maks']} sekitar jam {c['jam_uv_maks']}.")
        elif t == "angin":
            jawaban.append(f"Angin paling kencang {c['angin_maks']} km/jam.")
        elif t == "udara":
            if c["pm25_rata2"] is None:
                jawaban.append("Data kualitas udara (PM2.5) tidak tersedia untuk tanggal ini.")
            else:
                jawaban.append(f"PM2.5 rata-rata {c['pm25_rata2']} µg/m³"
                               + (", sebaiknya pakai masker." if c["pm25_rata2"] >= 35 else ", masih cukup baik."))
        elif t == "matahari":
            jawaban.append(f"Matahari terbit {c['matahari_terbit']} dan terbenam {c['matahari_terbenam']}.")
        elif t == "jadwal":
            if ringkasan["jadwal"]:
                jawaban.append("Jadwal Anda: " + "; ".join(ringkasan["jadwal"]) + ".")
            else:
                jawaban.append("Belum ada kegiatan yang terjadwal.")
    if not jawaban:
        jawaban.append("Maaf, AI sedang tidak tersedia dan pertanyaan ini belum bisa dijawab otomatis. "
                       "Coba tanyakan tentang hujan, suhu, UV, angin, udara, matahari terbit/terbenam, "
                       "jadwal, atau cuaca jam tertentu (misalnya 'jam 3 sore').")
    return " ".join(jawaban)