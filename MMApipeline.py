import requests
import pandas as pd
import logging
from basepipeline import PipelineBase  # Importamos la clase base

class PipelineMMA(PipelineBase):
    def __init__(self, category, api_key, **kwargs):
        super().__init__("mma", **kwargs)
        self.category = category
        self.api_key = api_key
        self.base_url = "https://v1.mma.api-sports.io"

    def extract(self):
        url = f"{self.base_url}/fighters?category={self.category}"
        headers = {'x-apisports-key': self.api_key}
        logging.info(f"Extrayendo datos de MMA para categoría {self.category}...")
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            self.data = response.json()['response']
        else:
            raise Exception(f"Error en extracción: {response.status_code} - {response.text}")

    def transform(self):
        import pandas as pd

        # Aplanar el JSON
        df = pd.json_normalize(self.data)

        # Renombrar columnas, reemplazando "." por "_"
        df.columns = [c.replace(".", "_") for c in df.columns]

        # Quedarnos solo con los campos específicos
        df = df[[
            "id",            # ID del peleador
            "name",          # Nombre completo
            "age",           # Edad
            "gender",        # Género
            "category",      # Categoría de peso
            "team_name"      # Nombre del equipo
        ]]

        # Convertir el nombre a mayúsculas
        df["name"] = df["name"].str.upper()

        # Guardar el resultado transformado
        self.data = df


    def load(self):
        self.save_csv(self.data, f"mma_{self.category}.csv")
        self.save_mongo(self.data, "mma_fighters")

    def run(self):
        self.extract()
        self.transform()
        self.load()
