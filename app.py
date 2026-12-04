# Instala las dependencias desde la terminal antes de ejecutar Streamlit:
# pip install streamlit pandas numpy matplotlib seaborn scipy scikit-learn

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# ---------------------------------------------------------
# 1. CONFIGURACIÓN GENERAL
# ---------------------------------------------------------
st.set_page_config(
    page_title="Dashboard de terremotos 1965-2016",
    page_icon="🌎",
    layout="wide"
)

sns.set_theme(style="whitegrid")

# ---------------------------------------------------------
# 2. CARGA DE DATOS
# ---------------------------------------------------------
# Busca database.csv junto a app.py. También acepta el nombre
# database(1).csv que tenía el archivo adjunto.
carpeta = Path(__file__).parent
rutas_posibles = [
    carpeta / "database.csv",
    carpeta / "database(1).csv"
]
ruta_datos = next((ruta for ruta in rutas_posibles if ruta.exists()), None)

if ruta_datos is None:
    st.error(
        "No se encontró database.csv. Guarda el archivo CSV en la misma "
        "carpeta que app.py y nómbralo database.csv."
    )
    st.stop()

df = pd.read_csv(ruta_datos)

# Comprobamos que existan las columnas necesarias para el análisis.
columnas_necesarias = [
    "Date", "Latitude", "Longitude", "Type", "Depth",
    "Magnitude", "Magnitude Type", "Status",
    "Depth Seismic Stations", "Magnitude Seismic Stations",
    "Azimuthal Gap"
]
faltantes = [col for col in columnas_necesarias if col not in df.columns]

if faltantes:
    st.error("Faltan estas columnas en el CSV: " + ", ".join(faltantes))
    st.stop()

# Convertimos las columnas numéricas para evitar errores en los gráficos.
columnas_numericas = [
    "Latitude", "Longitude", "Depth", "Magnitude",
    "Depth Seismic Stations", "Magnitude Seismic Stations",
    "Azimuthal Gap"
]
for columna in columnas_numericas:
    df[columna] = pd.to_numeric(df[columna], errors="coerce")

# Fecha y año: el archivo contiene más de un formato de fecha.
df["Fecha_parseada"] = pd.to_datetime(
    df["Date"], format="mixed", errors="coerce", utc=True
)
df["Año"] = df["Fecha_parseada"].dt.year

# Zona geográfica en cuadrículas de 10 grados, como en la Tarea 3.
df["Zona"] = (
    "Lat "
    + (np.floor(df["Latitude"] / 10) * 10).astype("Int64").astype(str)
    + " / Lon "
    + (np.floor(df["Longitude"] / 10) * 10).astype("Int64").astype(str)
)

# Rangos de Azimuthal Gap (cuartiles), usados en el gráfico de violín.
df["Rango_Azimuthal_Gap"] = pd.qcut(
    df["Azimuthal Gap"],
    q=4,
    labels=["Bajo", "Medio-bajo", "Medio-alto", "Alto"],
    duplicates="drop"
)

# ---------------------------------------------------------
# 3. FILTROS DEL MENÚ LATERAL
# ---------------------------------------------------------
st.sidebar.title("🔎 Filtros del análisis")
st.sidebar.write("Los gráficos y métricas se actualizan al cambiar estos filtros.")

tipos_disponibles = sorted(df["Type"].dropna().unique().tolist())
tipos_seleccionados = st.sidebar.multiselect(
    "Tipo de evento",
    options=tipos_disponibles,
    default=tipos_disponibles,
    key="filtro_tipo"
)

magnitud_min = float(df["Magnitude"].min())
magnitud_max = float(df["Magnitude"].max())

rango_magnitud = st.sidebar.slider(
    "Rango de magnitud",
    min_value=magnitud_min,
    max_value=magnitud_max,
    value=(magnitud_min, magnitud_max),
    step=0.1,
    key="filtro_magnitud"
)

anios_validos = df["Año"].dropna()
if not anios_validos.empty:
    anio_min = int(anios_validos.min())
    anio_max = int(anios_validos.max())
    rango_anios = st.sidebar.slider(
        "Periodo (años)",
        min_value=anio_min,
        max_value=anio_max,
        value=(anio_min, anio_max),
        key="filtro_anios"
    )
else:
    rango_anios = (1965, 2016)

# Aplicamos todos los filtros una sola vez.
df_filtrado = df[
    df["Type"].isin(tipos_seleccionados)
    & df["Magnitude"].between(rango_magnitud[0], rango_magnitud[1])
    & df["Año"].between(rango_anios[0], rango_anios[1])
].copy()

