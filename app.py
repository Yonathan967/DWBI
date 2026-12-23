from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dashboard Deteksi Dini Status Diabetes", page_icon="🩺", layout="wide")

STATUS = ["Tidak Diabetes", "Prediabetes", "Diabetes"]
WARNA = {"Tidak Diabetes": "#3D96A7", "Prediabetes": "#F5A623", "Diabetes": "#DB5753"}
UMUR = ["< 40 tahun", "40 - 49 tahun", "50 - 59 tahun", "60+ tahun"]
FITUR = ["age", "urea", "cr", "chol", "tg", "hdl", "ldl", "vldl", "bmi"]
WAJIB = ["kelas_key", "status", "kelompok_umur", "gender", "treatment"] + FITUR
INK = "#0B3B4A"

st.markdown("""<style>
.stApp{background:#EEF4F5}
.block-container{max-width:1080px;padding:3.6rem 18px 40px}
[data-testid=stAppDeployButton],.stAppDeployButton{display:none}
header[data-testid=stHeader]{background:transparent}
section[data-testid=stSidebar]{display:none}
.stApp label,.stApp p{color:#0B3B4A}
.hd{font-size:26px;font-weight:700;color:#0B3B4A;border-bottom:4px solid #F5A623;padding-bottom:10px;margin:0 0 4px}
.sub{color:#5A6B72;margin:8px 0 14px;line-height:1.6}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(185px,1fr));gap:12px;margin:6px 0 22px}
.k{background:#fff;border:1px solid #D3DEE1;border-left:4px solid #F5A623;border-radius:6px;padding:12px 14px}
.k b{display:block;font-size:30px;line-height:1.15;color:#0B3B4A}
.k span{font-size:13px;color:#5A6B72}
.k small{display:block;font-size:12px;color:#5A6B72;margin-top:4px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:14px;margin-bottom:14px}
.box{background:#fff;border:1px solid #D3DEE1;border-radius:6px;padding:14px 16px;color:#0B3B4A}
.box h2{font-size:15px;margin:0 0 12px;padding:0;color:#0B3B4A}
.wide{grid-column:1/-1}
.r{display:grid;grid-template-columns:150px 1fr 90px;gap:8px;align-items:center;margin:7px 0;font-size:13px;color:#0B3B4A}
.r .t{background:#D3DEE1;border-radius:3px;height:16px;overflow:hidden}
.r .t i{display:block;height:100%;border-radius:3px}
.r em{font-style:normal;text-align:right}
.sc{overflow-x:auto}
.box table{border-collapse:collapse;width:100%;font-size:13px}
.box th,.box td{border:1px solid #D3DEE1;padding:7px 10px;text-align:center;color:#0B3B4A}
.box th{background:#0B3B4A;color:#fff}
.box td.h{background:rgba(245,166,35,.28);font-weight:700}
.note{font-size:12.5px;color:#5A6B72;margin-top:10px;line-height:1.6}
.info{background:#EEF4F5;border-left:4px solid #F5A623;border-radius:4px;padding:10px 14px;margin-bottom:12px;font-size:13.5px;line-height:1.6}
</style>""", unsafe_allow_html=True)


@st.cache_data
def baca(sumber):
    return pd.read_csv(sumber, na_values=["NULL"])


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


def koma(x, desimal=0):
    return f"{x:,.{desimal}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def persen(x):
    return koma(x * 100, 1) + "%"


def kartu(judul, nilai, ket):
    return f'<div class="k"><span>{judul}</span><b>{nilai}</b><small>{ket}</small></div>'


def batang(baris, mx):
    return "".join(f'<div class="r"><span>{l}</span><div class="t"><i style="width:{(v / mx * 100 if mx else 0):.1f}%;background:{w}"></i></div><em>{t}</em></div>'
                   for l, v, t, w in baris)


def kotak(judul, isi, lebar=False):
    return f'<div class="box{" wide" if lebar else ""}"><h2>{judul}</h2>{isi}</div>'


d = muat()
total = len(d)

