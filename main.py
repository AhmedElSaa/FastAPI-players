import json
import math
from dataclasses import dataclass, asdict
from fastapi import FastAPI, HTTPException, Path, Query

# Charger les données du JSON et les transformer en dictionnaire Python
with open("players.json", "r") as f:
    players_list = json.load(f)
# Indexer par Id : {1: {...}, 2: {...}} (k+1 car enumerate commence à 0)
list_players = {p["id"]: p for p in players_list}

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
def get_players_list() -> list[Player]:
    return list(list_players.values())

# Recherche, filtre par poste et par nationnalité et tri (Titulaire ou non, minimum de buts, note minimale, nom, buts, assists, note et asc ou desc)
# Exemple de requete: GET /players/search?position=Forward&min_goals=5&sortby=goals&order=desc
@app.get("/players/search")
def get_players_search(
    position: str = Query(None), 
    nationality: str = Query(None), 
    is_starter: bool = Query(None), 
    min_goals: int | None = Query(None, ge=0),
    min_rating: float | None = Query(None, ge=0, le=10),
    sortby: str = Query(None), 
    order: str = Query(None)
    ):
    players = list(list_players.values())
    if position:
        players = [p for p in players if p["position"] == position]
    if nationality:
        players = [p for p in players if p["nationality"] == nationality]
    if is_starter is not None:
        players = [p for p in players if p["is_starter"] == is_starter]
    if min_goals is not None:
        players = [p for p in players if p["goals"] >= min_goals]
    if min_rating is not None:
        players = [p for p in players if p["rating"] >= min_rating]
    if sortby is not None:
        if sortby not in ["name", "goals", "assists", "rating"]:
            raise HTTPException(status_code=400, detail="Critère de tri invalide")
        players = sorted(players, key=lambda x: x[sortby], reverse=order == "desc")
    if order is not None and order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Ordre de tri invalide (asc ou desc)")
    return players

# Récuperer un joueurs a partir de son ID
@app.get("/players/{id}")
def get_player_by_id(id: int = Path(ge=1)) -> Player:
    if id not in list_players:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    return list_players[id] 

# Ajouter un joueur
@app.post("/players", status_code=201)
def add_player(player: Player) -> Player:
    if player.id in list_players:
        raise HTTPException(status_code=409, detail="Le joueur existe deja")
    if player.number in [p["number"] for p in list_players.values()]:
        raise HTTPException(status_code=409, detail="Le numero de joueur existe deja")
    list_players[player.id] = asdict(player)
    return player

# Modifier un joueur existant
@app.put("/players/{id}", status_code=200)
def update_player(player: Player, id: int = Path(ge=1)) -> Player:
    if id not in list_players:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    if player.number in [p["number"] for p in list_players.values() if p["id"] != id]:
        raise HTTPException(status_code=409, detail="Le numero de joueur existe deja")
    if player.id != id:
        raise HTTPException(status_code=422, detail="L'id de l'URL et celui du joueur sont différents")
    list_players[id] = asdict(player)
    return player

# Supprimer un joueur
@app.delete("/players/{id}", status_code=200)
def delete_player(id: int = Path(ge=1)) -> Player:
    if id not in list_players:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    ### Soit ca ###
    # del list_players[id]
    # return list(list_players.values())
    ### Ou Sinon ###
    return list_players.pop(id)     # pop supprime le joueur et le renvoie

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

# Calculer et afficher le nombre total de but
@app.get("/stats/goal")
def get_total_goals(): 
    total_goals = 0
    for player in list_players.values():
        total_goals += player["goals"]
    return total_goals

# Calculer et afficher la moyenne des notes totals
@app.get("/stats/average-rating")
def get_mean_rating(): 
    total_ratings = 0
    i = 0
    for player in list_players.values():
        total_ratings += player["rating"]
        i += 1
    if i <= 0:
        raise HTTPException(status_code=400, detail="Il n'y a pas de joueurs")
    mean_rating = total_ratings/i
    return round(mean_rating, 2) 

# Analyser et afficher le meilleur buteur
@app.get("/stats/top-scorer")
def get_best_goal_scorer(): 
    best_goal_scorer = None
    for player in list_players.values():
        # Le premier joueur sert de point de départ, même avec 0 but
        if best_goal_scorer is None or player["goals"] > best_goal_scorer["goals"]:
            best_goal_scorer = player
    return best_goal_scorer

# Analyser et afficher le meilleur passeur
@app.get("/stats/top-assister")
def get_best_assister(): 
    best_assister = None
    for player in list_players.values():
        # Le premier joueur sert de point de départ, même avec 0 passe
        if best_assister is None or player["assists"] > best_assister["assists"]:
            best_assister = player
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