# ---------------------------------------------------------
# 4. ENCABEZADO E INDICADORES PRINCIPALES
# ---------------------------------------------------------
st.title("🌎 Análisis de terremotos | 1965-2016")
st.markdown(
    "Dashboard interactivo para explorar la frecuencia, magnitud, "
    "ubicación y características de los eventos sísmicos."
)
st.caption(f"Base utilizada: {ruta_datos.name} · {len(df):,} registros originales")
st.divider()

if df_filtrado.empty:
    st.warning("No hay registros con los filtros seleccionados. Amplía los filtros.")
    st.stop()

media = df_filtrado["Magnitude"].mean()
desviacion = df_filtrado["Magnitude"].std()
cantidad = len(df_filtrado)
tipos_cantidad = df_filtrado["Type"].nunique()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Registros filtrados", f"{cantidad:,}")
m2.metric("Magnitud promedio", f"{media:.2f}")
m3.metric("Desviación estándar", f"{desviacion:.2f}")
m4.metric("Tipos de eventos", f"{tipos_cantidad}")

st.divider()

# ---------------------------------------------------------
# 5. PESTAÑAS PRINCIPALES
# ---------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Exploración",
    "📈 Visualizaciones",
    "🧪 Validación estadística",
    "💡 Hallazgos"
])

# =========================================================
# PESTAÑA 1: EXPLORACIÓN DE DATOS
# =========================================================
with tab1:
    st.header("Exploración de datos")
    st.write(
        "Esta sección muestra los registros que cumplen los filtros del menú "
        "lateral y resume las características principales de la información."
    )

    e1, e2, e3 = st.columns(3)
    e1.metric("Cantidad de registros", f"{len(df_filtrado):,}")
    e2.metric("Magnitud mínima", f"{df_filtrado['Magnitude'].min():.2f}")
    e3.metric("Magnitud máxima", f"{df_filtrado['Magnitude'].max():.2f}")

    st.subheader("Tabla filtrada de terremotos")
    st.dataframe(df_filtrado.drop(columns=["Fecha_parseada"]), use_container_width=True)

    st.subheader("Primeros registros")
    st.dataframe(df_filtrado.head(10), use_container_width=True)

    st.subheader("Resumen estadístico de las variables numéricas")
    resumen = df_filtrado.select_dtypes(include=np.number).describe().T
    st.dataframe(resumen.round(2), use_container_width=True)

    st.subheader("Tipos de datos y valores faltantes")
    resumen_nulos = pd.DataFrame({
        "Tipo de dato": df_filtrado.dtypes.astype(str),
        "Valores faltantes": df_filtrado.isnull().sum(),
        "Porcentaje faltante (%)": (
            df_filtrado.isnull().mean() * 100
        ).round(2)
    })
    st.dataframe(resumen_nulos, use_container_width=True)

    st.subheader("Cantidad de eventos por tipo")
    conteo_tipos = df_filtrado["Type"].value_counts().rename_axis("Tipo de evento").reset_index(name="Cantidad")
    st.dataframe(conteo_tipos, use_container_width=True)

