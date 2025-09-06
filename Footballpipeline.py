import requests
import pandas as pd
import logging
from basepipeline import PipelineBase  # Importamos la clase base desde main.py


class PipelineFootball(PipelineBase):
    def __init__(self, country, api_key, **kwargs):
        super().__init__("football", **kwargs)
        self.country = country
        self.api_key = api_key
        self.base_url = "https://v3.football.api-sports.io"

    def extract(self):
        url = f"{self.base_url}/teams?country={self.country}"
        headers = {'x-apisports-key': self.api_key}
        logging.info(f"Extrayendo datos de Football para {self.country}...")
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            self.data = response.json()['response']
        else:
            raise Exception(f"Error en extracción: {response.status_code} - {response.text}")

    def transform(self):
        df = pd.json_normalize(self.data)
        df = df[[
            'team.name', 'team.code', 'team.founded', 'team.logo',
            'venue.name', 'venue.city', 'venue.capacity'
        ]]
        df.columns = [c.replace(".", "_") for c in df.columns]
        df['team_name'] = df['team_name'].str.upper()
        self.data = df

    def load(self):
        self.save_csv(self.data, f"football_{self.country}.csv")
        self.save_mongo(self.data, "football_teams")

    def run(self):
        self.extract()
        self.transform()
        self.load()

