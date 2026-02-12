# Flask Docker - Multi-environnement avec PostgreSQL

Application Flask avec gestion d'environnements dev/prod, PostgreSQL et Adminer.

## 📋 Fonctionnalités

- ✅ Affichage d'une image de fond (`background.jpg`) depuis un volume
- ✅ Formulaire pour poster des messages
- ✅ **Stockage PostgreSQL** + backup fichier texte
- ✅ **Interface Adminer** pour gérer la base (dev uniquement)
- ✅ Gestion des environnements dev/prod
- ✅ **Script SQL d'initialisation** réutilisable
- ✅ Volumes différents selon l'environnement

## 🏗️ Stack technique

- **Backend**: Flask 3.0
- **Base de données**: PostgreSQL 16
- **Admin DB**: Adminer
- **Orchestration**: Docker Compose

## 📁 Structure du projet

```
flask-docker-project/
├── app/
│   ├── app.py              # Application Flask
│   ├── database.py         # Module PostgreSQL (SÉPARÉ)
│   └── templates/
│       └── index.html      # Template HTML
├── database/
│   └── init.sql            # Script d'initialisation SQL
├── data-dev/               # Volume dev
├── data-prod/              # Volume prod (à créer)
├── Dockerfile
├── docker-compose.dev.yml  # Config dev (avec Adminer)
├── docker-compose.prod.yml # Config prod
├── requirements.txt
├── .env.example            # Exemple variables d'env
└── README.md
```

## 🚀 Installation et utilisation

### Développement local

**1. Lancer tous les services :**
```bash
docker-compose -f docker-compose.dev.yml up --build
```

**2. Accéder aux services :**
- **Application Flask** : http://localhost:5000
- **Adminer** (gestion BDD) : http://localhost:8080
  - Système : PostgreSQL
  - Serveur : postgres
  - Utilisateur : flask_user
  - Mot de passe : flask_password
  - Base de données : flask_app

**3. Ajouter une image de fond (optionnel) :**
```bash
cp votre-image.jpg data-dev/background.jpg
```

### Production

**1. Créer le dossier de données :**
```bash
mkdir -p data-prod
cp votre-image.jpg data-prod/background.jpg
```

**2. Configurer le mot de passe (IMPORTANT) :**
```bash
# Créer un fichier .env
cp .env.example .env

# Éditer .env et changer le mot de passe
nano .env
```

**3. Lancer en production :**
```bash
docker-compose -f docker-compose.prod.yml up -d --build
```

## 🗃️ Base de données PostgreSQL

### Schéma de la table `messages`

```sql
CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    environment VARCHAR(10) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Script d'initialisation

Le fichier `database/init.sql` :
- ✅ Crée automatiquement la table au premier démarrage
- ✅ Ajoute des index pour les performances
- ✅ Insère des données de test
- ✅ **Réutilisable** si tu changes de PC (juste relancer avec un volume vide)

### Module Python séparé

Le fichier `app/database.py` contient :
- `Database` : Classe pour gérer PostgreSQL
- `insert_message()` : Insérer un message
- `get_all_messages()` : Récupérer les messages
- `get_message_count()` : Compter les messages
- `test_connection()` : Vérifier la connexion

**Exemple d'utilisation dans app.py :**
```python
from database import db

# Insérer
message_id = db.insert_message('dev', 'Mon message')

# Récupérer
messages = db.get_all_messages(limit=50)
```

## 🔧 Commandes utiles

### Gestion des conteneurs

```bash
# Voir les logs
docker-compose -f docker-compose.dev.yml logs -f

# Arrêter tout
docker-compose -f docker-compose.dev.yml down

# Arrêter et SUPPRIMER les volumes (⚠️ perte de données)
docker-compose -f docker-compose.dev.yml down -v

# Redémarrer un service spécifique
docker-compose -f docker-compose.dev.yml restart flask-app
```

### Base de données

```bash
# Se connecter à PostgreSQL directement
docker exec -it postgres-dev psql -U flask_user -d flask_app

# Voir les tables
\dt

# Voir les données
SELECT * FROM messages;