# =========================================================
# PESTAÑA 2: VISUALIZACIONES
# Gráficos tomados de la Parte 3 del notebook Tarea 3.
# =========================================================
with tab2:
    st.header("Visualizaciones del análisis")
    st.write(
        "Los gráficos corresponden a los análisis desarrollados en la Parte 3 "
        "de la Tarea 3. Todos utilizan los datos seleccionados en los filtros."
    )

    # Gráfico 1: frecuencia por tipo de evento.
    st.subheader("1. Frecuencia por tipo de evento sísmico")
    conteo = df_filtrado["Type"].value_counts()
    fig, ax = plt.subplots(figsize=(9, 4))
    sns.barplot(x=conteo.index, y=conteo.values, hue=conteo.index,
                palette="viridis", legend=False, ax=ax)
    ax.set_yscale("log")
    ax.set_xlabel("Tipo de evento")
    ax.set_ylabel("Cantidad de registros (escala logarítmica)")
    ax.tick_params(axis="x", rotation=20)
    ax.set_title("Frecuencia de eventos por tipo")
    for contenedor in ax.containers:
        ax.bar_label(contenedor, padding=2, fmt="%.0f")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    # Gráfico 2: distribución de magnitudes y valores extremos.
    st.subheader("2. Distribución y valores extremos de la magnitud")
    fig, ax = plt.subplots(figsize=(8, 3.8))
    sns.boxplot(data=df_filtrado, x="Magnitude", color="lightblue", ax=ax)
    ax.set_xlabel("Magnitud")
    ax.set_title("Distribución de la magnitud de los eventos")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    q1, q3 = df_filtrado["Magnitude"].quantile([0.25, 0.75])
    limite_superior = q3 + 1.5 * (q3 - q1)
    cantidad_extremos = (df_filtrado["Magnitude"] > limite_superior).sum()
    st.info(
        f"En los datos filtrados se identifican {cantidad_extremos:,} registros "
        f"por encima del límite superior de referencia ({limite_superior:.2f})."
    )

    # Gráfico 3: proporción por tipo de magnitud.
    st.subheader("3. Proporción por tipo de magnitud")
    conteo_mag = df_filtrado["Magnitude Type"].dropna().value_counts()
    if not conteo_mag.empty:
        pie_datos = conteo_mag.head(4).copy()
        if len(conteo_mag) > 4:
            pie_datos.loc["Otros"] = conteo_mag.iloc[4:].sum()
        fig, ax = plt.subplots(figsize=(7, 5))
        ax.pie(
            pie_datos.values,
            labels=pie_datos.index,
            autopct="%1.1f%%",
            startangle=140
        )
        ax.set_title("Participación de cada tipo de medición de magnitud")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("No hay datos disponibles de tipo de magnitud para estos filtros.")

    # Gráfico 4: relación entre las dos variables más correlacionadas del notebook.
    st.subheader("4. Relación entre estaciones sísmicas de profundidad y magnitud")
    x_col = "Depth Seismic Stations"
    y_col = "Magnitude Seismic Stations"
    datos_scatter = df_filtrado[[x_col, y_col]].dropna()
    if len(datos_scatter) > 0:
        correlacion = datos_scatter[x_col].corr(datos_scatter[y_col])
        # Reducimos los puntos dibujados si hay muchos, sin cambiar los datos del análisis.
        muestra = datos_scatter.sample(min(5000, len(datos_scatter)), random_state=42)
        fig, ax = plt.subplots(figsize=(8, 4.5))
        sns.scatterplot(data=muestra, x=x_col, y=y_col, alpha=0.45, ax=ax)
        ax.set_title(f"Relación entre ambas variables (correlación: {correlacion:.2f})")
        ax.set_xlabel("Estaciones sísmicas de profundidad")
        ax.set_ylabel("Estaciones sísmicas de magnitud")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("No hay suficientes datos completos para construir este gráfico.")

    # Gráfico 5: violín de magnitud según rango de Azimuthal Gap.
    st.subheader("5. Magnitud según el rango de separación azimutal")
    datos_violin = df_filtrado.dropna(subset=["Rango_Azimuthal_Gap", "Magnitude"])
    if not datos_violin.empty:
        fig, ax = plt.subplots(figsize=(9, 4.5))
        sns.violinplot(
            data=datos_violin,
            x="Rango_Azimuthal_Gap",
            y="Magnitude",
            hue="Rango_Azimuthal_Gap",
            palette="magma",
            legend=False,
            cut=0,
            ax=ax
        )
        ax.set_xlabel("Rango de separación azimutal")
        ax.set_ylabel("Magnitud")
        ax.set_title("Distribución de magnitudes según el rango azimutal")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("No hay datos suficientes para el gráfico de violín.")

    # Gráfico 6: zonas con más terremotos fuertes (magnitud >= 7).
    st.subheader("6. Zonas con más terremotos fuertes (magnitud ≥ 7.0)")
    fuertes = df_filtrado[df_filtrado["Magnitude"] >= 7.0]
    top_zonas = fuertes["Zona"].value_counts().head(10)
    if not top_zonas.empty:
        fig, ax = plt.subplots(figsize=(9, 5))
        sns.barplot(
            x=top_zonas.values,
            y=top_zonas.index,
            hue=top_zonas.index,
            palette="Reds_r",
            legend=False,
            ax=ax
        )
        ax.set_xlabel("Cantidad de terremotos fuertes")
        ax.set_ylabel("Zona geográfica (cuadrícula de 10°)")
        ax.set_title("Diez zonas con más terremotos fuertes")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("No se encontraron terremotos de magnitud igual o superior a 7.0 con estos filtros.")

    # Gráfico 7: ubicación geográfica de los eventos, destacando magnitud >= 7.
    st.subheader("7. Ubicación geográfica de los terremotos")
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.scatter(
        df_filtrado["Longitude"], df_filtrado["Latitude"],
        s=5, alpha=0.18, color="gray", label="Todos los eventos"
    )
    fuertes_geo = df_filtrado[df_filtrado["Magnitude"] >= 7.0]
    if not fuertes_geo.empty:
        puntos = ax.scatter(
            fuertes_geo["Longitude"], fuertes_geo["Latitude"],
            c=fuertes_geo["Magnitude"],
            s=22, cmap="YlOrRd", edgecolor="black",
            linewidth=0.2, alpha=0.8, label="Magnitud ≥ 7.0"
        )
        fig.colorbar(puntos, ax=ax, label="Magnitud")
    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")
    ax.set_title("Distribución geográfica de los eventos sísmicos")
    ax.legend()
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# =========================================================
# PESTAÑA 3: VALIDACIÓN ESTADÍSTICA
# =========================================================
with tab3:
    st.header("Validación estadística")
    st.write(
        "En la Tarea 3 se aplicaron dos pruebas: la prueba t de Welch para "
        "comparar magnitudes según el estado del registro y la prueba "
        "chi-cuadrado para revisar si el tipo de evento cambia según el año."
    )

    st.subheader("A. Prueba t de Welch: magnitud según estado del registro")
    datos_welch = df_filtrado.dropna(subset=["Status", "Magnitude"])
    grupos_status = datos_welch["Status"].unique()

    if len(grupos_status) == 2:
        nombre1, nombre2 = sorted(grupos_status)
        grupo1 = datos_welch.loc[datos_welch["Status"] == nombre1, "Magnitude"]
        grupo2 = datos_welch.loc[datos_welch["Status"] == nombre2, "Magnitude"]

        if len(grupo1) >= 2 and len(grupo2) >= 2:
            t_stat, p_val = stats.ttest_ind(grupo1, grupo2, equal_var=False)
            a, b, c = st.columns(3)
            a.metric(f"Promedio {nombre1}", f"{grupo1.mean():.3f}")
            b.metric(f"Promedio {nombre2}", f"{grupo2.mean():.3f}")
            c.metric("Valor p", f"{p_val:.3e}")

            st.write(f"Registros en {nombre1}: {len(grupo1):,}")
            st.write(f"Registros en {nombre2}: {len(grupo2):,}")
            st.write(f"Resultado de la prueba: t = {t_stat:.3f}")

            if p_val < 0.05:
                st.success(
                    "Interpretación: los datos muestran una diferencia estadística "
                    "entre las magnitudes promedio de los dos estados del registro. "
                    "Esto no significa que el estado del registro cause una magnitud mayor."
                )
            else:
                st.info(
                    "Interpretación: con estos registros no se encontró evidencia "
                    "suficiente de una diferencia entre las magnitudes promedio."
                )
        else:
            st.warning("No hay suficientes registros en cada grupo para aplicar la prueba t.")
    else:
        st.warning(
            "La prueba t necesita que los filtros dejen exactamente dos categorías "
            "de Status (por ejemplo, Automatic y Reviewed). Amplía los filtros."
        )

    st.divider()
    st.subheader("B. Prueba chi-cuadrado: año y tipo de evento")
    datos_chi = df_filtrado.dropna(subset=["Año", "Type"]).copy()
    tabla = pd.crosstab(datos_chi["Año"], datos_chi["Type"])

    # La prueba necesita al menos dos años y dos tipos con observaciones.
    tabla = tabla.loc[tabla.sum(axis=1) > 0, tabla.sum(axis=0) > 0]
    if tabla.shape[0] >= 2 and tabla.shape[1] >= 2:
        chi2, p_chi, gl, esperadas = stats.chi2_contingency(tabla)
        c1, c2, c3 = st.columns(3)
        c1.metric("Valor chi-cuadrado", f"{chi2:.2f}")
        c2.metric("Valor p", f"{p_chi:.3e}")
        c3.metric("Grados de libertad", f"{gl}")
        celdas_pequenas = int((esperadas < 5).sum())
        total_celdas = int(esperadas.size)
        st.write(
            f"Celdas con frecuencia esperada menor que 5: "
            f"{celdas_pequenas} de {total_celdas}."
        )
        if p_chi < 0.05:
            st.success(
                "Interpretación: se observa una asociación estadística entre el año "
                "y el tipo de evento. Es decir, la distribución de tipos no es igual "
                "en todos los años. Esto no demuestra que el año cause el tipo de evento."
            )
        else:
            st.info(
                "Interpretación: no se encontró evidencia suficiente de una asociación "
                "entre el año y el tipo de evento."
            )
        if celdas_pequenas > 0:
            st.warning(
                "Precaución: algunas frecuencias esperadas son menores que 5. "
                "El resultado de chi-cuadrado debe interpretarse con cuidado."
            )
        with st.expander("Ver tabla de frecuencias por año y tipo"):
            st.dataframe(tabla, use_container_width=True)
    else:
        st.warning(
            "Se necesitan al menos dos años y dos tipos de evento para calcular "
            "la prueba chi-cuadrado. Amplía los filtros."
        )

    st.caption(
        "Las pruebas se recalculan con los registros que quedan después de aplicar "
        "los filtros laterales. Un valor p menor que 0.05 se interpreta como evidencia "
        "estadística de diferencia o asociación, no como prueba de causalidad."
    )

