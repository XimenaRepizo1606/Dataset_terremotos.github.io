# 🌍 Dashboard de terremotos relevantes, 1965-2016

[![Abrir en Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://TU-APP.streamlit.app)

**🔗 Dashboard en línea:** [https://TU-APP.streamlit.app](https://datasetterremotosappio-jeaec2pryuk9ia9pstmec2.streamlit.app/)

![Captura del dashboard](Imagen_1dashboard.png)
![Captura del dashboard](Imagen_2dashboard.jpeg)
![Captura del dashboard](Imagen_3dashboard.jpeg)
![Captura del dashboard](Imagen_4dashboard.jpeg)
![Captura del dashboard](Imagen_5dashboard.jpeg)

## 📖 Descripción del proyecto

Este proyecto es un dashboard interactivo hecho con **Streamlit** que responde una pregunta central: **¿dónde se concentran los terremotos más fuertes del mundo?** Permite explorar los sismos registrados entre 1965 y 2016, filtrarlos por tipo de evento, estado del registro, magnitud y año, y ver cómo cambian las métricas y las gráficas al instante.

El dataset utilizado es **«Terremotos relevantes, 1965-2016»**, publicado por el Centro Nacional de Información Sísmica de EE. UU. (NEIC). Contiene 23.412 registros de todos los sismos de magnitud 5,5 o más, con fecha, hora, ubicación, profundidad y magnitud.

Se eligió este dataset porque trata un fenómeno natural que afecta a millones de personas, tiene suficientes datos para un análisis exploratorio completo (EDA) y combina variables numéricas, categóricas y geográficas. El dashboard parte del análisis de la **Tarea 3** (archivo `Tarea_3_Ximena_Repizo.ipynb`) y lo convierte en una herramienta que cualquier persona puede explorar.

## 🧭 Secciones del dashboard

- **Filtros (sidebar):** tipo de evento, estado del registro, rango de magnitud y rango de años.
- **Exploración de datos:** tabla filtrable y métricas de conteo, media y desviación estándar.
- **Visualizaciones:** mapa de sismos fuertes, zonas con más sismos, boxplot, barras, violín, pie y dispersión.
- **Validación estadística:** prueba t de Welch explicada en lenguaje claro.
- **Hallazgos:** resumen para público no técnico.

## 🔎 Hallazgos principales del EDA

1. **Los sismos fuertes se agrupan en franjas del planeta.** De 23.412 sismos, 738 alcanzaron magnitud 7,0 o más, y se concentran sobre todo en el Pacífico occidental.
2. **La zona con más sismos fuertes es la cuadrícula `Lat -20 / Lon 160`**, con 65 eventos, seguida por `Lat -10 / Lon 150` (46) y `Lat 0 / Lon 120` (37).
3. **Casi todo el catálogo son terremotos (99,2 %).** El resto son explosiones, principalmente nucleares.
4. **La mayoría de los sismos son moderados.** La mitad central tiene magnitud entre 5,6 y 6,0; los muy grandes son poco frecuentes.
5. **Los registros automáticos y los revisados difieren, pero poco.** Según la prueba t de Welch, la diferencia es real (valor p menor a 0,0001) pero pequeña: 6,01 frente a 5,87 de magnitud promedio.

> Limitaciones: el catálogo solo incluye sismos de magnitud 5,5 o más, las zonas son cuadrículas de 10° × 10° y no países, y una correlación entre variables no implica causalidad.

## 💻 Instalación y ejecución local

Requisitos: tener **Python 3.11 o superior** y **Git** instalados.

1. **Descarga el proyecto.** En GitHub presiona **Code → Download ZIP** y descomprímelo. También puedes clonarlo:
   ```bash
   git clone https://github.com/XimenaRepizo1606/Dataset_terremotos.github.io.git
   cd Dataset_terremotos.github.io
   ```
2. **Crea un entorno virtual:**
   ```bash
   python -m venv venv
   ```
3. **Actívalo.**
   - Windows (PowerShell):
     ```powershell
     Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
     .\venv\Scripts\Activate.ps1
     ```
   - Mac o Linux:
     ```bash
     source venv/bin/activate
     ```
4. **Instala las dependencias:**
   ```bash
   python -m pip install -r requirements.txt
   ```
5. **Ejecuta el dashboard:**
   ```bash
   python -m streamlit run app.py
   ```
6. Se abrirá el navegador en `http://localhost:8501`. Para detenerlo, presiona `Ctrl + C` en la terminal.

Asegúrate de que `database.csv` esté en la misma carpeta que `app.py`.

## 📁 Estructura del repositorio

```text
├── app.py                         # Código del dashboard
├── database.csv                   # Dataset NEIC 1965-2016
├── requirements.txt               # Dependencias
├── Tarea_3_Ximena_Repizo.ipynb    # Análisis exploratorio (EDA)
├── Imagen_1dashboard.png          # Captura del dashboard
├── Imagen_2dashboard.png          # Captura del dashboard
├── Imagen_3dashboard.png          # Captura del dashboard
├── Imagen_4dashboard.png          # Captura del dashboard
├── Imagen_5dashboard.png          # Captura del dashboard
└── README.md                      # Documentación del proyecto
```

## 🎓 Autoría

- **Estudiante:** Ximena Del Pilar Repizo Tovar
- **Curso:** Programación para el análisis de datos (código 203008069_30)
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Tutor:** Marco Fidel Pechené Rodríguez
- **Fecha:** 5 de diciembre de 2026

**Fuente de los datos:** NEIC, «Significant Earthquakes, 1965-2016».
