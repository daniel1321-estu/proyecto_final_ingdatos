import os
import sys
import requests
import warnings
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Configurar ejecutables de Python para PySpark
os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable
os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'

# Configuraciones iniciales
warnings.filterwarnings('ignore')
sns.set_theme(style='whitegrid', palette='tab10', font_scale=1.1)

# Crear carpeta para reportes si no existe
os.makedirs('reports/figures', exist_ok=True)

def setup_spark():
    print("Iniciando sesión de Spark...")
    spark = (
        SparkSession.builder
        .appName('NYC_Taxi_Full_Analysis')
        .master('local[*]')
        .config('spark.sql.shuffle.partitions', '8')
        .config('spark.driver.memory', '4g')
        .config('spark.driver.host', '127.0.0.1')
        .config('spark.driver.bindAddress', '127.0.0.1')
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel('ERROR')
    return spark

def download_data():
    url = 'https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet'
    filename = 'yellow_taxi_2024_enero.parquet'
    
    if not os.path.exists(filename):
        print(f"Descargando dataset (~50 MB) desde {url}...")
        with requests.get(url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(filename, 'wb') as f:
                for chunk in r.iter_content(chunk_size=1024*1024):
                    f.write(chunk)
        print(f"Descargado: {os.path.getsize(filename)/1024**2:.1f} MB")
    else:
        print(f"El archivo {filename} ya existe localmente.")
    return filename

def process_data(spark, filename):
    print("Cargando y limpiando datos...")
    df = spark.read.parquet(filename)
    
    # Limpieza
    df_clean = (
        df
        .filter(F.year('tpep_pickup_datetime') == 2024)
        .filter(F.month('tpep_pickup_datetime') == 1)
        .filter(F.col('trip_distance').between(0.1, 100))
        .filter(F.col('fare_amount').between(1, 500))
        .filter(F.col('passenger_count').between(1, 6))
        .filter(F.col('total_amount') > 0)
    )
    
    # Feature Engineering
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
    print("Datos listos y vista SQL 'taxi' registrada.")
    return df_feat

def run_exercises(spark):
    print("\nEjecutando Ejercicios de Análisis...")

    # Ejercicio 1: Demanda semanal
    print("Ejecutando Ejercicio 1...")
    ej1 = spark.sql("""
        SELECT dia_semana, COUNT(*) AS total_viajes, SUM(total_amount) AS ingreso_total
        FROM taxi GROUP BY dia_semana ORDER BY total_viajes DESC
    """).toPandas()
    
    dias_map = {1:'Dom', 2:'Lun', 3:'Mar', 4:'Mié', 5:'Jue', 6:'Vie', 7:'Sáb'}
    ej1['nombre_dia'] = ej1['dia_semana'].map(dias_map)
    orden_dias = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
    ej1_plot = ej1.set_index('nombre_dia').reindex(orden_dias).reset_index()
    
    plt.figure(figsize=(10, 6))
    sns.barplot(data=ej1_plot, x='nombre_dia', y='total_viajes', palette='viridis')
    plt.title('Total de Viajes por Día de la Semana')
    plt.savefig('reports/figures/ej1_demanda_semanal.png')
    plt.close()

    # Ejercicio 2: Top 10 Zonas
    print("Ejecutando Ejercicio 2...")
    ej2 = spark.sql("""
        SELECT PULocationID, COUNT(*) AS total_viajes
        FROM taxi GROUP BY PULocationID ORDER BY total_viajes DESC LIMIT 10
    """).toPandas()
    
    plt.figure(figsize=(10, 8))
    sns.barplot(data=ej2, y=ej2['PULocationID'].astype(str), x='total_viajes', palette='magma')
    plt.title('Top 10 Zonas de Recogida')
    plt.savefig('reports/figures/ej2_top_zonas.png')
    plt.close()

    # Ejercicio 3: Duración promedio
    print("Ejecutando Ejercicio 3...")
    ej3 = spark.sql("""
        SELECT franja, tipo_pago, AVG(duracion_min) AS duracion_promedio
        FROM taxi WHERE duracion_min > 0 AND duracion_min < 120
        GROUP BY franja, tipo_pago
    """).toPandas()
    
    plt.figure(figsize=(12, 6))
    sns.barplot(data=ej3, x='franja', y='duracion_promedio', hue='tipo_pago')
    plt.title('Duración Promedio por Franja y Pago')
    plt.savefig('reports/figures/ej3_duracion_franja.png')
    plt.close()

    # Ejercicio 4: Propinas Heatmap
    print("Ejecutando Ejercicio 4...")
    ej4 = spark.sql("""
        SELECT passenger_count, franja, AVG(tip_amount / total_amount * 100) AS pct_propina, COUNT(*) AS viajes
        FROM taxi WHERE tipo_pago = 'Tarjeta' AND total_amount > 0
        GROUP BY passenger_count, franja HAVING viajes > 1000
    """).toPandas()
    
    if not ej4.empty:
        pivot_df = ej4.pivot(index='passenger_count', columns='franja', values='pct_propina')
        plt.figure(figsize=(10, 6))
        sns.heatmap(pivot_df, annot=True, fmt='.1f', cmap='YlGnBu')
        plt.title('Heatmap de Propinas (%)')
        plt.savefig('reports/figures/ej4_heatmap_propinas.png')
        plt.close()

    # Ejercicio 5: Evolución Diaria
    print("Ejecutando Ejercicio 5...")
    ej5 = spark.sql("""
        SELECT DAY(tpep_pickup_datetime) AS dia, COUNT(*) AS viajes, SUM(total_amount) AS ingresos
        FROM taxi GROUP BY dia ORDER BY dia
    """).toPandas()
    
    fig, ax1 = plt.subplots(figsize=(14, 6))
    ax2 = ax1.twinx()
    ax1.plot(ej5['dia'], ej5['viajes'], color='steelblue', marker='o', label='Viajes')
    ax2.plot(ej5['dia'], ej5['ingresos'], color='darkorange', marker='s', label='Ingresos')
    plt.title('Evolución Diaria Enero 2024')
    plt.savefig('reports/figures/ej5_evolucion_diaria.png')
    plt.close()

    print("\nAnálisis completado. Las gráficas se han guardado en 'reports/figures/'.")

def main():
    filename = download_data()
    spark = setup_spark()
    try:
        process_data(spark, filename)
        run_exercises(spark)
    finally:
        spark.stop()
        print("Sesión de Spark cerrada.")

if __name__ == "__main__":
    main()
