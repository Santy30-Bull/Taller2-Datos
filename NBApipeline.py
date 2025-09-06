import requests
import pandas as pd
import logging
from basepipeline import PipelineBase

class PipelineBasketball(PipelineBase):
    def __init__(self,conference,api_key, **kwargs):
        super().__init__("basketball", **kwargs)
        self.conference = conference
        self.api_key = api_key
        self.base_url = "https://v2.nba.api-sports.io"
        self.data = None
        
    def extract(self):
            url = f"{self.base_url}/teams"
            headers = {'x-apisports-key': self.api_key}
            logging.info(f"Extrayendo equipos de la conferencia {self.conference}...")
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                json_data = response.json()
                equipos = json_data.get('response', [])
                # Filtrar por conferencia
                self.data = [team for team in equipos if team.get('leagues', {}).get('standard', {}).get('conference') == self.conference]
                if not self.data:
                    raise Exception("⚠️ No se encontraron equipos en la conferencia especificada.")
            else:
                raise Exception(f"Error {response.status_code}: {response.text}")

    def transform(self):
        import pandas as pd
        
        # Aplanar el JSON
        df = pd.json_normalize(self.data)

        # Renombrar columnas: "." -> "_"
        df.columns = [c.replace(".", "_") for c in df.columns]

        # Quedarnos solo con las columnas necesarias
        df = df[[
            "id",
            "name",
            "code",
            "city",
            "leagues_standard_conference"
        ]]

        # Transformación: convertir el nombre a mayúsculas
        df["name"] = df["name"].str.upper()

        # Guardar el resultado transformado
        self.data = df

    def load(self):
        self.save_csv(self.data, f"basketball_teams_{self.conference}.csv")
        self.save_mongo(self.data, "basketball_teams")

    def run(self):
        self.extract()
        self.transform()
        self.load()
