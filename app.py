# Jalankan dengan: streamlit run app.py
import html
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Money Hunter', page_icon='🚗')

# ============================================================
# BAGIAN 1: LOAD MODEL DAN DATA
# ============================================================
simpan = joblib.load('model_mobil_bekas.joblib')
model_prediksi = simpan['model']
df = pd.read_csv('data_bersih.csv')
daftar_merek = sorted(df['brand'].unique())


# ============================================================
# BAGIAN 2: PERHITUNGAN
# ============================================================
def prediksi_harga(data_mesin, merek, model, tahun, milage, accident):
    # Spesifikasi diambil dari mobil dengan model dan mesin yang sama di dataset
    mobil = pd.DataFrame([{
        'umur': simpan['tahun_terbaru'] - tahun,
        'milage': milage,
        'hp': data_mesin['hp'].iloc[0],
        'liter': data_mesin['liter'].iloc[0],
        'brand': merek,
        'model': model,
        'fuel_type': data_mesin['fuel_type'].mode()[0],
        'transmission': data_mesin['transmission'].mode()[0],
        'accident': accident
    }])

    # Model memprediksi dalam skala log, jadi dikembalikan ke dolar
    prediksi = np.exp(model_prediksi.predict(mobil[simpan['fitur']])[0])

    # Kisaran harga tergantung kelompok harganya
    kelompok = np.digitize(prediksi, simpan['batas_kelompok'])
    bawah = prediksi * simpan['batas_bawah'][kelompok]
    atas = prediksi * simpan['batas_atas'][kelompok]
    return prediksi, bawah, atas


def cari_mobil(budget, transmisi, mulai_tahun):
    # perkiraan_harga adalah hasil prediksi model untuk tiap mobil (lihat notebook bagian 8)
    hasil = df[(df['perkiraan_harga'] <= budget) &
               (df['jenis_transmisi'] == transmisi) &
               (df['model_year'] >= mulai_tahun)]
    return hasil.sort_values(['model_year', 'milage'], ascending=[False, True])


# ============================================================
# BAGIAN 3: TAMPILAN (warna dan bentuk)
# ============================================================
st.markdown('''<style>
.header {background:#085041; color:white; padding:24px; border-radius:12px; margin-bottom:12px;
         display:flex; justify-content:space-between; align-items:center;}
.header .judul {font-size:30px; font-weight:700;}
.header .sub {font-size:15px; color:#9FE1CB;}
.header .ikon {font-size:48px;}
[role="tablist"] {gap:8px;}
[role="tab"] {flex:1; justify-content:center; background:#EFEFEF; color:#444444; border-radius:8px; padding:10px;}
[role="tab"][aria-selected="true"] {background:#FAC775; color:#412402;}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {display:none;}
.stButton, .stButton button {width:100%;}
.stButton button {background:#0F6E56; color:white; border:none; padding:10px;}
.stButton button:hover {background:#085041; color:white;}
.hasil {background:#E1F5EE; color:#04342C; border-radius:12px; padding:24px; text-align:center; margin-top:8px;}
.hasil .harga {font-size:44px; font-weight:700; line-height:1.3;}
.garis {position:relative; height:10px; background:#5DCAA5; border-radius:5px; margin:20px 10px 12px;}
.titik {position:absolute; top:-6px; width:22px; height:22px; margin-left:-11px; border-radius:50%;
        background:#EF9F27; border:3px solid white; box-sizing:border-box;}
.ujung {display:flex; justify-content:space-between; font-size:14px;}
.angka {display:grid; grid-template-columns:1fr 1fr; gap:12px; margin:8px 0;}
.angka div {background:#F3F3F3; color:#444444; border-radius:8px; padding:12px; text-align:center; font-size:14px;}
.angka b {display:block; font-size:26px; color:#04342C;}
.baris {display:grid; grid-template-columns:repeat(auto-fit, minmax(190px, 1fr)); gap:12px; margin-bottom:12px;}
.kartu {border:1px solid #D1D1D1; border-radius:12px; overflow:hidden; background:white; color:#444444;}
.kartu .atas {background:#E1F5EE; color:#04342C; padding:12px 14px; min-height:92px; box-sizing:border-box;}
.kartu .nama {font-weight:700; font-size:15px;}
.kartu .label {background:#FAC775; color:#412402; font-size:12px; border-radius:8px; padding:1px 8px;}
.kartu .isi {padding:12px 14px; font-size:13px; line-height:1.9;}
.kartu .harga {font-size:24px; font-weight:700; color:#04342C; line-height:1.4;}
.pakai {height:6px; background:#EFEFEF; border-radius:4px; overflow:hidden;}
.pakai div {height:6px; background:#1D9E75;}
</style>''', unsafe_allow_html=True)


