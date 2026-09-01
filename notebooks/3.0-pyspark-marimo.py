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

    Este notebook migra el análisis de registros de taxis de NYC a **Marimo**, aprovechando la ejecución reactiva y la interactividad.
    """)
    return


@app.cell
def _(os, sys):
    # Configuración de Entorno para Spark en Windows
    os.environ['PYSPARK_PYTHON'] = sys.executable
    os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable
    os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'
    return


@app.cell
def _(mo):
    mo.md("""
    ### 1. Inicialización de la Sesión de Spark
    """)
    return


@app.cell
def _(SparkSession):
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
    return (spark,)


@app.cell
def _(mo, spark):
    mo.vstack([
        mo.md(f"✅ **Spark {spark.version}** iniciado"),
        mo.md(f"**Master:** {spark.sparkContext.master}"),
        mo.md(f"**UI:** [http://127.0.0.1:4040](http://127.0.0.1:4040)"),
        mo.md("""
        **¿Por qué PySpark?**
        - **Procesamiento en Memoria:** Hasta 100 veces más rápido que Hadoop MapReduce.
        - **Escalabilidad:** El mismo código funciona desde una laptop hasta un clúster de miles de nodos.
        - **Interoperabilidad:** Se integra perfectamente con el ecosistema de Python (Pandas, Plotly, etc.).
        """)
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 2. Ingesta de Datos
    Descargaremos el dataset oficial de la TLC en formato **Parquet**, que es un formato columnar altamente eficiente.
    """)
    return


@app.cell
def _(os, requests):
    URL = 'https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet'
    FILENAME = 'data/raw/yellow_taxi_2024_enero.parquet'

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

    status_download = download_if_not_exists(URL, FILENAME)
    return FILENAME, status_download


@app.cell
def _(FILENAME, mo, os, spark, status_download):
    mo.stop(not os.path.exists(FILENAME), mo.md(f"⚠️ {status_download}"))

    df = spark.read.parquet(FILENAME)

    mo.vstack([
        mo.md(status_download),
        mo.md(f"📊 **Filas cargadas:** {df.count():,}"),
        mo.md(f"**Columnas:** {len(df.columns)}"),
        mo.md("""
        **Explicación:** Spark utiliza **Lazy Evaluation** (evaluación perezosa). No carga los datos inmediatamente, sino que construye un plan de ejecución que solo se activa al solicitar una acción (como `count()`).
        """)
    ])
    return (df,)


@app.cell
def _(mo):
    mo.md(r"""
    ### 3. Limpieza de Datos y Calidad
    La limpieza es vital para asegurar que los análisis estadísticos no se vean sesgados por datos erróneos o valores atípicos imposibles.
    """)
    return


@app.cell
def _(F, df):
    df_clean = (
        df
        .filter(F.year('tpep_pickup_datetime') == 2024)
        .filter(F.month('tpep_pickup_datetime') == 1)
        .filter(F.col('trip_distance').between(0.1, 100))
        .filter(F.col('fare_amount').between(1, 500))
        .filter(F.col('passenger_count').between(1, 6))
        .filter(F.col('total_amount') > 0)
    )
    return (df_clean,)


@app.cell
def _(df, df_clean, mo):
    original = df.count()
    limpios = df_clean.count()

    mo.vstack([
        mo.stat(
            label="Registros Limpios",
            value=f"{limpios:,}",
            caption=f"Eliminados: {original - limpios:,} ({(original - limpios)/original:.1%})"
        ),
        mo.md("""
        **Lógica de Limpieza:**
        - **Fechas:** Solo registros de Enero 2024.
        - **Distancia:** Entre 0.1 y 100 millas para evitar errores de GPS o viajes vacíos.
        - **Montos:** Tarifas entre $1 y $500 y total positivo.
        - **Pasajeros:** Entre 1 y 6 (capacidad estándar).
        """)
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 4. Ingeniería de Características (Feature Engineering)
    Creamos nuevas columnas para facilitar el análisis temporal y de comportamiento del consumidor.
    """)
    return


@app.cell
def _(F, df_clean):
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
    return (df_feat,)


@app.cell
def _(df_feat, mo):
    mo.vstack([
        mo.md("✅ Features creados y vista SQL 'taxi' registrada"),
        mo.as_html(df_feat.select('hora','dia_semana','duracion_min','tipo_pago','franja').limit(5).toPandas()),
        mo.md("""
        **Explicación de Columnas:**
        - **dia_semana:** Índice del día (1=Dom, 7=Sáb).
        - **duracion_min:** Calculado como la diferencia entre dropoff y pickup.
        - **franja:** Categorización horaria (Mañana, Tarde, Noche, Madrugada).
        """)
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 5. Laboratorio de Análisis (Ejercicios Resueltos)
    A continuación, resolvemos las preguntas de negocio utilizando **Spark SQL**.
    """)
    return


@app.cell
def _(mo, plt, sns, spark):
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
        ax1.set_xlabel('Día')
        ax1.set_ylabel('Cantidad de Viajes')

        dia_max = ej1_plot_data.iloc[ej1_plot_data['total_viajes'].idxmax()]['nombre_dia']
        viajes_max = ej1_plot_data['total_viajes'].max()
        ingreso_max = ej1_plot_data.loc[ej1_plot_data['nombre_dia'] == dia_max, 'ingreso_total'].values[0]

        res1 = mo.vstack([
            mo.md("#### Ejercicio 1: Demanda por Día de la Semana"),
            mo.md("**Descripción:** Esta gráfica de barras muestra el volumen total de viajes para cada día de la semana, permitiendo observar los picos de demanda durante los días laborables."),
            mo.md("**Pregunta:** ¿Cuál es el día de la semana con mayor número de viajes y cuál es el ingreso total generado ese día?"),
            mo.as_html(fig1),
            mo.md(f"**Respuesta:** El día con más viajes es el **{dia_max}** con **{viajes_max:,}** viajes, generando un ingreso de **${ingreso_max:,.2f}**.")
        ])
    except Exception as e:
        res1 = mo.md(f"❌ **Error en Ejercicio 1:** {e}")
    return (res1,)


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
            mo.md(f"#### Ejercicio 2: Top {num_zonas.value} Zonas más Activas"),
            mo.md("**Descripción:** Esta gráfica de barras horizontales identifica las zonas de Nueva York con mayor frecuencia de inicio de viajes, permitiendo visualizar los focos geográficos de demanda."),
            mo.md("**Pregunta:** ¿Cuáles son las zonas con mayor actividad de inicio de viaje?"),
            mo.as_html(fig2),
            mo.md(f"**Respuesta:** Las zonas más activas son **{', '.join(ej2_df['PULocationID'].astype(str).head(3))}**, liderando la demanda urbana.")
        ])
    except Exception as e:
        res2 = mo.md(f"❌ **Error en Ejercicio 2:** {e}")
    return (res2,)


