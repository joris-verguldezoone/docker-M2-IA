-- Création de la base de données (si elle n'existe pas)
-- Note: Cette commande sera exécutée automatiquement par l'image postgres

-- Suppression de la table si elle existe (pour éviter les erreurs en dev)
DROP TABLE IF EXISTS messages CASCADE;

-- Création de la table messages
CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    environment VARCHAR(10) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index sur la date de création pour optimiser les requêtes
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);

-- Index sur l'environnement
CREATE INDEX idx_messages_environment ON messages(environment);

-- Insertion de quelques données de test
INSERT INTO messages (environment, message, created_at) VALUES
    ('dev', 'Premier message de test en développement', NOW() - INTERVAL '2 days'),
    ('dev', 'Deuxième message de test', NOW() - INTERVAL '1 day'),
    ('prod', 'Message de production initial', NOW());

-- Afficher les tables créées
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public';