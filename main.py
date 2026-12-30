import json
import math
from dataclasses import dataclass, asdict
from fastapi import FastAPI, HTTPException, Path, Query

# Charger les données du JSON et les transformer en dictionnaire Python
with open("players.json", "r") as f:
    players_list = json.load(f)
# Indexer par Id : {1: {...}, 2: {...}} (k+1 car enumerate commence à 0)
list_players = {k+1:v for k, v in enumerate(players_list)}

# Définir la structure d'un joueur sous forme de classe Python
@dataclass
class Player:
    id: int
    number: int
    name: str
    position: str
    nationality: str
    matches: int
    goals: int
    assists: int
    rating: float
    is_starter: bool

app = FastAPI()