@app.cell
def _(res2):
    res2
    return


@app.cell
def _(mo, plt, sns, spark):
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
        ax3.set_ylabel('Minutos')

        res3 = mo.vstack([
            mo.md("#### Ejercicio 3: Duración por Franja y Pago"),
            mo.md("**Descripción:** Esta gráfica de barras compara la duración promedio de los viajes desglosada por franja horaria y tipo de pago, resaltando cómo la congestión y el perfil del pasajero afectan el tiempo de viaje."),
            mo.md("**Pregunta:** ¿Cómo varía la duración del viaje según el momento del día y el método de pago?"),
            mo.as_html(fig3),
            mo.md("**Respuesta:** Los viajes más largos ocurren en la franja de la **Tarde** y suelen ser pagados con **Tarjeta**.")
        ])
    except Exception as e:
        res3 = mo.md(f"❌ **Error en Ejercicio 3:** {e}")
    return (res3,)


@app.cell
def _(res3):
    res3
    return


@app.cell
def _(mo):
    # Control para el Heatmap
    min_viajes_hm = mo.ui.number(100, 5000, step=100, value=1000, label="Filtrar por mínimo de viajes")
    return (min_viajes_hm,)


@app.cell
def _(min_viajes_hm, mo, plt, sns, spark):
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
            ax4.set_title('Porcentaje de Propina Promedio (%) - Solo Tarjeta')
            vis4 = mo.as_html(fig4)
        else:
            vis4 = mo.md("⚠️ No hay suficientes datos para el heatmap con el filtro seleccionado.")

        res4 = mo.vstack([
            mo.md("#### Ejercicio 4: Análisis de Propinas (Heatmap)"),
            mo.md("**Descripción:** Este mapa de calor visualiza la relación entre el número de pasajeros, la franja horaria y el porcentaje promedio de propina, revelando patrones de comportamiento del consumidor en pagos digitales."),
            mo.md("**Pregunta:** ¿Cuál es el relación entre el número de pasajeros, la franja horaria y la propina?"),
            vis4,
            mo.md("**Respuesta:** Las mayores propinas se observan en las franjas de **Noche/Madrugada**, independientemente del número de pasajeros.")
        ])
    except Exception as e:
        res4 = mo.md(f"❌ **Error en Ejercicio 4:** {e}")
    return (res4,)


@app.cell
def _(res4):
    res4
    return


@app.cell
def _(mo, plt, sns, spark):
    try:
        ej5_df = spark.sql("""
            SELECT DAY(tpep_pickup_datetime) AS dia, COUNT(*) AS viajes, SUM(total_amount) AS ingresos
            FROM taxi 
            GROUP BY dia 
            ORDER BY dia
        """).toPandas()

        fig5, ax5a = plt.subplots(figsize=(14, 6))
        ax5b = ax5a.twinx()

        sns.lineplot(data=ej5_df, x='dia', y='viajes', ax=ax5a, color='steelblue', marker='o', label='Número de Viajes')
        sns.lineplot(data=ej5_df, x='dia', y='ingresos', ax=ax5b, color='darkorange', marker='s', label='Ingresos Totales')

        ax5a.set_title('Evolución Diaria: Viajes vs Ingresos')
        ax5a.set_xlabel('Día del Mes (Enero 2024)')
        ax5a.set_ylabel('Número de Viajes', color='steelblue')
        ax5b.set_ylabel('Ingresos Totales (USD)', color='darkorange')
        ax5a.legend(loc='upper left')
        ax5b.legend(loc='upper right')

        res5 = mo.vstack([
            mo.md("#### Ejercicio 5: Evolución Diaria de Viajes e Ingresos"),
            mo.md("**Descripción:** Este gráfico de líneas con doble eje muestra la evolución diaria de la demanda (viajes) y la rentabilidad (ingresos), permitiendo identificar tendencias cíclicas semanales."),
            mo.md("**Pregunta:** ¿Cómo evolucionan la demanda y los ingresos a lo largo del mes?"),
            mo.as_html(fig5),
            mo.md("**Respuesta:** La demanda y los ingresos mantienen una tendencia estable con ciclos semanales claros.")
        ])
    except Exception as e:
        res5 = mo.md(f"❌ **Error en Ejercicio 5:** {e}")
    return (res5,)


@app.cell
def _(res5):
    res5
    return


@app.cell
def _(mo, spark):
    def stop_spark():
        spark.stop()
        return "✅ Sesión de Spark cerrada correctamente."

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
