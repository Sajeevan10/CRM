class CRM:
    def __init__(self):
        self.clients = {}  # Dictionnaire pour stocker les clients

    def ajouter_client(self, id_client, nom, email, telephone):
        self.clients[id_client] = {
            'Nom': nom,
            'Email': email,
            'Téléphone': telephone
        }
        print(f"Client {nom} ajouté avec succès.")

    def afficher_clients(self):
        if not self.clients:
            print("Aucun client dans le CRM.")
        else:
            for id_client, details in self.clients.items():
                print(f"ID: {id_client}, Nom: {details['Nom']}, Email: {details['Email']}, Téléphone: {details['Téléphone']}")

    def modifier_client(self, id_client, nouveau_nom=None, nouveau_email=None, nouveau_telephone=None):
        if id_client in self.clients:
            if nouveau_nom:
                self.clients[id_client]['Nom'] = nouveau_nom
            if nouveau_email:
                self.clients[id_client]['Email'] = nouveau_email
            if nouveau_telephone:
                self.clients[id_client]['Téléphone'] = nouveau_telephone
            print(f"Les informations du client avec ID {id_client} ont été mises à jour.")
        else:
            print(f"Aucun client trouvé avec l'ID {id_client}.")

    def supprimer_client(self, id_client):
        if id_client in self.clients:
            del self.clients[id_client]
            print(f"Client avec ID {id_client} supprimé.")
        else:
            print(f"Aucun client trouvé avec l'ID {id_client}.")

# Exemple d'utilisation
crm = CRM()

# Ajouter des clients
crm.ajouter_client(1, "Jean Dupont", "jean@example.com", "0123456789")
crm.ajouter_client(2, "Marie Dubois", "marie@example.com", "0987654321")

# Afficher tous les clients
crm.afficher_clients()

# Modifier un client
crm.modifier_client(1, nouveau_telephone="0112233445")

# Afficher les clients après modification
crm.afficher_clients()

# Supprimer un client
crm.supprimer_client(2)

# Afficher les clients après suppression
crm.afficher_clients()