def dolar(angka):
    # &#36; adalah kode untuk tanda dolar, supaya tidak dibaca sebagai rumus oleh Streamlit
    return f'&#36;{angka:,.0f}'


def tulis_mesin(mobil):
    if mobil['liter'] == 0:
        kapasitas = 'Listrik'
    elif pd.notna(mobil['liter']):
        kapasitas = f"{mobil['liter']}L"
    else:
        kapasitas = ''

    if pd.notna(mobil['hp']):
        return f"{mobil['hp']:.0f} HP {kapasitas}"
    elif kapasitas != '':
        return kapasitas
    else:
        return 'Tidak tertulis'


def buat_kartu(mobil, budget, tampilkan_merek, label=''):
    nama = mobil['model']
    if tampilkan_merek:
        nama = mobil['brand'] + ' ' + nama

    keterangan = {'Tidak ada': '✅ Tidak ada laporan kecelakaan',
                  'Pernah': '⚠️ Pernah kecelakaan',
                  'Tidak tercatat': '❔ Riwayat kecelakaan tidak tercatat'}
    persen = mobil['perkiraan_harga'] / budget * 100
    if label != '':
        label = f'<span class="label">{label}</span>'

    return (f'<div class="kartu"><div class="atas"><div class="nama">{html.escape(nama)}</div>'
            f'<div>{mobil["model_year"]}</div>{label}</div>'
            f'<div class="isi"><div class="harga">{dolar(mobil["perkiraan_harga"])}</div>'
            f'<div class="pakai"><div style="width:{persen:.0f}%"></div></div>{persen:.0f}% dari budget'
            f'<div>🛣️ {mobil["milage"]:,.0f} mil</div>'
            f'<div>⚙️ {html.escape(tulis_mesin(mobil))}</div>'
            f'<div>{keterangan[mobil["accident"]]}</div></div></div>')


def tampilkan_kartu(data, budget, tampilkan_merek):
    kartu = ''
    for _, mobil in data.head(3).iterrows():
        # Label hanya untuk merek yang dicari, pada mobil dengan tahun paling baru
        if not tampilkan_merek and mobil['model_year'] == data['model_year'].max():
            label = 'Paling baru'
        else:
            label = ''
        kartu += buat_kartu(mobil, budget, tampilkan_merek, label)
    st.markdown(f'<div class="baris">{kartu}</div>', unsafe_allow_html=True)


def tampilkan_semua(data):
    tabel = data[['brand', 'model', 'model_year', 'milage', 'accident', 'engine', 'perkiraan_harga']].copy()
    tabel['milage'] = tabel['milage'].map('{:,.0f}'.format)
    tabel['perkiraan_harga'] = tabel['perkiraan_harga'].map('${:,.0f}'.format)
    tabel.columns = ['Merek', 'Model', 'Tahun', 'Jarak tempuh (mil)', 'Kecelakaan', 'Mesin', 'Perkiraan harga']
    with st.expander(f'Lihat semua ({len(tabel)} mobil)'):
        st.dataframe(tabel, hide_index=True)


# ============================================================
# BAGIAN 4: HALAMAN APLIKASI
# ============================================================
st.markdown('<div class="header"><div><div class="judul">Money Hunter</div>'
            '<div class="sub">Mau jual atau beli mobil bekas? Cek dulu harganya.</div></div>'
            '<div class="ikon">🚗</div></div>', unsafe_allow_html=True)

