USE antha_db;

INSERT IGNORE INTO offres (code, nom, description, limite_taches_jour, automatisation_active, multi_utilisateurs) VALUES
('FREE', 'ANTHA FREE', 'Assistant vocal, questions/réponses et tâches simples avec utilisation limitée.', 15, FALSE, FALSE),
('PRO', 'ANTHA PRO', 'Automatisation avancée, gestion des fichiers, tâches professionnelles et quotas étendus.', 100, TRUE, FALSE),
('PREMIUM', 'ANTHA PREMIUM', 'Agent autonome avancé, automatisation de projets complexes et limites élevées.', 500, TRUE, FALSE),
('BUSINESS', 'ANTHA BUSINESS', 'Solutions pour entreprises, tâches administratives, automatisation et multi-utilisateurs.', 5000, TRUE, TRUE);

INSERT IGNORE INTO utilisateurs (id, nom, email, offre_id, mode_prefere)
SELECT 1, 'Utilisateur Test ANTHA', 'test@antha.local', id, 'connecte'
FROM offres
WHERE code = 'PRO'
LIMIT 1;