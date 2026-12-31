API RESTful en Python avec FastAPI pour la gestion des joueurs de football de l'équipe du Real Madrid

## Fonctionnalités

- Ajouter, modifier, supprimer un joueur
- Afficher tous les joueurs
- Afficher un joueur par ID
- Rechercher, filtrer et trier les joueurs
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

## Utilisation

### Afficher tous les joueurs

```bash
curl http://localhost:8000/players
```

### Afficher un joueur par ID

```bash
curl http://localhost:8000/players/1
```

### Rechercher des joueurs

```bash
curl "http://localhost:8000/players/search?position=Forward&min_goals=5&sortby=goals&order=desc"
```

Tous les paramètres sont optionnels et peuvent être combinés :

| Paramètre | Description |
|---|---|
| `position` | Poste exact, par exemple `Forward` |
| `nationality` | Nationalité exacte, par exemple `Belgium` |
| `is_starter` | Titulaire ou non : `true` ou `false` |
| `min_goals` | Nombre minimum de buts |
| `min_rating` | Note minimale, de 0 à 10 |
| `sortby` | Tri par `name`, `goals`, `assists` ou `rating` |
| `order` | `asc` (par défaut) ou `desc` |

### Ajouter un joueur

Tous les champs sont obligatoires. L'`id` et le numéro de maillot (`number`) ne doivent pas être déjà utilisés, sinon l'API renvoie une erreur 409.

```bash
curl -X POST -H "Content-Type: application/json" -d '{"id": 100, "number": 99, "name": "Cristiano Ronaldo", "position": "Forward", "nationality": "Portugal", "matches": 12, "goals": 10, "assists": 5, "rating": 9.5, "is_starter": true}' http://localhost:8000/players
```

### Afficher le total de joueurs par poste et par nationnalité

```bash
curl http://localhost:8000/stats/by-position
```

```bash
curl http://localhost:8000/stats/by-nationality
```
