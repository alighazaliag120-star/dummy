import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. KONFIGURASI HALAMAN UTAMA
# ==========================================
st.set_page_config(page_title="Dashboard PT Dummy", page_icon="📈", layout="wide")

# CSS untuk Custom Scorecard
custom_css = """
<style>
.metric-card {
    background-color: #262730; 
    border: 1px solid #4B4C5A; 
    padding: 20px;
    border-radius: 10px; 
    text-align: center;
    box-shadow: 2px 2px 10px rgba(0,0,0,0.2); 
    margin-bottom: 20px; 
}
.metric-title { color: #FAFAFA; font-size: 16px; margin-bottom: 5px; }
.metric-value { color: #4CAF50; font-size: 26px; font-weight: bold; margin-top: 0px; }
.metric-value-sisa { color: #FF5252; font-size: 26px; font-weight: bold; margin-top: 0px; }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# ==========================================
# 2. BACA DATA DARI EXCEL
# ==========================================
@st.cache_data
def load_data():
    df = pd.read_excel("data_penjualan_10k.xlsx", engine="openpyxl")
    df['Date'] = pd.to_datetime(df['Date'])
    return df

try:
    df = load_data()
except Exception as e:
    st.error("Waduh, file Excelnya ga ketemu. Pastikan namanya 'data_penjualan_10k.xlsx' dan 1 folder.")
    st.stop()

# ==========================================
# 3. SIDEBAR (MENU SAMPING UNTUK FILTER)
# ==========================================
st.sidebar.markdown("### 🏢 PT Dummy")
st.sidebar.caption("Sales Monitoring System")
st.sidebar.divider() 

st.sidebar.title("🔍 Filter Data")

kategori_list = ["Semua"] + list(df['Category'].unique())
pilih_kategori = st.sidebar.selectbox("Pilih Kategori Produk", kategori_list)

if pilih_kategori != "Semua":
    df_filter = df[df['Category'] == pilih_kategori]
else:
    df_filter = df.copy()

# ==========================================
# 4. HALAMAN UTAMA (SCORECARD 6 KOTAK)
# ==========================================
st.title("📈 Dashboard Performa Penjualan")
st.subheader("🏢 PT Dummy - Skala Nasional")
st.markdown("Ini adalah proyek portofolio visualisasi data saya untuk memonitor performa penjualan dan status suplai barang.")
st.divider()

# --- PERHITUNGAN DATA ---
qty_permintaan = df_filter['Quantity'].sum()
qty_realisasi = df_filter['Total Realisasi'].sum()
qty_sisa = df_filter['Sisa Qty'].sum()

val_pendapatan = df_filter['TotalPrice'].sum()
val_realisasi = (df_filter['Total Realisasi'] * df_filter['UnitPrice']).sum()
val_sisa = (df_filter['Sisa Qty'] * df_filter['UnitPrice']).sum()

# --- BARIS 1: SCORECARD QTY ---
st.markdown("#### 📦 Performa Fisik Barang (Unit)")
q1, q2, q3 = st.columns(3)
with q1: st.markdown(f'<div class="metric-card"><p class="metric-title">Total Permintaan (Qty)</p><p class="metric-value">{qty_permintaan:,.0f} Unit</p></div>', unsafe_allow_html=True)
with q2: st.markdown(f'<div class="metric-card"><p class="metric-title">Realisasi (Qty)</p><p class="metric-value">{qty_realisasi:,.0f} Unit</p></div>', unsafe_allow_html=True)
with q3: st.markdown(f'<div class="metric-card"><p class="metric-title">Sisa (Qty)</p><p class="metric-value-sisa">{qty_sisa:,.0f} Unit</p></div>', unsafe_allow_html=True)

# --- BARIS 2: SCORECARD VALUE ---
st.markdown("#### 💰 Performa Keuangan (Nominal)")
v1, v2, v3 = st.columns(3)
with v1: st.markdown(f'<div class="metric-card"><p class="metric-title">Total Pendapatan</p><p class="metric-value">Rp {val_pendapatan:,.0f}</p></div>', unsafe_allow_html=True)
with v2: st.markdown(f'<div class="metric-card"><p class="metric-title">Realisasi (Nominal)</p><p class="metric-value">Rp {val_realisasi:,.0f}</p></div>', unsafe_allow_html=True)
with v3: st.markdown(f'<div class="metric-card"><p class="metric-title">Sisa (Nominal)</p><p class="metric-value-sisa">Rp {val_sisa:,.0f}</p></div>', unsafe_allow_html=True)

st.divider()

# ==========================================
# 5. TREN PERTUMBUHAN BULANAN
# ==========================================
st.markdown("#### 📈 Tren Pertumbuhan Pendapatan per Bulan")

df_trend = df_filter.copy()
df_trend['Bulan'] = df_trend['Date'].dt.strftime('%Y-%m') 
df_group = df_trend.groupby('Bulan')['TotalPrice'].sum().reset_index()

fig_trend = px.line(
    df_group, x='Bulan', y='TotalPrice', markers=True,
    text=df_group['TotalPrice'].apply(lambda x: f"Rp {x/1e6:,.0f} Jt")
)
fig_trend.update_traces(textposition="top center", line=dict(color='#4CAF50', width=3), marker=dict(size=8, color='#FAFAFA'))
fig_trend.update_layout(yaxis_title="Total Pendapatan (Rp)", xaxis_title="Bulan", hovermode="x unified")
st.plotly_chart(fig_trend, use_container_width=True)

st.divider()

# ==========================================
# 6. DISTRIBUSI STATUS, KATEGORI, DAN PRODUK
# ==========================================
st.markdown("#### 📊 Analisis Kategori & Produk")
c1, c2, c3 = st.columns(3)

with c1:
    # 1. Donut Chart untuk Status (Pakai persentase total pendapatan)
    df_status = df_filter.groupby('Status')['TotalPrice'].sum().reset_index()
    fig_donut = px.pie(df_status, values='TotalPrice', names='Status', hole=0.4)
    fig_donut.update_traces(textposition='inside', textinfo='percent+label')
    fig_donut.update_layout(title="Distribusi Status Supply", showlegend=False, margin=dict(t=40, b=0, l=0, r=0))
    st.plotly_chart(fig_donut, use_container_width=True)

with c2:
    # 2. Bar Chart Vertikal untuk Kategori
    df_cat = df_filter.groupby('Category')['TotalPrice'].sum().reset_index()
    fig_bar_cat = px.bar(df_cat, x='Category', y='TotalPrice', text_auto='.2s', color='Category')
    fig_bar_cat.update_layout(title="Pendapatan by Kategori", showlegend=False, xaxis_title="", yaxis_title="", margin=dict(t=40, b=0, l=0, r=0))
    st.plotly_chart(fig_bar_cat, use_container_width=True)

with c3:
    # 3. Bar Chart Horizontal untuk Produk (Rekomendasi Terbaik)
    df_prod = df_filter.groupby('Product')['TotalPrice'].sum().reset_index()
    # Sortir agar yang terbesar ada di atas saat ditampilkan di horizontal chart
    df_prod = df_prod.sort_values('TotalPrice', ascending=True) 
    fig_bar_prod = px.bar(df_prod, x='TotalPrice', y='Product', orientation='h', text_auto='.2s')
    fig_bar_prod.update_traces(marker_color='#4CAF50') # Warna seragam hijau elegan
    fig_bar_prod.update_layout(title="Ranking Produk Terlaris", xaxis_title="", yaxis_title="", margin=dict(t=40, b=0, l=0, r=0))
    st.plotly_chart(fig_bar_prod, use_container_width=True)

st.divider()

# ==========================================
# 7. PETA PERSEBARAN (%) & TOP SALES
# ==========================================
koordinat_prov = {
    "Aceh": {"lat": 4.6951, "lon": 96.7494}, "Sumatera Utara": {"lat": 2.1154, "lon": 99.5451},
    "Sumatera Barat": {"lat": -0.7399, "lon": 100.8000}, "Riau": {"lat": 0.2933, "lon": 101.7068},
    "Jambi": {"lat": -1.6101, "lon": 103.6131}, "Sumatera Selatan": {"lat": -3.3194, "lon": 104.9147},
    "Bengkulu": {"lat": -3.7928, "lon": 102.2608}, "Lampung": {"lat": -4.5586, "lon": 105.4068},
    "Kepulauan Bangka Belitung": {"lat": -2.7411, "lon": 106.4406}, "Kepulauan Riau": {"lat": 3.9456, "lon": 108.1429},
    "DKI Jakarta": {"lat": -6.2088, "lon": 106.8456}, "Jawa Barat": {"lat": -6.9204, "lon": 107.6046},
    "Jawa Tengah": {"lat": -7.1510, "lon": 110.1403}, "DI Yogyakarta": {"lat": -7.7956, "lon": 110.3695},
    "Jawa Timur": {"lat": -7.5361, "lon": 112.2384}, "Banten": {"lat": -6.4058, "lon": 106.0640},
    "Bali": {"lat": -8.4095, "lon": 115.1889}, "Nusa Tenggara Barat": {"lat": -8.6529, "lon": 117.3616},
    "Nusa Tenggara Timur": {"lat": -8.6574, "lon": 121.0794}, "Kalimantan Barat": {"lat": -0.2788, "lon": 111.4753},
    "Kalimantan Tengah": {"lat": -1.6815, "lon": 113.3824}, "Kalimantan Selatan": {"lat": -3.0926, "lon": 115.2838},
    "Kalimantan Timur": {"lat": 0.5387, "lon": 116.4194}, "Kalimantan Utara": {"lat": 3.0731, "lon": 116.0414},
    "Sulawesi Utara": {"lat": 0.6247, "lon": 123.9750}, "Sulawesi Tengah": {"lat": -1.4300, "lon": 121.4456},
    "Sulawesi Selatan": {"lat": -3.6688, "lon": 119.9741}, "Sulawesi Tenggara": {"lat": -4.1449, "lon": 122.1746},
    "Gorontalo": {"lat": 0.6999, "lon": 122.4467}, "Sulawesi Barat": {"lat": -2.8441, "lon": 119.2321},
    "Maluku": {"lat": -3.2385, "lon": 130.1453}, "Maluku Utara": {"lat": 1.5701, "lon": 127.8088},
    "Papua": {"lat": -4.2699, "lon": 138.0804}, "Papua Barat": {"lat": -1.3361, "lon": 133.1747},
    "Papua Selatan": {"lat": -7.6333, "lon": 139.7333}, "Papua Tengah": {"lat": -3.5333, "lon": 136.0000},
    "Papua Pegunungan": {"lat": -4.0833, "lon": 138.8333}, "Papua Barat Daya": {"lat": -0.8833, "lon": 131.2500}
}

total_semua = df_filter['TotalPrice'].sum()
df_prov = df_filter.groupby('Provinsi')['TotalPrice'].sum().reset_index()
df_prov['Persentase'] = (df_prov['TotalPrice'] / total_semua * 100) if total_semua > 0 else 0
df_prov['Persentase Text'] = df_prov['Persentase'].apply(lambda x: f"{x:.2f}%")
df_prov['lat'] = df_prov['Provinsi'].map(lambda x: koordinat_prov.get(x, {}).get('lat', 0))
df_prov['lon'] = df_prov['Provinsi'].map(lambda x: koordinat_prov.get(x, {}).get('lon', 0))

col_map, col_sales = st.columns([2, 1]) 

with col_map:
    st.markdown("#### 🗺️ Peta Persebaran Penjualan (%)")
    fig_map = px.scatter_mapbox(
        df_prov, lat="lat", lon="lon", size="Persentase", color="Persentase",
        hover_name="Provinsi", hover_data={"lat": False, "lon": False, "Persentase Text": True, "Persentase": False, "TotalPrice": False},
        color_continuous_scale=px.colors.sequential.Viridis, zoom=3.5, center={"lat": -2.5, "lon": 118.0}, mapbox_style="carto-darkmatter"
    )
    fig_map.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
    st.plotly_chart(fig_map, use_container_width=True)

with col_sales:
    st.markdown("#### 🏆 Top 5 Salesman")
    df_sales = df_filter.groupby('Salesman')['TotalPrice'].sum().reset_index()
    df_sales = df_sales.sort_values(by='TotalPrice', ascending=False).head(5)
    df_sales['TotalPrice'] = df_sales['TotalPrice'].apply(lambda x: f"Rp {x:,.0f}")
    st.dataframe(df_sales, use_container_width=True, hide_index=True)