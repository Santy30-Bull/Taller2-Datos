import os
import pandas as pd
import logging
from pymongo import MongoClient

logging.basicConfig(level=logging.INFO)

class PipelineBase:
    def __init__(self, sport, output_folder="data", mongo_uri="mongodb://localhost:27017/", mongo_db="sports_db"):
        self.sport = sport
        self.output_folder = output_folder
        self.data = None

        # Conexión MongoDB
        self.mongo_client = MongoClient(mongo_uri)
        self.mongo_db = self.mongo_client[mongo_db]

    def save_csv(self, df, filename):
        """Guardar CSV en carpeta data"""
        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)
        path = os.path.join(self.output_folder, filename)
        df.to_csv(path, index=False)
        logging.info(f"CSV guardado en: {path}")

    def save_mongo(self, df, collection_name):
        """Insertar DataFrame en MongoDB"""
        collection = self.mongo_db[collection_name]
        collection.delete_many({})
        records = df.to_dict(orient="records")
        collection.insert_many(records)
        logging.info(f"{len(records)} documentos insertados en MongoDB colección: {collection_name}")
