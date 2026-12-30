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

# Nombre total de joueurs
@app.get("/players/count")
def get_total_players(): 
    return len(list_players)

# Récuperer la liste des joueurs
@app.get("/players")
def get_players_list():
    return list_players

# Récuperer un joueurs a partir de son ID
@app.get("/players/{id}")
def get_player_by_id(id: int = Path(ge=1)) -> Player:
    if id not in list_players:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    return list_players[id] 

# Ajouter un joueur
@app.post("/players")
def add_player(player: Player) -> Player:
    if player.id in list_players:
        raise HTTPException(status_code=409, detail="Le joueur existe deja")
    list_players[player.id] = asdict(player)
    raise HTTPException(status_code=201, detail="Joueur ajouté avec succes")

# Modifier un joueur existant
@app.put("/players/{id}")
def update_player(player: Player, id: int = Path(ge=1)) -> Player:
    if id not in list_players:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    if player.number in list_players:
        raise HTTPException(status_code=409, detail="Le numero de joueur existe deja")
    if player.id != id:
        raise HTTPException(status_code=422, detail="L'id de l'URL et celui du joueur sont différents")
    list_players[id] = asdict(player)
    raise HTTPException(status_code=200, detail="Joueur modifié avec succes")

# Supprimer un joueur
@app.delete("/players/{id}")
def delete_player(id: int = Path(ge=1)) -> Player:
    if id not in list_players:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    ### Soit ca ###
    # del list_players[id]
    # return list(list_players.values())
    ### Ou Sinon ###
    list_players.pop(id) # pop supprime le joueur et le renvoie
    raise HTTPException(status_code=200, detail="Joueur supprimé avec succes")

# Afficher sans doublons les postes
@app.get("/positions")
def get_all_position():
    positions = set()
    for player in list_players.values():
        positions.add(player["position"])
    return positions

# Afficher sans doublons les nationnalités
@app.get("/nationalities")
def get_all_nationalities():
    nationalities = set()
    for player in list_players.values():
        nationalities.add(player["nationality"])
    return nationalities

# Recherche, filtre et tri
# @app.get("/players/search")

# Calculer et afficher le nombre total de but
@app.get("/stats/goal")
def get_total_goals(): 
    total_goals = 0
    for player in list_players.values():
        total_goals += player["goals"]
    return total_goals

# Calculer et afficher la moyenne des notes totals
@app.get("/stats/average-rating")
def get_total_goals(): 
    total_ratings = 0
    i = 0
    for player in list_players.values():
        total_ratings += player["rating"]
        i += 1
    mean_rating = total_ratings/i
    return round(mean_rating, 2) 

# Analyser et afficher le meilleur buteur
@app.get("/stats/top-scorer")
def get_best_goal_scorer(): 
    best_goal_scorer = None
    best_goals = 0
    for player in list_players.values():
        if player["goals"] > best_goals:
            best_goal_scorer = player
            best_goals = player["goals"]
    return best_goal_scorer

# Analyser et afficher le meilleur passeur
@app.get("/stats/top-assister")
def get_best_assister(): 
    best_assister = None
    best_assist = 0
    for player in list_players.values():
        if player["assists"] > best_assist:
            best_assister = player
            best_assist = player["assists"]
    return best_assister

# Récuperer le nombre de joueur par poste
@app.get("/stats/by-position")
def get_total_by_position():
    positions = get_all_position()
    positions_dict = {}
    for position in positions:
        positions_dict[position] = 0
        for player in list_players.values():
            if player["position"] == position:
                positions_dict[position] += 1
    return positions_dict

# Récuperer le nombre de joueur par nationnalité
@app.get("/stats/by-nationality")
def get_total_by_nationality():
    nationalities = get_all_nationalities()
    nationalities_dict = {}
    for nationality in nationalities:
        nationalities_dict[nationality] = 0
        for player in list_players.values():
            if player["nationality"] == nationality:
                nationalities_dict[nationality] += 1
    return nationalities_dict