from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dashboard Deteksi Dini Status Diabetes", page_icon="🩺", layout="wide")

TEAL, ORANGE, RED, BIRU = "#0B3B4A", "#F5A623", "#DB5753", "#3D96A7"
STATUS = ["Tidak Diabetes", "Prediabetes", "Diabetes"]
WARNA = [BIRU, ORANGE, RED]
UMUR = ["< 40 tahun", "40 - 49 tahun", "50 - 59 tahun", "60+ tahun"]
FITUR = ["age", "urea", "cr", "chol", "tg", "hdl", "ldl", "vldl", "bmi"]

st.markdown(f"""<style>
:root{{--teal:{TEAL};--orange:{ORANGE};--surface:#FFFFFF;--muted:#73878E}}
.stApp{{background:linear-gradient(135deg,#F4F8F8 0%,#EDF4F5 55%,#F8FAF9 100%);font-family:"Segoe UI",Inter,-apple-system,BlinkMacSystemFont,sans-serif}}
.block-container{{padding-top:2.2rem;padding-bottom:3rem;max-width:1240px}}
[data-testid=stAppDeployButton],.stAppDeployButton,[data-testid=stToolbar],footer{{display:none}}
header[data-testid=stHeader]{{background:transparent;height:0}}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label,.stApp li{{color:{TEAL}}}
section[data-testid=stSidebar]{{background:rgba(255,255,255,.96);border-right:1px solid #DDE8EA}}
section[data-testid=stSidebar] > div{{padding-top:1.4rem}}
.sidebar-brand{{margin:0 0 22px;padding:16px;border-radius:16px;background:linear-gradient(135deg,{TEAL},#176777);color:white;box-shadow:0 10px 24px rgba(11,59,74,.16)}}
.sidebar-brand strong{{display:block;font-size:1.05rem;color:white}}
.sidebar-brand span{{display:block;margin-top:4px;font-size:.78rem;color:#D9ECEF}}
.sidebar-label{{font-size:.72rem;text-transform:uppercase;letter-spacing:.12em;color:#789096;font-weight:800;margin:0 0 8px}}
.hd{{position:relative;overflow:hidden;border:1px solid #DFEAE9;border-radius:20px;padding:24px 28px;margin-bottom:20px;background:rgba(255,255,255,.92);box-shadow:0 10px 30px rgba(11,59,74,.07)}}
.hd:after{{content:"";position:absolute;right:-55px;top:-75px;width:210px;height:210px;border-radius:50%;background:linear-gradient(135deg,rgba(61,150,167,.18),rgba(245,166,35,.12))}}
.hd h1{{position:relative;z-index:1;font-size:2.15rem;letter-spacing:-.035em;margin:0;padding:0;font-weight:800}}
.hd p{{position:relative;z-index:1;margin:7px 0 0;color:#657C82;font-size:.92rem}}
.k{{position:relative;overflow:hidden;background:#fff;border:1px solid #E3ECEC;border-radius:16px;padding:17px 18px 16px;
   box-shadow:0 8px 22px rgba(11,59,74,.06);min-height:138px;transition:transform .18s ease,box-shadow .18s ease}}
.k:before{{content:"";position:absolute;left:0;top:0;width:100%;height:4px;background:var(--accent,{ORANGE})}}
.k:hover{{transform:translateY(-3px);box-shadow:0 13px 28px rgba(11,59,74,.10)}}
.k span{{display:block;font-size:.78rem;font-weight:700;text-transform:uppercase;letter-spacing:.035em;color:#71858A;line-height:1.35}}
.k b{{display:block;font-size:2rem;letter-spacing:-.03em;line-height:1.15;color:{TEAL};margin-top:9px}}
.k small{{display:block;font-size:.78rem;color:#7B8C90;margin-top:5px}}
.sec{{display:flex;align-items:center;gap:9px;font-size:1.02rem;font-weight:800;color:{TEAL};margin:26px 0 10px}}
.sec:before{{content:"";width:4px;height:18px;border-radius:99px;background:{ORANGE}}}
.cat{{font-size:.82rem;color:#75898D;margin:-2px 0 10px}}
.info{{background:linear-gradient(135deg,#FFFFFF,#F7FBFB);border:1px solid #DFEAE9;border-left:5px solid {ORANGE};border-radius:15px;padding:16px 18px;margin:6px 0 14px;box-shadow:0 7px 20px rgba(11,59,74,.05);color:{TEAL};line-height:1.65}}
.stTabs [data-baseweb="tab-list"]{{gap:8px;background:#EAF1F1;padding:5px;border-radius:14px}}
.stTabs [data-baseweb="tab"]{{height:auto;padding:10px 16px;border-radius:10px;color:#668087}}
.stTabs [aria-selected="true"]{{background:white;color:{TEAL}!important;box-shadow:0 3px 12px rgba(11,59,74,.08)}}
.stTabs [data-baseweb="tab-highlight"]{{display:none}}
.stTabs [data-baseweb="tab-border"]{{display:none}}
[data-testid=stVerticalBlock]{{gap:.7rem}}
.stAlert{{border-radius:12px;border:none}}
div[data-testid=stFileUploader]{{border-radius:14px}}
[data-testid=stDataFrame],[data-testid=stArrowVegaLiteChart]{{background:white;border:1px solid #E4ECEC;border-radius:16px;padding:8px;box-shadow:0 6px 18px rgba(11,59,74,.04)}}
div[data-baseweb=select] > div{{border-radius:10px!important;border-color:#D5E2E3!important;background:white!important}}
section[data-testid=stSidebar] .stButton button{{border-radius:10px}}
</style>""", unsafe_allow_html=True)


