from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("DatabricksLakehouseETL")
    .config("spark.sql.extensions","io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog","org.apache.spark.sql.delta.catalog.DeltaCatalog")
    .getOrCreate()
)

for script in [
    "/notebooks/01_silver.sql",
    "/notebooks/02_gold.sql"
]:
    with open(script) as f:
        sql = f.read()
        for stmt in sql.split(";"):
            if stmt.strip():
                spark.sql(stmt)

spark.sql("SELECT COUNT(*) FROM support_gold.fact_support_ticket").show()
spark.stop()
