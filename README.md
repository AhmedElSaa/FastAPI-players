API RESTful en Python avec FastAPI pour la gestion des joueurs de football de l'équipe du Real Madrid

## Fonctionnalités

- Ajouter, modifier, supprimer un joueur
- Afficher tous les joueurs
- Afficher un joueur par ID
- Afficher les statistiques globales
- Afficher les statistiques par poste
- Afficher les statistiques par nationnalité

## Installation

1. Cloner le repository
2. Installer les dépendances
3. Lancer le serveur

```bash
pip install -r requirements.txt
```

```bash
uvicorn main:app --reload
```

Ou

```bash
python main.py
```

## Utilisation

### Afficher tous les joueurs

```bash
curl http://localhost:8000/players
```

### Afficher un joueur par ID

```bash
curl http://localhost:8000/players/1
```

### Ajouter un joueur

```bash
curl -X POST -H "Content-Type: application/json" -d '{"id": 1, "number": 1, "name": "Cristiano Ronaldo", "position": "Forward", "nationality": "Portugal", "goals": 10, "assists": 5, "rating": 9.5}' http://localhost:8000/players
```

### Modifier un joueur

```bash
curl -X PUT -H "Content-Type: application/json" -d '{"id": 1, "number": 1, "name": "Cristiano Ronaldo", "position": "Forward", "nationality": "Portugal", "goals": 10, "assists": 5, "rating": 9.5}' http://localhost:8000/players/1
```

### Supprimer un joueur

```bash
curl -X DELETE http://localhost:8000/players/1
```

### Afficher les statistiques globales

```bash
curl http://localhost:8000/stats/goal
```

```bash
curl http://localhost:8000/stats/average-rating
```

```bash
curl http://localhost:8000/stats/top-scorer
```

```bash
curl http://localhost:8000/stats/top-assister
```

### Afficher le total de joueurs par poste et par nationnalité

```bash
curl http://localhost:8000/stats/by-position
```

```bash
curl http://localhost:8000/stats/by-nationality
```