# =========================================================
# PESTAÑA 4: HALLAZGOS Y NARRATIVA
# =========================================================
with tab4:
    st.header("Hallazgos del análisis")
    st.write(
        "Esta sección resume los resultados en un lenguaje sencillo para "
        "personas que no necesitan conocimientos estadísticos."
    )

    # Cifras calculadas con el dataset completo para mantener el contexto
    # general del estudio, sin confundirlas con los filtros actuales.
    total_original = len(df)
    promedio_original = df["Magnitude"].mean()
    desviacion_original = df["Magnitude"].std()
    tipos_originales = df["Type"].value_counts()
    porcentaje_principal = (
        100 * tipos_originales.iloc[0] / total_original
        if len(tipos_originales) else 0
    )
    fuertes_originales = int((df["Magnitude"] >= 7.0).sum())

    st.markdown("### ¿Qué analicé?")
    st.write(
        f"Se estudió una base de datos con {total_original:,} registros de eventos "
        "sísmicos ocurridos entre 1965 y 2016. La información incluye la ubicación "
        "geográfica, la profundidad, la magnitud, el tipo de evento y otros datos "
        "sobre cómo fue registrado cada movimiento. El propósito fue conocer cómo "
        "se distribuyen los terremotos, qué magnitudes presentan y en qué zonas "
        "se registraron los eventos más fuertes."
    )

    st.markdown("### ¿Qué encontré?")
    tipo_mas_frecuente = tipos_originales.index[0] if len(tipos_originales) else "No disponible"
    st.write(
        f"El tipo de registro más frecuente es {tipo_mas_frecuente}, que representa "
        f"aproximadamente el {porcentaje_principal:.1f}% de la base. La magnitud "
        f"promedio de todos los registros es {promedio_original:.2f}, con una "
        f"desviación estándar de {desviacion_original:.2f}. Además, se identificaron "
        f"{fuertes_originales:,} eventos con magnitud igual o superior a 7.0. "
        "El análisis también muestra que los registros cuentan con distintas "
        "mediciones y niveles de información disponible."
    )

    st.markdown("### ¿Qué significa?")
    st.write(
        "Estos resultados muestran que la mayoría de los registros corresponden "
        "a un mismo tipo de evento, pero también existen otros eventos menos comunes. "
        "La presencia de terremotos de magnitud igual o superior a 7.0 permite "
        "reconocer episodios de gran intensidad que merecen atención en el análisis "
        "geográfico. Las diferencias entre las mediciones disponibles indican que "
        "no todos los eventos fueron documentados con el mismo nivel de detalle."
    )

    st.markdown("### ¿Qué se recomendaría?")
    st.write(
        "Se recomienda prestar atención a las zonas donde se agrupan los eventos "
        "de mayor magnitud, mejorar la revisión de los registros que tienen datos "
        "faltantes y continuar comparando la información por año y tipo de evento. "
        "Los resultados pueden servir como punto de partida para estudios más "
        "detallados, pero no deben utilizarse por sí solos para predecir cuándo "
        "ocurrirá un terremoto."
    )

    st.divider()
    st.subheader("Gráficos que apoyan los hallazgos")

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("**Tipos de eventos registrados**")
        conteo_h = df_filtrado["Type"].value_counts()
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(x=conteo_h.values, y=conteo_h.index,
                    hue=conteo_h.index, palette="viridis",
                    legend=False, ax=ax)
        ax.set_xlabel("Cantidad de registros")
        ax.set_ylabel("Tipo de evento")
        ax.set_title("Eventos por categoría (filtros activos)")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with col_b:
        st.markdown("**Magnitudes de los eventos registrados**")
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.histplot(
            df_filtrado["Magnitude"].dropna(),
            bins=20, kde=True, ax=ax
        )
        ax.set_xlabel("Magnitud")
        ax.set_ylabel("Cantidad de eventos")
        ax.set_title("Distribución de las magnitudes (filtros activos)")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    st.caption(
        "La narrativa general se calcula con la base completa; los dos gráficos "
        "de apoyo se actualizan según los filtros seleccionados."
    )