@st.cache_data
def baca(sumber):
    return pd.read_csv(sumber, na_values=["NULL"])


WAJIB = ["kelas_key", "status", "kelompok_umur", "gender", "treatment"] + FITUR


def muat():
    folder = Path(__file__).parent
    for berkas in sorted(folder.glob("db_diabetes*.csv")):
        try:
            d = baca(str(berkas))
        except Exception:
            continue          # mis. ekspor lima tabel sekaligus, tidak bisa dibaca sebagai satu tabel
        if set(WAJIB) <= set(d.columns):
            return d
    st.error(f"Tidak ada file data yang cocok di folder: {folder}. Letakkan db_diabetes.csv "
             "(atau db_diabetes_1.csv) hasil ekspor SATU tabel gabungan di folder ini, atau unggah di bawah. "
             "Ekspor seluruh database (lima tabel dalam satu file) tidak bisa dipakai.")
    up = st.file_uploader("Unggah file CSV", type="csv")
    if up is None:
        st.stop()
    try:
        d = baca(up)
    except Exception:
        st.error("File ini tidak bisa dibaca sebagai satu tabel.")
        st.stop()
    if not set(WAJIB) <= set(d.columns):
        st.error("Kolom file ini tidak lengkap (perlu kelas_key, status, kelompok_umur, gender, treatment, dan kolom lab).")
        st.stop()
    return d


@st.cache_data
def model_rf(d):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.metrics import confusion_matrix
    from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, cross_val_predict, cross_val_score
    from sklearn.pipeline import make_pipeline

    m = make_pipeline(SimpleImputer(strategy="median"),
                      RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
                                             class_weight="balanced_subsample", random_state=42, n_jobs=-1))
    X, y = d[FITUR], d["kelas_key"]
    f1 = cross_val_score(m, X, y, cv=RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=42),
                         scoring="f1_macro").mean()
    p = cross_val_predict(m, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=42))
    return f1, confusion_matrix(y, p, labels=[1, 2, 3])


def koma(teks):
    return str(teks).replace(".", ",")


def persen(x):
    return koma(f"{x * 100:.1f}%")


