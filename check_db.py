import sqlite3

# Connexion à la base de données SQLite
conn = sqlite3.connect('instance/clients.db')  # Remplace 'instance/clients.db' par le chemin complet si nécessaire
cursor = conn.cursor()

# Exécuter une requête pour récupérer tous les clients
cursor.execute("SELECT * FROM client")

# Afficher tous les clients
clients = cursor.fetchall()
for client in clients:
    print(client)

# Fermer la connexion
conn.close()
