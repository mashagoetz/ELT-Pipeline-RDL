from pathlib import Path
import logging

# Настройка логгирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("elt_pipeline.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class Loader:
    def __init__(self, connector):
        self.connector = connector

    def load_all_data(self, dataframes: dict, schema: str = "rdl"):
        for filename, df in dataframes.items():
            table_name = Path(filename).stem

            csv_rows = len(df)

            data = df.rows()
            cols = ",".join(df.columns)
            params = ",".join(["%s"] * len(df.columns))

            if table_name == "queries":
                key_columns = ["ad_group_id", "date", "query", "criteria"]
            elif table_name == "ad_performance":
                key_columns = ["ad_id", "ad_group_id", "date"]
            else:
                key_columns = []

            conflict_target = ", ".join(key_columns)

            update_cols = [col for col in df.columns if col not in key_columns]
            update_stmt = ", ".join([f"{col} = EXCLUDED.{col}" for col in update_cols])

            query = f"""
                            INSERT INTO {schema}.{table_name} ({cols}) 
                            VALUES ({params}) 
                            ON CONFLICT ({conflict_target}) DO UPDATE SET {update_stmt}
                        """

            try:

                self.connector.cursor.executemany(query, data)
                self.connector.connection.commit()


                self.connector.cursor.execute(f"SELECT COUNT(*) FROM {schema}.{table_name}")
                db_rows = self.connector.cursor.fetchone()[0]


                logger.info(f"Таблица '{table_name}': Загружено строк из CSV: {csv_rows}. Всего строк в БД: {db_rows}")

            except Exception as e:
                self.connector.connection.rollback()
                logger.error(f"Ошибка при загрузке в {table_name}: {e}")