menu_jual, menu_beli = st.tabs(['🏷️ Saya mau jual', '🔍 Saya mau beli'])

# === MENU 1: PENJUAL ===
with menu_jual:
    kiri, kanan = st.columns(2)

    merek = kiri.selectbox('Merek', daftar_merek, index=daftar_merek.index('Toyota'))
    data_merek = df[df['brand'] == merek]
    model = kanan.selectbox('Model', sorted(data_merek['model'].unique()))
    data_model = data_merek[data_merek['model'] == model]

    tahun = kiri.number_input('Tahun', min_value=1970, max_value=simpan['tahun_terbaru'],
                              value=int(data_model['model_year'].median()))
    milage = kanan.number_input('Jarak tempuh (mil)', min_value=0, max_value=500000,
                                value=int(data_model['milage'].median()), step=1000)

    # Pilihan mesin sesuai yang ada di dataset untuk model ini
    mesin = kiri.selectbox('Mesin', sorted(data_model['engine'].unique()))
    accident = kanan.selectbox('Pernah kecelakaan?', ['Tidak ada', 'Pernah', 'Tidak tercatat'])

    if st.button('Cek harga'):
        data_mesin = data_model[data_model['engine'] == mesin]
        prediksi, bawah, atas = prediksi_harga(data_mesin, merek, model, tahun, milage, accident)
        posisi = (prediksi - bawah) / (atas - bawah) * 100

        st.markdown(f'<div class="hasil"><div>{html.escape(merek)} {html.escape(model)} {tahun}</div>'
                    f'<div style="margin-top:8px">Perkiraan harga</div><div class="harga">{dolar(prediksi)}</div>'
                    f'<div class="garis"><div class="titik" style="left:{posisi:.0f}%"></div></div>'
                    f'<div class="ujung"><div style="text-align:left">Kisaran bawah<br><b>{dolar(bawah)}</b></div>'
                    f'<div style="text-align:right">Kisaran atas<br><b>{dolar(atas)}</b></div></div></div>',
                    unsafe_allow_html=True)

# === MENU 2: PEMBELI ===
with menu_beli:
    kiri, kanan = st.columns(2)

    merek_dicari = kiri.selectbox('Merek yang dicari', daftar_merek, index=daftar_merek.index('Toyota'))
    transmisi = kanan.selectbox('Transmisi', ['Otomatis', 'Manual'])
    mulai_tahun = kiri.number_input('Mulai tahun', min_value=1970, max_value=simpan['tahun_terbaru'], value=2016)
    budget = kanan.number_input('Budget ($)', min_value=1000, max_value=1000000, value=25000, step=1000)

    if st.button('Cari mobil'):
        hasil = cari_mobil(budget, transmisi, mulai_tahun)
        hasil_merek = hasil[hasil['brand'] == merek_dicari]
        hasil_lain = hasil[hasil['brand'] != merek_dicari]

        st.markdown(f'<div class="angka"><div><b>{len(hasil_merek)}</b>{merek_dicari} masuk budget</div>'
                    f'<div><b>{hasil_lain["brand"].nunique()}</b>Merek lain masuk budget</div></div>',
                    unsafe_allow_html=True)

        # Mobil dari merek yang dicari
        if len(hasil_merek) > 0:
            st.subheader(f'{merek_dicari} untuk kamu')
            tampilkan_kartu(hasil_merek, budget, tampilkan_merek=False)
            tampilkan_semua(hasil_merek)
        else:
            st.info(f'Tidak ada {merek_dicari} {transmisi.lower()} mulai tahun {mulai_tahun} '
                    f'yang masuk budget {budget:,} dolar.')

        # Satu mobil dari tiap merek lain
        if len(hasil_lain) > 0:
            st.subheader('Atau coba merek lain')
            tampilkan_kartu(hasil_lain.drop_duplicates('brand'), budget, tampilkan_merek=True)
            tampilkan_semua(hasil_lain)
        else:
            st.info('Merek lain juga tidak ada. Coba naikkan budget atau pilih tahun yang lebih tua.')