def kartu(judul, nilai, ket, warna=ORANGE):
    return (f'<div class="k" style="--accent:{warna}"><span>{judul}</span>'
            f'<b>{nilai}</b><small>{ket}</small></div>')


def baris(daftar):
    for kol, isi in zip(st.columns(len(daftar)), daftar):
        kol.markdown(kartu(*isi), unsafe_allow_html=True)


def batang(df, x, y, label, horizontal=False, warna=None, tinggi=280):
    lebar = df[y].max() * 1.3 if len(df) and df[y].max() > 0 else 1
    skala = alt.Scale(domain=[0, lebar])
    if horizontal:
        b = alt.Chart(df).encode(y=alt.Y(f"{x}:N", sort=None, title=None, axis=alt.Axis(labelLimit=260)))
        mark, kx = b.mark_bar(), alt.X(f"{y}:Q", title=None, scale=skala, axis=None)
        teks = b.mark_text(align="left", dx=5, color=TEAL, fontWeight="bold", fontSize=14).encode(x=kx, text=f"{label}:N")
    else:
        b = alt.Chart(df).encode(x=alt.X(f"{x}:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)))
        mark, kx = b.mark_bar(), alt.Y(f"{y}:Q", title=None, scale=skala, axis=None)
        teks = b.mark_text(dy=-8, color=TEAL, fontWeight="bold", fontSize=14).encode(y=kx, text=f"{label}:N")
    enc = {("y" if not horizontal else "x"): kx}
    if warna:
        enc["color"] = alt.Color(f"{x}:N", scale=alt.Scale(domain=STATUS, range=WARNA), legend=None)
    else:
        enc["color"] = alt.value(TEAL)
    return (mark.encode(**enc) + teks).properties(height=tinggi).configure(
        background="#FFFFFF",
        padding={"left": 8, "top": 8, "right": 8, "bottom": 8},
        font="Segoe UI"
    ).configure_view(strokeWidth=0).configure_axis(
        labelFontSize=13,
        labelColor="#668087",
        titleColor="#668087",
        grid=False,
        domain=False,
        ticks=False
    )


d = muat()
total = len(d)

st.markdown(f'<div class="hd"><h1>Deteksi Dini Status Diabetes</h1>'
            f'<p>Dashboard analitik pasien &nbsp;•&nbsp; {total} data pemeriksaan tersedia</p></div>',
            unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="sidebar-brand"><strong>DWBI Health Analytics</strong><span>Monitoring & prediksi diabetes</span></div>',
                unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">Filter dashboard</div>', unsafe_allow_html=True)
    u = st.selectbox("Kelompok usia", ["Semua"] + UMUR)
    g = st.selectbox("Jenis kelamin", ["Semua"] + sorted(d["gender"].dropna().unique()))
    s = st.selectbox("Status", ["Semua"] + STATUS)
    st.caption("Semua kartu dan grafik mengikuti filter, kecuali bagian prediksi.")

f = d.copy()
if u != "Semua":
    f = f[f["kelompok_umur"] == u]
if g != "Semua":
    f = f[f["gender"] == g]
if s != "Semua":
    f = f[f["status"] == s]
dm = f[f["kelas_key"] == 3]

tab1, tab2, tab3 = st.tabs(["Ringkasan dan KPI", "Profil pasien", "Prediksi (KPI 6)"])

with tab1:
    st.markdown('<div class="sec">Pasien sesuai filter</div>', unsafe_allow_html=True)
    if len(f):
        baris([("Jumlah pasien", f"{len(f)}", f"{persen(len(f) / total)} dari seluruh {total} pasien", TEAL),
               ("Rata-rata HbA1c", koma(f"{f['hba1c'].mean():.2f}"), "semua pasien pada filter ini", TEAL),
               ("Rata-rata BMI", koma(f"{f['bmi'].mean():.1f}"), "semua pasien pada filter ini", TEAL),
               ("Rata-rata usia", koma(f"{f['age'].mean():.1f}") + " tahun", "semua pasien pada filter ini", TEAL)])
    else:
        st.warning("Tidak ada pasien pada kombinasi filter ini. Ubah salah satu filter.")

    st.markdown('<div class="sec">Lima KPI kontrol diabetes</div>', unsafe_allow_html=True)
    n = len(dm)
    ada = n > 0
    baris([("KPI 1. Rata-rata HbA1c pasien diabetes", koma(f"{dm['hba1c'].mean():.2f}") if ada else "-", f"dari {n} pasien diabetes"),
           ("KPI 2. Diabetes terkontrol", persen((dm["hba1c"] < 7).mean()) if ada else "-", "HbA1c di bawah 7"),
           ("KPI 3. Diabetes kontrol buruk", persen((dm["hba1c"] > 9).mean()) if ada else "-", "HbA1c di atas 9"),
           ("KPI 4. Tingkat prediabetes", persen((f["kelas_key"] == 2).mean()) if len(f) else "-", f"dari {len(f)} pasien"),
           ("KPI 5. Obesitas pasien diabetes", persen((dm["bmi"] >= 30).mean()) if ada else "-", "BMI 30 ke atas")])
    if not ada:
        st.markdown('<p class="cat">Tidak ada pasien diabetes pada filter ini, jadi KPI 1, 2, 3, dan 5 '
                    '(yang hanya dihitung untuk pasien diabetes) tidak bisa dihitung. KPI 4 tetap tampil.</p>',
                    unsafe_allow_html=True)
    else:
        st.markdown('<p class="cat">KPI 1, 2, 3, dan 5 dihitung dari pasien diabetes. KPI 4 dari semua pasien pada filter.</p>',
                    unsafe_allow_html=True)

    st.markdown('<div class="sec">Jumlah pasien per status</div>', unsafe_allow_html=True)
    cs = f["status"].value_counts().reindex(STATUS).fillna(0).astype(int).rename_axis("status").reset_index(name="jumlah")
    cs["label"] = [f"{r.jumlah} ({persen(r.jumlah / len(f)) if len(f) else '0,0%'})" for r in cs.itertuples()]
    st.altair_chart(batang(cs, "status", "jumlah", "label", horizontal=True, warna=True, tinggi=170), width="stretch")

with tab2:
    a, b = st.columns(2)
    with a:
        grup, nama = (f, f"pasien {s}") if s in ("Tidak Diabetes", "Prediabetes") else (dm, "pasien diabetes")
        st.markdown(f'<div class="sec">Rata-rata HbA1c {nama} per kelompok usia</div>', unsafe_allow_html=True)
        hu = grup.groupby("kelompok_umur")["hba1c"].mean().reindex(UMUR).dropna().rename("hba1c").reset_index()
        if len(hu):
            hu["label"] = [koma(f"{v:.2f}") for v in hu["hba1c"]]
            st.altair_chart(batang(hu, "kelompok_umur", "hba1c", "label"), width="stretch")
        else:
            st.info("Tidak ada data pada filter ini.")
    with b:
        st.markdown('<div class="sec">Jumlah pasien per paket penanganan</div>', unsafe_allow_html=True)
        tr = f["treatment"].value_counts().rename_axis("treatment").reset_index(name="jumlah")
        if len(tr):
            tr["label"] = tr["jumlah"].astype(str)
            st.altair_chart(batang(tr, "treatment", "jumlah", "label", horizontal=True), width="stretch")
        else:
            st.info("Tidak ada data pada filter ini.")
    st.markdown('<div class="sec">Jumlah pasien per kelompok usia</div>', unsafe_allow_html=True)
    ku = f["kelompok_umur"].value_counts().reindex(UMUR).fillna(0).astype(int).rename_axis("usia").reset_index(name="jumlah")
    ku["label"] = ku["jumlah"].astype(str)
    st.altair_chart(batang(ku, "usia", "jumlah", "label", tinggi=220), width="stretch")

with tab3:
    st.markdown('<div class="info"><b>Apa itu KPI 6?</b><br>KPI 1 sampai 5 menghitung kondisi pasien yang sudah ada di data. '
                'KPI 6 mengukur <b>seberapa baik model komputer menebak status pasien</b> (Tidak Diabetes, Prediabetes, atau Diabetes) '
                'hanya dari usia, BMI, dan hasil lab selain HbA1c. Cara mengujinya: model belajar dari sebagian pasien, lalu menebak '
                'pasien lain yang belum pernah dilihatnya, dan tebakannya dicocokkan dengan status aslinya.</div>', unsafe_allow_html=True)
    with st.spinner("Melatih model, sekitar satu menit saat pertama kali dibuka..."):
        f1, cm = model_rf(d)
    st.markdown('<div class="sec">Hasil pengujian model Random Forest</div>', unsafe_allow_html=True)
    baris([("Skor keseluruhan (macro-F1)", koma(f"{f1:.2f}"), "skala 0 sampai 1; menebak asal Diabetes untuk semua pasien hanya 0,30", TEAL)]
          + [(f"Pasien {nm} yang berhasil dikenali", persen(cm[i, i] / cm[i].sum()), f"{cm[i, i]} dari {cm[i].sum()} pasien", w)
             for i, (nm, w) in enumerate(zip(STATUS, WARNA))])
    st.markdown('<div class="sec">Tebakan model dibandingkan status asli (confusion matrix)</div>', unsafe_allow_html=True)
    cmdf = pd.DataFrame(cm, index=STATUS, columns=STATUS).stack().rename_axis(["asli", "prediksi"]).reset_index(name="jumlah")
    dasar = alt.Chart(cmdf).encode(x=alt.X("prediksi:N", sort=STATUS, title="Tebakan model", axis=alt.Axis(labelAngle=0, labelFontSize=14, titleFontSize=13)),
                                   y=alt.Y("asli:N", sort=STATUS, title="Status asli", axis=alt.Axis(labelFontSize=14, titleFontSize=13)))
    benar = alt.datum.asli == alt.datum.prediksi
    peta = dasar.mark_rect(stroke="white", strokeWidth=3).encode(color=alt.condition(
        benar, alt.Color("jumlah:Q", scale=alt.Scale(range=["#9FC7D0", TEAL]), legend=None), alt.value("#F6D9D7")))
    isi = dasar.mark_text(fontSize=22, fontWeight="bold").encode(
        text="jumlah:Q", color=alt.condition(benar, alt.value("white"), alt.value(RED)))
    st.altair_chart((peta + isi).properties(height=280).configure_view(strokeWidth=0), width="stretch")
    st.markdown(f'<div class="info"><b>Cara membaca:</b> setiap baris adalah status asli pasien, setiap kolom adalah tebakan model. '
                f'Kotak <b>biru tua</b> di diagonal adalah tebakan yang benar, kotak <b>merah muda</b> adalah tebakan yang salah.<br>'
                f'<b>Contoh:</b> dari {cm[1].sum()} pasien Prediabetes, model mengenali {cm[1, 1]}, salah menebak {cm[1, 0]} sebagai '
                f'Tidak Diabetes, dan {cm[1, 2]} sebagai Diabetes. Prediabetes paling sulit dikenali karena datanya hanya {cm[1].sum()} pasien.</div>',
                unsafe_allow_html=True)
    st.markdown('<p class="cat">Angka berasal dari satu putaran validasi silang 5 lipatan dan tidak terpengaruh filter; '
                'selisih satu atau dua pasien antar komputer bisa terjadi. Model hanya alat bantu skrining, bukan pengganti diagnosis dokter.</p>',
                unsafe_allow_html=True)
