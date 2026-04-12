import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Konfigurasi Halaman
st.set_page_config(page_title="IGD Live-Dashboard", layout="wide")

# Custom CSS untuk tampilan lebih profesional
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

# Fungsi Load Data
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('data_igd_6bulan.csv')
        # FIX: Menggunakan format Hari/Bulan/Tahun sesuai data CSV lo
        df['Arrival_Time'] = pd.to_datetime(df['Arrival_Time'], dayfirst=True)
        return df
    except Exception as e:
        st.error(f"Error memproses data. Detail: {e}")
        return None

df = load_data()

if df is not None:
    # --- SIDEBAR ---
    st.sidebar.header("Filter Dashboard")
    triage_filter = st.sidebar.multiselect(
        "Pilih Kategori Triage:",
        options=df['Triage_Category'].unique(),
        default=df['Triage_Category'].unique()
    )
    
    df_filtered = df[df['Triage_Category'].isin(triage_filter)]

    # --- HEADER ---
    st.title("🏥 IGD Live-Dashboard: Data-Driven Analytics")
    st.markdown("### Clinical Management & Revenue Overview")
    st.divider()

    # --- KPI METRICS ---
    col1, col2, col3, col4 = st.columns(4)
    
    total_patients = len(df_filtered)
    total_revenue = df_filtered['Service_Cost'].sum()
    avg_waiting = df_filtered['Waiting_Time_Mins'].mean()
    avg_los = df_filtered['LOS_Hours'].mean()

    with col1:
        st.metric("Total Pasien", f"{total_patients:,}")
    with col2:
        # Menampilkan dalam format Rupiah yang rapi
        st.metric("Total Revenue", f"Rp {total_revenue:,.0f}")
    with col3:
        st.metric("Avg Waiting Time", f"{avg_waiting:.1f} Mins")
    with col4:
        st.metric("Avg LOS", f"{avg_los:.2f} Hours")

    st.divider()

    # --- VISUALIZATIONS ---
    row2_col1, row2_col2 = st.columns(2)

    with row2_col1:
        # Revenue by Triage (Dikonversi ke Juta agar grafik bersih)
        df_rev = df_filtered.groupby('Triage_Category')['Service_Cost'].sum().reset_index()
        df_rev['Service_Cost_Juta'] = df_rev['Service_Cost'] / 1_000_000
        
        fig_revenue = px.bar(
            df_rev, 
            x='Triage_Category', 
            y='Service_Cost_Juta',
            title="Revenue per Kategori Triage (Juta IDR)",
            color='Triage_Category',
            labels={'Service_Cost_Juta': 'Revenue (Juta Rp)'},
            category_orders={"Triage_Category": ["Merah", "Kuning", "Hijau"]}
        )
        st.plotly_chart(fig_revenue, use_container_width=True)

    with row2_col2:
        # Patient Disposition Pie Chart
        fig_dispo = px.pie(
            df_filtered, 
            names='Disposition', 
            title="Distribusi Disposisi Pasien",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_dispo, use_container_width=True)

    # --- TREND ANALYSIS ---
    st.subheader("Tren Kedatangan Pasien (Time-Series)")
    df_trend = df_filtered.set_index('Arrival_Time').resample('D').size().reset_index(name='Patient_Count')
    fig_trend = px.line(df_trend, x='Arrival_Time', y='Patient_Count', title="Volume Pasien Harian")
    st.plotly_chart(fig_trend, use_container_width=True)

    # --- DATA TABLE ---
    with st.expander("Lihat Detail Data Mentah"):
        st.dataframe(df_filtered.sort_values(by="Arrival_Time", ascending=False), use_container_width=True)

else:
    st.warning("Silakan cek kembali file data_igd_6bulan.csv di repository GitHub lo.")