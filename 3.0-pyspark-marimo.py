import marimo

__generated_with = "0.23.4"
app = marimo.App(width="full")


@app.cell
def _():
    import marimo as mo
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F
    from pyspark.sql.window import Window
    import pandas as pd
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mticker
    import seaborn as sns
    import requests
    import os
    import sys
    import warnings

    # Configuraciones de Estilo
    warnings.filterwarnings('ignore')
    sns.set_theme(style='whitegrid', palette='tab10', font_scale=1.1)
    return F, SparkSession, mo, os, plt, requests, sns, sys


@app.cell
def _(mo):
    mo.md(r"""
    # ⚡ Analítica de Movilidad Urbana con PySpark y Marimo
    ## NYC Yellow Taxi — Trip Records 2024

    Este notebook migra el análisis de registros de taxis de NYC a **Marimo**, permitiendo visualizar tanto el código como los resultados interactivos.
    """)
    return


@app.cell
def _(mo):
    mo.md("### 1. Configuración del Entorno")
    return


@app.cell
def _(os, sys):
    # Configuración de Entorno para Spark en Windows
    os.environ['PYSPARK_PYTHON'] = sys.executable
    os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable
    os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'
    return


@app.cell
def _(SparkSession, mo):
    code_setup = """# Inicialización de la Sesión de Spark
spark = (
    SparkSession.builder
    .appName('NYC_Taxi_Marimo_2024')
    .master('local[*]')
    .config('spark.sql.shuffle.partitions', '8')
    .config('spark.driver.memory', '4g')
    .config('spark.driver.host', '127.0.0.1')
    .config('spark.driver.bindAddress', '127.0.0.1')
    .getOrCreate()
)
spark.sparkContext.setLogLevel('ERROR')"""

    spark = (
        SparkSession.builder
        .appName('NYC_Taxi_Marimo_2024')
        .master('local[*]')
        .config('spark.sql.shuffle.partitions', '8')
        .config('spark.driver.memory', '4g')
        .config('spark.driver.host', '127.0.0.1')
        .config('spark.driver.bindAddress', '127.0.0.1')
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel('ERROR')

    res_setup = mo.vstack([
        mo.accordion({"Ver Código de Inicialización": mo.code(code_setup)}),
        mo.md(f"✅ **Spark {spark.version}** iniciado correctamente.")
    ])
    return code_setup, res_setup, spark


@app.cell
def _(res_setup):
    res_setup
    return


@app.cell
def _(mo):
    mo.md("### 2. Ingesta de Datos")
    return


@app.cell
def _(FILENAME, mo, os, requests, spark):
    URL = 'https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet'
    FILENAME_PATH = 'data/raw/yellow_taxi_2024_enero.parquet'

    code_ingestion = f"""# Descarga y Carga de Datos
URL = '{URL}'
FILENAME = '{FILENAME_PATH}'

def download_if_not_exists(url, filename):
    if not os.path.exists(filename):
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with requests.get(url, stream=True) as r:
            with open(filename, 'wb') as f:
                for chunk in r.iter_content(chunk_size=1024*1024):
                    f.write(chunk)

download_if_not_exists(URL, FILENAME)
df = spark.read.parquet(FILENAME)"""

    def download_if_not_exists(url, filename):
        if not os.path.exists(filename):
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            try:
                with requests.get(url, stream=True, timeout=120) as r:
                    r.raise_for_status()
                    with open(filename, 'wb') as f:
                        for chunk in r.iter_content(chunk_size=1024*1024):
                            f.write(chunk)
                return f"✅ Descargado: {os.path.getsize(filename)/1024**2:.1f} MB"
            except Exception as e:
                return f"❌ Error al descargar: {e}"
        else:
            return f"📦 Archivo ya existe: {filename}"

    status_download = download_if_not_exists(URL, FILENAME_PATH)
    
    if os.path.exists(FILENAME_PATH):
        df = spark.read.parquet(FILENAME_PATH)
        info_df = mo.md(f"📊 **Filas cargadas:** {df.count():,} | **Columnas:** {len(df.columns)}")
    else:
        df = None
        info_df = mo.md(f"⚠️ {status_download}")

    res_ingestion = mo.vstack([
        mo.accordion({"Ver Código de Ingesta": mo.code(code_ingestion)}),
        mo.md(status_download),
        info_df
    ])
    return (
        FILENAME_PATH,
        code_ingestion,
        df,
        download_if_not_exists,
        info_df,
        res_ingestion,
        status_download,
    )


@app.cell
def _(res_ingestion):
    res_ingestion
    return


@app.cell
def _(mo):
    mo.md("### 3. Limpieza de Datos")
    return


@app.cell
def _(F, df, mo):
    mo.stop(df is None, mo.md("Esperando carga de datos..."))

    code_cleaning = """# Reglas de Limpieza
df_clean = (
    df
    .filter(F.year('tpep_pickup_datetime') == 2024)
    .filter(F.month('tpep_pickup_datetime') == 1)
    .filter(F.col('trip_distance').between(0.1, 100))
    .filter(F.col('fare_amount').between(1, 500))
    .filter(F.col('passenger_count').between(1, 6))
    .filter(F.col('total_amount') > 0)
)"""

    df_clean = (
        df
        .filter(F.year('tpep_pickup_datetime') == 2024)
        .filter(F.month('tpep_pickup_datetime') == 1)
        .filter(F.col('trip_distance').between(0.1, 100))
        .filter(F.col('fare_amount').between(1, 500))
        .filter(F.col('passenger_count').between(1, 6))
        .filter(F.col('total_amount') > 0)
    )

    original = df.count()
    limpios = df_clean.count()

    res_cleaning = mo.vstack([
        mo.accordion({"Ver Código de Limpieza": mo.code(code_cleaning)}),
        mo.stat(
            label="Registros Limpios",
            value=f"{limpios:,}",
            caption=f"Eliminados: {original - limpios:,} ({(original - limpios)/original:.1%})"
        )
    ])
    return code_cleaning, df_clean, limpios, original, res_cleaning


@app.cell
def _(res_cleaning):
    res_cleaning
    return


@app.cell
def _(mo):
    mo.md("### 4. Ingeniería de Características")
    return


@app.cell
def _(F, df_clean, mo):
    code_fe = """# Creación de Características (Features)
df_feat = df_clean.withColumns({
    'hora'         : F.hour('tpep_pickup_datetime'),
    'dia_semana'   : F.dayofweek('tpep_pickup_datetime'),
    'duracion_min' : (F.unix_timestamp('tpep_dropoff_datetime') - 
                      F.unix_timestamp('tpep_pickup_datetime')) / 60,
    'tipo_pago'    : F.when(F.col('payment_type')==1, 'Tarjeta')
                      .when(F.col('payment_type')==2, 'Efectivo')
                      .otherwise('Otro'),
    'franja'       : F.when(F.col('hora').between(6,11), 'Mañana')
                      .when(F.col('hora').between(12,17), 'Tarde')
                      .when(F.col('hora').between(18,22), 'Noche')
                      .otherwise('Madrugada')
})
df_feat.createOrReplaceTempView('taxi')"""

    df_feat = df_clean.withColumns({
        'hora'         : F.hour('tpep_pickup_datetime'),
        'dia_semana'   : F.dayofweek('tpep_pickup_datetime'),
        'duracion_min' : (F.unix_timestamp('tpep_dropoff_datetime') - 
                          F.unix_timestamp('tpep_pickup_datetime')) / 60,
        'tipo_pago'    : F.when(F.col('payment_type')==1, 'Tarjeta')
                          .when(F.col('payment_type')==2, 'Efectivo')
                          .otherwise('Otro'),
        'franja'       : F.when(F.col('hora').between(6,11), 'Mañana')
                          .when(F.col('hora').between(12,17), 'Tarde')
                          .when(F.col('hora').between(18,22), 'Noche')
                          .otherwise('Madrugada')
    })

    df_feat.createOrReplaceTempView('taxi')

    res_fe = mo.vstack([
        mo.accordion({"Ver Código de Feature Engineering": mo.code(code_fe)}),
        mo.md("✅ Vista SQL 'taxi' registrada con nuevas columnas."),
        mo.as_html(df_feat.select('hora','dia_semana','duracion_min','tipo_pago','franja').limit(5).toPandas())
    ])
    return code_fe, df_feat, res_fe


@app.cell
def _(res_fe):
    res_fe
    return


@app.cell
def _(mo):
    mo.md("### 5. Laboratorio de Análisis")
    return


@app.cell
def _(mo, plt, sns, spark):
    code_ej1 = """# Ejercicio 1: Demanda por Día de la Semana
ej1_df = spark.sql(\"\"\"
    SELECT dia_semana, COUNT(*) AS total_viajes, ROUND(SUM(total_amount), 2) AS ingreso_total
    FROM taxi 
    GROUP BY dia_semana 
    ORDER BY total_viajes DESC
\"\"\").toPandas()

# Mapeo y ordenación
dias_map = {1:'Dom', 2:'Lun', 3:'Mar', 4:'Mié', 5:'Jue', 6:'Vie', 7:'Sáb'}
ej1_df['nombre_dia'] = ej1_df['dia_semana'].map(dias_map)
orden_dias = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
ej1_plot_data = ej1_df.set_index('nombre_dia').reindex(orden_dias).reset_index()

# Visualización
plt.figure(figsize=(10, 5))
sns.barplot(data=ej1_plot_data, x='nombre_dia', y='total_viajes', palette='viridis')
plt.title('Total de Viajes por Día de la Semana')
plt.show()"""

    try:
        ej1_df = spark.sql("""
            SELECT dia_semana, COUNT(*) AS total_viajes, ROUND(SUM(total_amount), 2) AS ingreso_total
            FROM taxi 
            GROUP BY dia_semana 
            ORDER BY total_viajes DESC
        """).toPandas()

        dias_map = {1:'Dom', 2:'Lun', 3:'Mar', 4:'Mié', 5:'Jue', 6:'Vie', 7:'Sáb'}
        ej1_df['nombre_dia'] = ej1_df['dia_semana'].map(dias_map)
        orden_dias = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
        ej1_plot_data = ej1_df.set_index('nombre_dia').reindex(orden_dias).reset_index()

        fig1, ax1 = plt.subplots(figsize=(10, 5))
        sns.barplot(data=ej1_plot_data, x='nombre_dia', y='total_viajes', palette='viridis', ax=ax1)
        ax1.set_title('Total de Viajes por Día de la Semana')
        
        dia_max = ej1_plot_data.iloc[ej1_plot_data['total_viajes'].idxmax()]['nombre_dia']
        viajes_max = ej1_plot_data['total_viajes'].max()

        res1 = mo.vstack([
            mo.md("#### Ejercicio 1: Demanda por Día de la Semana"),
            mo.accordion({"Ver Código": mo.code(code_ej1)}),
            mo.as_html(fig1),
            mo.md(f"**Insight:** El día con más viajes es el **{dia_max}** con **{viajes_max:,}** viajes.")
        ])
    except Exception as e:
        res1 = mo.md(f"❌ **Error en Ejercicio 1:** {e}")
    return code_ej1, ej1_df, res1


@app.cell
def _(res1):
    res1
    return


@app.cell
def _(mo):
    mo.md("#### Ejercicio 2: Top Zonas de Recogida")
    num_zonas = mo.ui.slider(5, 20, value=10, label="Selecciona el Top de Zonas")
    return (num_zonas,)


@app.cell
def _(mo, num_zonas, plt, sns, spark):
    code_ej2 = f"""# Ejercicio 2: Top Zonas de Recogida
ej2_df = spark.sql(f\"\"\"
    SELECT PULocationID, COUNT(*) AS total_viajes
    FROM taxi 
    GROUP BY PULocationID 
    ORDER BY total_viajes DESC 
    LIMIT {{num_zonas.value}}
\"\"\").toPandas()

plt.figure(figsize=(10, 6))
sns.barplot(data=ej2_df, y=ej2_df['PULocationID'].astype(str), x='total_viajes', palette='magma')
plt.show()"""

    try:
        ej2_df = spark.sql(f"""
            SELECT PULocationID, COUNT(*) AS total_viajes
            FROM taxi 
            GROUP BY PULocationID 
            ORDER BY total_viajes DESC 
            LIMIT {num_zonas.value}
        """).toPandas()

        fig2, ax2 = plt.subplots(figsize=(10, 6))
        sns.barplot(data=ej2_df, y=ej2_df['PULocationID'].astype(str), x='total_viajes', palette='magma', ax=ax2)
        ax2.set_title(f'Top {num_zonas.value} Zonas de Recogida')

        res2 = mo.vstack([
            mo.accordion({"Ver Código": mo.code(code_ej2)}),
            mo.as_html(fig2),
            mo.md(f"**Insight:** Las zonas más activas son **{', '.join(ej2_df['PULocationID'].astype(str).head(3))}**.")
        ])
    except Exception as e:
        res2 = mo.md(f"❌ **Error en Ejercicio 2:** {e}")
    return code_ej2, ej2_df, res2


@app.cell
def _(num_zonas, res2):
    mo.vstack([num_zonas, res2])
    return


@app.cell
def _(mo, plt, sns, spark):
    code_ej3 = """# Ejercicio 3: Duración por Franja y Pago
ej3_df = spark.sql(\"\"\"
    SELECT franja, tipo_pago, AVG(duracion_min) AS duracion_promedio
    FROM taxi 
    WHERE duracion_min > 0 AND duracion_min < 120
    GROUP BY franja, tipo_pago
\"\"\").toPandas()

plt.figure(figsize=(12, 5))
sns.barplot(data=ej3_df, x='franja', y='duracion_promedio', hue='tipo_pago', palette='Set1')
plt.show()"""

    try:
        ej3_df = spark.sql("""
            SELECT franja, tipo_pago, AVG(duracion_min) AS duracion_promedio
            FROM taxi 
            WHERE duracion_min > 0 AND duracion_min < 120
            GROUP BY franja, tipo_pago
        """).toPandas()

        fig3, ax3 = plt.subplots(figsize=(12, 5))
        sns.barplot(data=ej3_df, x='franja', y='duracion_promedio', hue='tipo_pago', palette='Set1', ax=ax3)
        ax3.set_title('Duración Promedio de Viajes por Franja y Pago')

        res3 = mo.vstack([
            mo.md("#### Ejercicio 3: Duración por Franja y Pago"),
            mo.accordion({"Ver Código": mo.code(code_ej3)}),
            mo.as_html(fig3)
        ])
    except Exception as e:
        res3 = mo.md(f"❌ **Error en Ejercicio 3:** {e}")
    return code_ej3, ej3_df, res3


@app.cell
def _(res3):
    res3
    return


@app.cell
def _(mo):
    min_viajes_hm = mo.ui.number(100, 5000, step=100, value=1000, label="Mínimo de viajes para el Heatmap")
    return (min_viajes_hm,)


@app.cell
def _(min_viajes_hm, mo, plt, sns, spark):
    code_ej4 = f"""# Ejercicio 4: Heatmap de Propinas
ej4_df = spark.sql(f\"\"\"
    SELECT passenger_count, franja, AVG(tip_amount / total_amount * 100) AS pct_propina, COUNT(*) AS viajes
    FROM taxi 
    WHERE tipo_pago = 'Tarjeta' AND total_amount > 0
    GROUP BY passenger_count, franja 
    HAVING viajes > {{min_viajes_hm.value}}
\"\"\").toPandas()

pivot_df = ej4_df.pivot(index='passenger_count', columns='franja', values='pct_propina')
sns.heatmap(pivot_df, annot=True, fmt='.1f', cmap='YlGnBu')"""

    try:
        ej4_df = spark.sql(f"""
            SELECT passenger_count, franja, AVG(tip_amount / total_amount * 100) AS pct_propina, COUNT(*) AS viajes
            FROM taxi 
            WHERE tipo_pago = 'Tarjeta' AND total_amount > 0
            GROUP BY passenger_count, franja 
            HAVING viajes > {min_viajes_hm.value}
        """).toPandas()

        if not ej4_df.empty:
            pivot_df = ej4_df.pivot(index='passenger_count', columns='franja', values='pct_propina')
            fig4, ax4 = plt.subplots(figsize=(10, 6))
            sns.heatmap(pivot_df, annot=True, fmt='.1f', cmap='YlGnBu', ax=ax4)
            ax4.set_title('Porcentaje de Propina Promedio (%)')
            vis4 = mo.as_html(fig4)
        else:
            vis4 = mo.md("⚠️ Datos insuficientes para el heatmap.")

        res4 = mo.vstack([
            mo.md("#### Ejercicio 4: Análisis de Propinas (Heatmap)"),
            mo.accordion({"Ver Código": mo.code(code_ej4)}),
            vis4
        ])
    except Exception as e:
        res4 = mo.md(f"❌ **Error en Ejercicio 4:** {e}")
    return code_ej4, ej4_df, res4


@app.cell
def _(min_viajes_hm, res4):
    mo.vstack([min_viajes_hm, res4])
    return


@app.cell
def _(mo, plt, sns, spark):
    code_ej5 = """# Ejercicio 5: Evolución Diaria
ej5_df = spark.sql(\"\"\"
    SELECT DAY(tpep_pickup_datetime) AS dia, COUNT(*) AS viajes, SUM(total_amount) AS ingresos
    FROM taxi 
    GROUP BY dia 
    ORDER BY dia
\"\"\").toPandas()

fig, ax1 = plt.subplots(figsize=(14, 6))
ax2 = ax1.twinx()
sns.lineplot(data=ej5_df, x='dia', y='viajes', ax=ax1, color='steelblue', marker='o')
sns.lineplot(data=ej5_df, x='dia', y='ingresos', ax=ax2, color='darkorange', marker='s')"""

    try:
        ej5_df = spark.sql("""
            SELECT DAY(tpep_pickup_datetime) AS dia, COUNT(*) AS viajes, SUM(total_amount) AS ingresos
            FROM taxi 
            GROUP BY dia 
            ORDER BY dia
        """).toPandas()

        fig5, ax5a = plt.subplots(figsize=(14, 6))
        ax5b = ax5a.twinx()

        sns.lineplot(data=ej5_df, x='dia', y='viajes', ax=ax5a, color='steelblue', marker='o', label='Viajes')
        sns.lineplot(data=ej5_df, x='dia', y='ingresos', ax=ax5b, color='darkorange', marker='s', label='Ingresos')

        ax5a.set_title('Evolución Diaria: Viajes vs Ingresos')
        ax5a.set_xlabel('Día del Mes')
        ax5a.set_ylabel('Viajes', color='steelblue')
        ax5b.set_ylabel('Ingresos (USD)', color='darkorange')

        res5 = mo.vstack([
            mo.md("#### Ejercicio 5: Evolución Diaria"),
            mo.accordion({"Ver Código": mo.code(code_ej5)}),
            mo.as_html(fig5)
        ])
    except Exception as e:
        res5 = mo.md(f"❌ **Error en Ejercicio 5:** {e}")
    return code_ej5, ej5_df, res5


@app.cell
def _(res5):
    res5
    return


@app.cell
def _(mo, spark):
    def stop_spark():
        spark.stop()
        return "✅ Sesión de Spark cerrada."

    btn_stop = mo.ui.button(label="Cerrar Sesión de Spark", on_click=stop_spark)

    footer = mo.vstack([
        mo.md("---"),
        mo.md("**Finalizar:**"),
        btn_stop
    ])
    return (footer,)


@app.cell
def _(footer):
    footer
    return


if __name__ == "__main__":
    app.run()
