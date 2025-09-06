from Footballpipeline import PipelineFootball
from NBApipeline import PipelineBasketball
from MMApipeline import PipelineMMA

API_KEY = "Nada que ver aqui, relajado que cuando se ejectuto el codigo pusimos la key verdadera, todo bien Mendez"

def main():
    # Football
    football = PipelineFootball(country="Spain", api_key=API_KEY)
    football.run()

    # NBA
    basketball = PipelineBasketball(conference="West",api_key=API_KEY) 
    basketball.run()
    basketball = PipelineBasketball(conference="East", api_key=API_KEY)
    basketball.run()

    # MMA
    mma = PipelineMMA(category="Flyweight", api_key=API_KEY)
    mma.run()
    mma = PipelineMMA(category="Heavyweight", api_key=API_KEY)
    mma.run()

if __name__ == "__main__":
    main()
