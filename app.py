import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from streamlit_folium import st_folium
import folium
from datetime import datetime

# ===== Google Sheets =====
creds = st.secrets["textkey"]
client = gspread.service_account_from_dict(creds)
sheet_name = "Monitoring_Air"  # Pastikan sudah buat Google Sheet
sheet = client.open(sheet_name).sheet1

st.title("Monitoring Kualitas Air")

# ===== GPS otomatis =====
st.markdown("Klik tombol untuk mengisi lokasi otomatis:")
if st.button("Ambil Lokasi"):
    st.write("Silahkan izinkan browser mengakses lokasi Anda")
    st.components.v1.html(
        """
        <script>
        navigator.geolocation.getCurrentPosition(
            (position) => {
                const coords = position.coords;
                document.querySelector('#lat').value = coords.latitude;
                document.querySelector('#lon').value = coords.longitude;
            },
            (err) => alert('Gagal mengambil lokasi')
        );
        </script>
        <input id="lat" type="hidden">
        <input id="lon" type="hidden">
        """,
        height=0
    )

# ===== Form Input Data =====
with st.form("form_air"):
    ph = st.number_input("pH", min_value=0.0, max_value=14.0, step=0.1)
    suhu = st.number_input("Suhu Air (°C)", min_value=0.0, step=0.1)
    tds = st.number_input("TDS (ppm)", min_value=0)
    salinitas = st.number_input("Salinitas (ppt)", min_value=0.0, step=0.1)
    turbiditas = st.number_input("Turbiditas (NTU)", min_value=0.0, step=0.1)
    latitude = st.text_input("Latitude")
    longitude = st.text_input("Longitude")
    submit = st.form_submit_button("Simpan Data")

    if submit:
        # ===== Jika koordinat kosong, kasih default =====
        if latitude == "" or longitude == "":
            st.warning("Koordinat belum diisi!")
        else:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            sheet.append_row([now, ph, suhu, tds, salinitas, turbiditas, latitude, longitude])
            st.success("Data berhasil disimpan ke Google Sheets!")

# ===== Tampilkan Peta =====
if latitude and longitude:
    m = folium.Map(location=[float(latitude), float(longitude)], zoom_start=15)
    folium.Marker([float(latitude), float(longitude)], tooltip="Lokasi Sample").add_to(m)
    st_folium(m, width=700, height=500)
