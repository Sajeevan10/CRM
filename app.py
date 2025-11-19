from flask import Flask, render_template, request, redirect, url_for
from flask_mail import Mail, Message
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
from sqlalchemy.exc import IntegrityError
from flask_migrate import Migrate
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)

# Configuration de Flask-Mail
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'sajeevan.devinci@gmail.com'  # Ton email
app.config['MAIL_PASSWORD'] = 'mgoj wcwp vvfu ddxr'  # Mot de passe d'application généré
app.config['MAIL_DEFAULT_SENDER'] = 'sajeevan.devinci@gmail.com'

# Initialiser Flask-Mail
mail = Mail(app)

# Configuration de la base de données
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///clients.db'  # Chemin vers la base de données SQLite
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialiser la base de données SQLAlchemy
db = SQLAlchemy(app)

# Définir le modèle Client
class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    telephone = db.Column(db.String(15), nullable=False)
    repondu = db.Column(db.Boolean, default=False)  # Colonne pour savoir si le client a répondu

    def __repr__(self):
        return f'<Client {self.nom}>'

# Initialisation de la base de données (seulement la première fois)
with app.app_context():
    db.create_all()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Ajouter un client
        if 'add_client' in request.form:
            nom = request.form['nom']
            email = request.form['email']
            telephone = request.form['telephone']
            
            # Vérifier si l'email existe déjà dans la base de données
            existing_client = Client.query.filter_by(email=email).first()
            if existing_client:
                return "Erreur : Cet email est déjà utilisé."
            
            # Création d'un nouveau client avec SQLAlchemy
            new_client = Client(nom=nom, email=email, telephone=telephone)
            
            try:
                db.session.add(new_client)  # Ajouter le client à la session
                db.session.commit()  # Sauvegarder dans la base de données
                print(f"Client ajouté : {new_client.nom}, {new_client.email}, {new_client.telephone}")

                # Envoi de l'email de bienvenue
                send_welcome_email(email, nom, telephone)

            except IntegrityError:
                db.session.rollback()  # Annuler la transaction si l'email est déjà utilisé
                return "Erreur : Cet email est déjà utilisé."

        # Importer les contacts depuis un fichier Excel
        if 'import_contacts' in request.form:
            file = request.files['excel_file']
            file.save('uploaded_file.xlsx')  # Sauvegarder le fichier sur le serveur
            # Appeler la fonction pour envoyer des emails à partir du fichier Excel
            send_bulk_emails_from_excel('uploaded_file.xlsx')
            return "Emails envoyés avec succès à toutes les adresses!"

    # Créer le graphique pour savoir qui a répondu et qui ne l'a pas fait
    graph_data = create_response_chart()

    clients = Client.query.all()  # Récupérer tous les clients de la base de données
    return render_template('index.html', clients=clients, graph_data=graph_data)


def create_response_chart():
    # Compter les clients ayant répondu
    repondu_count = Client.query.filter_by(repondu=True).count()
    non_repondu_count = Client.query.filter_by(repondu=False).count()

    # Créer un graphique à barres
    labels = ['Répondu', 'Non Répondu']
    counts = [repondu_count, non_repondu_count]
    
    # Créer la figure
    fig, ax = plt.subplots()
    ax.bar(labels, counts, color=['green', 'red'])
    ax.set_ylabel('Nombre de Réponses')
    ax.set_title('Réponses aux Emails')
    colors = ['#007bff', '#8B4513']
    # Sauvegarder le graphique dans un objet binaire
    img = io.BytesIO()
    fig.savefig(img, format='png')
    img.seek(0)
    
    # Convertir l'image en base64 pour l'afficher dans la page HTML
    graph_data = base64.b64encode(img.getvalue()).decode('utf-8')
    return graph_data


# Fonction d'envoi d'email de bienvenue
def send_welcome_email(email, nom, telephone):
    client = Client.query.filter_by(email=email).first()
    link = f"http://mon-crm.herokuapp.com/reponse/{client.id}"
    
    msg = Message("Bienvenue sur notre CRM", recipients=[email])
    msg.body = f"""Bonjour {nom},

Merci de vous être inscrit sur notre CRM. 

Cliquez ici pour confirmer que vous avez reçu l'email : 
{link}

Voici les informations que nous avons enregistrées pour vous :

Nom : {nom}
Email : {email}
Téléphone : {telephone}

Nous vous souhaitons une excellente expérience avec notre CRM. Si vous avez des questions, n'hésitez pas à nous contacter.

Cordialement,
L'équipe CRM"""
    
    try:
        # Utiliser l'instance de Flask-Mail pour envoyer l'email
        mail.send(msg)
        print(f"Email de bienvenue envoyé à {email}")
    except Exception as e:
        print(f"Erreur lors de l'envoi de l'email à {email}: {e}")


@app.route('/reponse/<int:client_id>')
def reponse(client_id):
    client = Client.query.get(client_id)
    if client:
        client.repondu = True
        db.session.commit()
        return "Merci d'avoir confirmé votre réponse!"
    return "Client introuvable."


# Fonction pour envoyer un email à chaque personne de la liste depuis un fichier Excel
def send_bulk_emails_from_excel(excel_file):
    # Lire le fichier Excel avec pandas
    df = pd.read_excel(excel_file)
    
    # Afficher les noms des colonnes pour déboguer
    print("Colonnes du fichier Excel : ", df.columns)
    
    # Vérifier que les colonnes nécessaires sont présentes
    if 'Adresse e-mail' not in df.columns or 'nom' not in df.columns or 'telephone' not in df.columns:
        return "Erreur : Le fichier Excel doit contenir les colonnes 'Adresse e-mail', 'nom', et 'telephone'."
    
    # Extraire les emails, noms et téléphones
    for index, row in df.iterrows():
        email = row['Adresse e-mail']  # Utiliser le bon nom de la colonne
        nom = row['nom']  # Assure-toi que le nom est dans la colonne correcte
        telephone = row['telephone']  # Assure-toi que le téléphone est dans la colonne correcte
        new_client = Client(nom=nom, email=email, telephone=telephone, repondu=False)
        db.session.add(new_client)  # Ajouter le client à la session
        db.session.commit()  # Sauvegarder dans la base de données
        print(f"Client ajouté : {new_client.nom}, {new_client.email}, {new_client.telephone}")
        # Appeler la fonction pour envoyer un email à chaque destinataire
        send_welcome_email(email, nom, telephone)


# Route pour supprimer un client
@app.route('/delete/<int:id_client>')
def delete_client(id_client):
    client = Client.query.get(id_client)  # Récupérer le client par ID
    if client:
        db.session.delete(client)  # Supprimer le client de la base de données
        db.session.commit()  # Sauvegarder les changements
        print(f"Client {client.nom} supprimé.")  # Confirmation dans la console
    return redirect(url_for('index'))  # Rediriger vers la liste des clients après suppression


if __name__ == '__main__':
    app.run(debug=True, port=5001)