# Quitter
\q
```

### Backup de la base

```bash
# Exporter la base
docker exec postgres-dev pg_dump -U flask_user flask_app > backup.sql

# Importer la base
docker exec -i postgres-dev psql -U flask_user flask_app < backup.sql
```

## 🌍 Variables d'environnement

### Application Flask

| Variable | Dev | Prod | Description |
|----------|-----|------|-------------|
| ENVIRONMENT | dev | prod | Environnement d'exécution |
| DB_HOST | postgres | postgres | Hôte PostgreSQL |
| DB_PORT | 5432 | 5432 | Port PostgreSQL |
| DB_NAME | flask_app | flask_app | Nom de la base |
| DB_USER | flask_user | flask_user | Utilisateur BDD |
| DB_PASSWORD | flask_password | **À CHANGER** | Mot de passe BDD |

### PostgreSQL

| Variable | Description |
|----------|-------------|
| POSTGRES_DB | Nom de la base créée |
| POSTGRES_USER | Utilisateur admin |
| POSTGRES_PASSWORD | Mot de passe (⚠️ changer en prod) |

## 📊 Fonctionnement

1. **L'utilisateur poste un message** via le formulaire
2. **Le message est inséré dans PostgreSQL** (table `messages`)
3. **Backup dans fichier texte** (`messages.txt`) en parallèle
4. **Affichage** : Les messages sont lus depuis PostgreSQL

**Avantages :**
- 🚀 Base de données relationnelle performante
- 🔍 Requêtes SQL puissantes
- 📈 Scalabilité
- 💾 Double sauvegarde (BDD + fichier)

## 🔒 Sécurité Production

**Checklist avant déploiement :**

- [ ] Changer le mot de passe PostgreSQL dans `.env`
- [ ] Ne pas exposer Adminer en production (retiré du docker-compose.prod.yml)
- [ ] Utiliser HTTPS avec reverse proxy (nginx)
- [ ] Configurer les backups automatiques
- [ ] Limiter l'accès au port PostgreSQL (5432)
- [ ] Monitorer les logs

## 🐛 Troubleshooting

### La base ne se connecte pas

```bash
# Vérifier les logs PostgreSQL
docker logs postgres-dev

# Vérifier les logs Flask
docker logs flask-app-dev

# Tester la connexion manuellement
docker exec -it flask-app-dev python -c "from database import db; db.test_connection()"
```

### Les messages n'apparaissent pas

```bash
# Vérifier que les messages sont en base
docker exec -it postgres-dev psql -U flask_user -d flask_app -c "SELECT * FROM messages;"

# Vérifier les logs de l'app
docker logs -f flask-app-dev
```

### Réinitialiser complètement la base

```bash
# ⚠️ ATTENTION : Supprime toutes les données
docker-compose -f docker-compose.dev.yml down -v
docker-compose -f docker-compose.dev.yml up --build
```

## 🎓 Utilisation du script SQL

Le fichier `database/init.sql` est automatiquement exécuté au premier démarrage de PostgreSQL.

**Si tu changes de PC :**
1. Copie le dossier `flask-docker-project/`
2. Lance `docker-compose up --build`
3. La base est recréée automatiquement avec le schéma ! ✅

**Pour modifier le schéma :**
1. Édite `database/init.sql`
2. Supprime le volume : `docker-compose down -v`
3. Relance : `docker-compose up --build`

## 📦 Dépendances

- Python 3.11
- Flask 3.0.0
- psycopg2-binary 2.9.9 (driver PostgreSQL)
- PostgreSQL 16
- Adminer (latest)

## 📄 Licence

Projet d'exemple libre d'utilisation.

---

## Interprétation DEV PROD
L'utilisation de la DEV et PROD dans le code n'illustre pas réellement la gestion de projet que l'on pourrait en attendre, le mieux reste d'avoir des branches séparer qui ont leur propre environnement. Typiquement 2 branches protégées: main, develop, ou bien dev et prod et faire en sorte de protéger ces branches avec des pull request ainsi qu'un environnement complet et adapté pour les deux environnement.  
