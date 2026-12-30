import json
import math
from dataclasses import dataclass, asdict
from fastapi import FastAPI, HTTPException, Path, Query

# Charger les données du JSON et les transformer en dictionnaire Python
with open("pokemons.json", "r") as f:
    pokemons_list = json.load(f)
# Indexer par Id : {1: {...}, 2: {...}} (k+1 car enumerate commence à 0)
list_pokemons = {k+1:v for k, v in enumerate(pokemons_list)}

# Définir la structure d'un Pokémon sous forme de classe Python
@dataclass
class Pokemon:
    id: int
    name: str
    types: list[str]
    total: int
    hp: int
    attack: int
    defense: int
    attack_special: int
    defense_special: int
    speed: int
    evolution_id: int | None = None # Un int ou None, et par défaut None

app = FastAPI()

@app.get("/total-pokemons")
def get_total_pokemons():
    return len(list_pokemons)

@app.get("/pokemons")
def get_pokemons() -> list[Pokemon]:
    # FastAPI vérifie et convertit chaque dictionnaire en Pokemon
    return list(list_pokemons.values())

@app.get("/pokemon/{id}")
def get_pokemon_by_id(id: int = Path(ge=1)) -> Pokemon: # On bloque l'id à partir de 1
    if id not in list_pokemons:
        raise HTTPException(status_code=404, detail="Pokemon non trouvé")
    return list_pokemons[id]

@app.post("/pokemon")
def create_pokemon(pokemon: Pokemon) -> Pokemon:
    if pokemon.id in list_pokemons:
        raise HTTPException(status_code=400, detail="Le Pokémon existe déjà")
    # asdict convertit le Pokemon en dictionnaire, comme les autres données
    list_pokemons[pokemon.id] = asdict(pokemon)
    return pokemon

@app.put("/pokemon/{id}")
def update_pokemon(pokemon: Pokemon, id: int = Path(ge=1)) -> Pokemon:
    if id not in list_pokemons:
        raise HTTPException(status_code=404, detail="Le Pokémon n'existe pas")
    if pokemon.id != id:
        raise HTTPException(status_code=400, detail="L'id de l'URL et celui du Pokémon sont différents")
    list_pokemons[id] = asdict(pokemon)
    return pokemon

@app.delete("/pokemon/{id}")
def delete_pokemon(id: int = Path(ge=1)) -> Pokemon:
    if id not in list_pokemons:
        raise HTTPException(status_code=404, detail="Le Pokémon n'existe pas")
    return list_pokemons.pop(id) # pop supprime le Pokémon et le renvoie

@app.get("/types")
def get_all_types() -> list[str]:
    types = []
    for pokemon in list_pokemons.values():
        for type in pokemon["types"]:
            if type not in types:
                types.append(type)
    types.sort()
    return types

@app.get("/pokemons/search/")
def search_pokemons(
    types: str | None = None,
    evo: bool | None = None,
    totalgt: int | None = None,
    totallt: int | None = None,
    sortby: str | None = None,
    order: str | None = None,
) -> list[Pokemon]:
    # On part de tous les Pokémons, puis chaque filtre réduit la liste
    filtered_list = list(list_pokemons.values())

    # types=Grass,Poison : on garde les Pokémons qui ont tous ces types
    if types is not None:
        filtered_list = [p for p in filtered_list if set(types.split(",")).issubset(p["types"])]

    # evo=true : ceux qui ont une évolution, evo=false : ceux qui n'en ont pas
    if evo is True:
        filtered_list = [p for p in filtered_list if p.get("evolution_id") is not None]
    if evo is False:
        filtered_list = [p for p in filtered_list if p.get("evolution_id") is None]

    # gt = greater than (plus grand que), lt = less than (plus petit que)
    if totalgt is not None:
        filtered_list = [p for p in filtered_list if p["total"] > totalgt]
    if totallt is not None:
        filtered_list = [p for p in filtered_list if p["total"] < totallt]

    # Tri selon le champ choisi : croissant par défaut, décroissant si order=desc
    if sortby in ["id", "name", "total"]:
        filtered_list.sort(key=lambda p: p[sortby], reverse=(order == "desc"))

    if not filtered_list:
        raise HTTPException(status_code=404, detail="Aucun Pokemon ne répond aux critères de recherche")
    return filtered_list

#=====Tous les Pokémons avec la pagination=====
@app.get("/pokemons2/")
def get_all_pokemons(page: int = Query(1, ge=1), items: int = Query(10, ge=1)) -> list[Pokemon]:
    items = min(items, 20) # 20 Pokémons maximum par page
    max_page = math.ceil(len(list_pokemons) / items) # Arrondi au supérieur : 150 / 20 = 7.5 -> 8 pages
    current_page = min(page, max_page) # Si la page demandée n'existe pas, on prend la dernière
    # Position du premier Pokémon de la page : page 1 -> 0, page 2 -> 10 (si items=10)
    start = (current_page - 1) * items
    return list(list_pokemons.values())[start:start + items]