st.markdown('<div class="hd">Dashboard Deteksi Dini Status Diabetes Pasien</div>'
            f'<p class="sub">Sumber: fact_pemeriksaan di data warehouse dw_diabetes ({total} data pemeriksaan).</p>',
            unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
u = c1.selectbox("Kelompok usia", ["Semua"] + UMUR)
g = c2.selectbox("Jenis kelamin", ["Semua"] + sorted(d["gender"].dropna().unique()))
s = c3.selectbox("Status", ["Semua"] + STATUS)

f = d.copy()
if u != "Semua":
    f = f[f["kelompok_umur"] == u]
if g != "Semua":
    f = f[f["gender"] == g]
if s != "Semua":
    f = f[f["status"] == s]
if f.empty:
    st.warning("Tidak ada pasien pada kombinasi filter ini. Ubah salah satu filter.")
    st.stop()
dm = f[f["kelas_key"] == 3]
n, nd = len(f), len(dm)

st.markdown(f'<p class="sub">Menampilkan <b>{n}</b> pasien ({persen(n / total)} dari {total}) &middot; '
            f'rata-rata HbA1c {koma(f["hba1c"].mean(), 2)} &middot; rata-rata BMI {koma(f["bmi"].mean(), 1)} kg/m&sup2; '
            f'&middot; rata-rata usia {koma(f["age"].mean(), 1)} tahun</p>', unsafe_allow_html=True)

ada = nd > 0
kpi = [("KPI 1. Rata-rata HbA1c pasien diabetes", koma(dm["hba1c"].mean(), 2) if ada else "-", f"dari {koma(nd)} pasien diabetes"),
       ("KPI 2. Diabetes terkontrol", persen((dm["hba1c"] < 7).mean()) if ada else "-", "HbA1c di bawah 7"),
       ("KPI 3. Diabetes kontrol buruk", persen((dm["hba1c"] > 9).mean()) if ada else "-", "HbA1c di atas 9"),
       ("KPI 4. Tingkat prediabetes", persen((f["kelas_key"] == 2).mean()), f"dari {koma(n)} pasien"),
       ("KPI 5. Obesitas pasien diabetes", persen((dm["bmi"] >= 30).mean()) if ada else "-", "BMI 30 ke atas")]
st.markdown('<div class="kpi">' + "".join(kartu(*k) for k in kpi) + "</div>", unsafe_allow_html=True)
if not ada:
    st.markdown('<p class="note">Tidak ada pasien diabetes pada filter ini, jadi KPI 1, 2, 3, dan 5 (yang hanya dihitung '
                'untuk pasien diabetes) tidak bisa dihitung.</p>', unsafe_allow_html=True)

cs = [(x, int((f["status"] == x).sum())) for x in STATUS]
b1 = batang([(x, v, f"{koma(v)} ({persen(v / n)})", WARNA[x]) for x, v in cs], max(v for _, v in cs))

grup, nama = (f, f"pasien {s}") if s in ("Tidak Diabetes", "Prediabetes") else (dm, "pasien diabetes")
hu = grup.groupby("kelompok_umur")["hba1c"].agg(["mean", "size"]).reindex(UMUR)
b2 = batang([(x, 0 if pd.isna(r["mean"]) else r["mean"], "-" if pd.isna(r["mean"]) else koma(r["mean"], 2), INK)
             for x, r in hu.iterrows()], max(11, hu["mean"].max() if hu["mean"].notna().any() else 11))

tr = f["treatment"].value_counts()
b3 = batang([(t, v, koma(v), INK) for t, v in tr.items()], max(1, tr.max()))

st.markdown('<div class="grid">'
            + kotak("Jumlah pasien per status", b1)
            + kotak(f"Rata-rata HbA1c {nama} per kelompok usia", b2)
            + kotak("Jumlah pasien per paket penanganan", b3, lebar=True) + "</div>", unsafe_allow_html=True)

with st.spinner("Melatih model, sekitar satu menit saat pertama kali dibuka..."):
    f1, cm = model_rf(d)

tabel = ("<tr><th>Status asli \\ Tebakan model</th>" + "".join(f"<th>{x}</th>" for x in STATUS) + "<th>Recall</th></tr>"
         + "".join(f"<tr><th>{STATUS[i]}</th>"
                   + "".join(f'<td class="{"h" if i == j else ""}">{cm[i, j]}</td>' for j in range(3))
                   + f"<td>{persen(cm[i, i] / cm[i].sum())}</td></tr>" for i in range(3)))
info = ('<div class="info"><b>Apa itu KPI 6?</b> KPI 1 sampai 5 menghitung kondisi pasien yang sudah ada di data. '
        'KPI 6 mengukur <b>seberapa baik model komputer menebak status pasien</b> (Tidak Diabetes, Prediabetes, atau Diabetes) '
        'hanya dari usia, BMI, dan hasil lab selain HbA1c. Cara ujinya: model belajar dari sebagian pasien, lalu menebak '
        'pasien lain yang belum pernah dilihatnya, dan tebakannya dicocokkan dengan status aslinya.</div>')
catatan = (f'<p class="note"><b>Cara membaca:</b> setiap baris adalah status asli pasien dan setiap kolom adalah tebakan model; '
           f'sel yang disorot oranye adalah tebakan yang benar. Recall adalah persentase pasien di kelas itu yang berhasil dikenali. '
           f'Contoh: dari {cm[1].sum()} pasien Prediabetes, model mengenali {cm[1, 1]}, salah menebak {cm[1, 0]} sebagai '
           f'Tidak Diabetes dan {cm[1, 2]} sebagai Diabetes.<br>Skor keseluruhan (macro-F1) Random Forest tanpa HbA1c: '
           f'<b>{koma(f1, 2)}</b> dari maksimum 1,00; menebak asal "Diabetes" untuk semua pasien hanya 0,30. '
           f'Matriks berasal dari satu putaran validasi silang 5 lipatan dan tidak terpengaruh filter. '
           f'Model hanya alat bantu skrining, bukan pengganti diagnosis dokter.</p>')
st.markdown('<div class="grid">' + kotak("Prediksi status pasien (KPI 6)", info + f'<div class="sc"><table>{tabel}</table></div>' + catatan, lebar=True)
            + "</div>", unsafe_allow_html=True)
st.markdown('<p class="note">KPI 1, 2, 3, dan 5 dihitung dari pasien diabetes. KPI 4 dihitung dari semua pasien pada filter yang dipilih. '
            'Terkontrol: HbA1c di bawah 7. Kontrol buruk: HbA1c di atas 9. Obesitas: BMI 30 ke atas (kg/m&sup2;).</p>',
            unsafe_allow_html=True)
