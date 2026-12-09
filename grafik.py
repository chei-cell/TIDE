import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  

from jadwal import teks_durasi 

BIRU = "#3F5AA6"          
MERAH_MUDA = "#E8788A"  
TEKS = "#22304F"
TEKS_PUDAR = "#5B6782"
LATAR = "#FFFBF0"
AREA_HARI = "#F3E9CC"    
WARNA_KEGIATAN = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
ABU = "#D8D2C2"         
DI_LUAR = "Di luar jadwal"


def gaya(ax):
    ax.set_facecolor(LATAR)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    for sisi in ["top", "right"]:
        ax.spines[sisi].set_visible(False)
    ax.tick_params(colors=TEKS_PUDAR)


def jam_desimal(teks):
    jam, menit = teks.split(":")
    return int(jam) + int(menit) / 60


def tampilkan(fig):
    import streamlit as st
    st.pyplot(fig)
    plt.close(fig)


def grafik_cuaca(hasil):
    per_jam = hasil["per_jam"]
    jam = [b["jam"] for b in per_jam]
    suhu = [b["suhu"] if b["suhu"] is not None else float("nan") for b in per_jam]
    hujan = [b["hujan"] if b["hujan"] is not None else float("nan") for b in per_jam]
    awal, akhir = jam_desimal(hasil["jam_mulai"]), jam_desimal(hasil["jam_selesai"])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 4.5), sharex=True)
    fig.patch.set_facecolor(LATAR)
    for ax in (ax1, ax2):
        ax.axvspan(awal, akhir, color=AREA_HARI, zorder=0)
    ax1.plot(jam, suhu, marker="o", markersize=4, linewidth=2, color=MERAH_MUDA)
    ax1.set_ylabel("Suhu (°C)", color=TEKS)
    ax1.set_title("Suhu dan peluang hujan per jam (arsiran = rentang jam hari Anda)", color=TEKS, loc="left")
    gaya(ax1)
    ax2.plot(jam, hujan, marker="o", markersize=4, linewidth=2, color=BIRU)
    ax2.set_ylabel("Peluang hujan (%)", color=TEKS)
    ax2.set_ylim(-5, 108)
    ax2.set_yticks(range(0, 101, 20))
    ax2.set_xlabel("Jam", color=TEKS)
    ax2.set_xticks(range(0, 25, 2))
    ax2.set_xlim(-0.5, 24)
    gaya(ax2)
    fig.tight_layout()
    return fig


def data_pie(hasil):
    total = jam_desimal(hasil["jam_selesai"]) * 60 - jam_desimal(hasil["jam_mulai"]) * 60
    data = []
    terpakai = 0
    for j in hasil["jadwal"]:
        data.append({"label": j["nama"], "menit": j["durasi_menit"], "jam": f"{j['mulai']}-{j['selesai']}"})
        terpakai += j["durasi_menit"]
    sisa = int(total - terpakai)
    if sisa > 0:
        data.append({"label": DI_LUAR, "menit": sisa, "jam": ""})
    return data


def grafik_pie(hasil):
    data = data_pie(hasil)
    nilai, warna, label = [], [], []
    nomor = 0
    for d in data:
        nilai.append(d["menit"])
        if d["label"] == DI_LUAR:
            warna.append(ABU)
        else:
            warna.append(WARNA_KEGIATAN[nomor % len(WARNA_KEGIATAN)])  
            nomor += 1
        label.append(f"{d['label'][:22]}\n{teks_durasi(d['menit'])}")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    fig.patch.set_facecolor(LATAR)
    potongan, _, _ = ax.pie(nilai, colors=warna, startangle=90, counterclock=False,
           autopct=lambda p: f"{p:.0f}%" if p >= 5 else "", pctdistance=0.72,
           wedgeprops={"edgecolor": LATAR, "linewidth": 2},
           textprops={"color": TEKS, "fontsize": 9})
    ax.legend(potongan, label, loc="center left", bbox_to_anchor=(1, 0.5),
              frameon=False, fontsize=9, labelcolor=TEKS)
    ax.set_title(f"Pembagian waktu {hasil['jam_mulai']}-{hasil['jam_selesai']}", color=TEKS, loc="left")
    ax.axis("equal")
    fig.tight_layout()
    return fig


def ke_png(fig):
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    buffer.seek(0)
    return buffer
