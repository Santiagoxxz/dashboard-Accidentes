import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="MasterLogistics Analytics", page_icon="🚛", layout="wide")

# CSS para el nombre y el diseño
st.markdown("""
<style>
    .nombre-top { font-size: 1.4rem; font-weight: 800; color: #1E3A8A; padding-top: 2rem; }
    [data-testid="stMetricValue"] {font-size: 2rem; font-weight: 800; color: #1E3A8A;}
    div[data-testid="metric-container"] {
        background-color: white; border: 1px solid #e0e0e0; 
        padding: 5% 10%; border-radius: 8px; box-shadow: 2px 2px 10px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# --- GENERADOR DE DATOS (Adaptado a Venezuela) ---
@st.cache_data
def generar_datos_venezuela():
    np.random.seed(100)
    n = 5000 
    
    fechas = pd.date_range(start='2018-01-01', end='2020-12-31', periods=n)
    
    def obtener_estacion(mes):
        if mes in [12, 1, 2]: return 'Verano'
        elif mes in [3, 4, 5]: return 'Otoño'
        elif mes in [6, 7, 8]: return 'Invierno'
        else: return 'Primavera'

    causas = ['Falta de atención', 'Exceso de Velocidad', 'Falla Mecánica', 'Conductor Dormido', 'Lluvia/Pista', 'Animal en Vía', 'Adelantamiento', 'Defecto Vía', 'Embriaguez', 'Carga Mal Estibada']
    clasificaciones = ['Con víctimas fatales', 'Con víctimas heridas', 'Sin víctimas']
    
    df = pd.DataFrame({
        'id': range(1, n + 1),
        'fecha': fechas,
        'causa_accidente': np.random.choice(causas, n, p=[0.25, 0.20, 0.15, 0.10, 0.08, 0.07, 0.06, 0.05, 0.02, 0.02]),
        'clasificacion': np.random.choice(clasificaciones, n, p=[0.1, 0.5, 0.4]),
        'personas': np.random.poisson(lam=2.5, size=n) + 1,
        # Coordenadas ajustadas para el territorio de Venezuela
        'latitud': np.random.uniform(7.5, 10.5, n), 
        'longitud': np.random.uniform(-72.0, -62.0, n)
    })
    
    df['muertos'] = np.where(df['clasificacion'] == 'Con víctimas fatales', np.random.randint(1, 4, n), 0)
    df['heridos'] = np.where(df['clasificacion'] == 'Con víctimas heridas', np.random.randint(1, 5, n), 0)
    df['heridos'] = np.where(df['clasificacion'] == 'Con víctimas fatales', np.random.randint(0, 3, n), df['heridos'])
    
    df['año'] = df['fecha'].dt.year
    df['mes'] = df['fecha'].dt.month
    df['hora'] = df['fecha'].dt.hour
    df['dia_semana'] = df['fecha'].dt.day_name()
    df['estacion'] = df['mes'].apply(obtener_estacion)
    
    return df

df = generar_datos_venezuela()

# --- 1. FILA SUPERIOR: NOMBRE A LA IZQ, FILTROS A LA DER ---
c_nombre, c_espacio, c_filtro1, c_filtro2, c_filtro3 = st.columns([2, 0.5, 1, 1, 1.5])

with c_nombre:
    st.markdown('<div class="nombre-top">Desarrollador: Santiago Acosta</div>', unsafe_allow_html=True)

with c_filtro1:
    # default=[] hace que inicie completamente en blanco
    filtro_año = st.multiselect("🗓️ Año", options=[2018, 2019, 2020], default=[])
    
with c_filtro2:
    filtro_mes = st.slider("📅 Meses", 1, 12, (1, 12))

with c_filtro3:
    # default=[] hace que inicie completamente en blanco
    filtro_clas = st.multiselect("⚠️ Clasificación", options=df['clasificacion'].unique(), default=[])

st.markdown("---")

# --- 2. TÍTULO PRINCIPAL ---
st.title("Seguimiento de Accidentes en Carreteras Federales")
st.markdown("### Empresa: MasterLogistics")

# --- 3. PANTALLA DE ESPERA (Si no hay filtros, no hay datos) ---
if not filtro_año or not filtro_clas:
    st.info("👆 El Dashboard está en reposo. Por favor, selecciona los Años y la Clasificación en el menú superior derecho para iniciar el análisis.")
    st.stop() # Esto detiene el código aquí y no muestra nada de lo de abajo

# --- APLICACIÓN DE FILTROS ---
df_filtrado = df[
    (df['año'].isin(filtro_año)) & 
    (df['mes'] >= filtro_mes[0]) & (df['mes'] <= filtro_mes[1]) &
    (df['clasificacion'].isin(filtro_clas))
]

# --- 4. MÉTRICAS (Aparecen al seleccionar filtros) ---
m1, m2, m3, m4 = st.columns(4)
m1.metric("🚨 Total de Eventos", f"{len(df_filtrado):,}")
m2.metric("🏥 Total Heridos", f"{df_filtrado['heridos'].sum():,}")
m3.metric("💀 Total Fallecidos", f"{df_filtrado['muertos'].sum():,}")
m4.metric("⚠️ >3 Víctimas", f"{len(df_filtrado[df_filtrado['personas'] > 3]):,}")

st.markdown("<br>", unsafe_allow_html=True)

# --- 5. GRÁFICAS Y MAPA DE VENEZUELA ---
col1, col2 = st.columns([1.2, 1])

with col1:
    st.markdown("#### 📍 Mapa de Calor y Geolocalización (Venezuela)")
    # El mapa se centrará en Venezuela automáticamente
    fig_mapa = px.scatter_mapbox(df_filtrado, lat="latitud", lon="longitud", color="clasificacion",
                                 color_discrete_map={'Con víctimas fatales': '#dc2626', 'Con víctimas heridas': '#f59e0b', 'Sin víctimas': '#3b82f6'},
                                 zoom=4.5, height=400, mapbox_style="carto-positron",
                                 center={"lat": 8.0, "lon": -66.0}) # Centro aproximado de Venezuela
    fig_mapa.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
    st.plotly_chart(fig_mapa, use_container_width=True)

with col2:
    st.markdown("#### 📊 Top 7 Causas de Siniestros")
    top7 = df_filtrado['causa_accidente'].value_counts().head(7).reset_index()
    top7.columns = ['Causa', 'Cantidad']
    fig_top7 = px.bar(top7, x='Cantidad', y='Causa', orientation='h', text='Cantidad',
                      color='Cantidad', color_continuous_scale='Reds')
    fig_top7.update_layout(yaxis={'categoryorder':'total ascending'}, showlegend=False, height=400)
    fig_top7.update_traces(textposition='outside')
    st.plotly_chart(fig_top7, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

st.markdown("#### 🕒 Análisis Temporal Multidimensional")
col3, col4, col5 = st.columns(3)

with col3:
    eventos_hora = df_filtrado.groupby('hora').size().reset_index(name='Eventos')
    fig_hora = px.area(eventos_hora, x='hora', y='Eventos', title="Frecuencia por Hora",
                       color_discrete_sequence=['#002b5e'])
    fig_hora.update_xaxes(tickmode='linear', tick0=0, dtick=4)
    st.plotly_chart(fig_hora, use_container_width=True)

with col4:
    orden_dias = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    dias_esp = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
    eventos_dia = df_filtrado['dia_semana'].value_counts().reindex(orden_dias).fillna(0).reset_index()
    eventos_dia['dia_semana'] = dias_esp
    fig_dia = px.bar(eventos_dia, x='dia_semana', y='count', title="Distribución por Día",
                     color_discrete_sequence=['#4B8BBE'])
    st.plotly_chart(fig_dia, use_container_width=True)

with col5:
    fig_estacion = px.pie(df_filtrado, names='estacion', title="Impacto por Estación",
                          hole=0.4, color_discrete_sequence=px.colors.sequential.RdBu)
    fig_estacion.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig_estacion, use_container_width=True)