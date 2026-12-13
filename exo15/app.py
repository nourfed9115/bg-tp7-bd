# =====================================================================
# Exercice 15 : Sélection (affichage de toutes les personnes)
# Serveur Web Flask qui écoute sur le port 5000
# =====================================================================


# Import des fonctions nécessaires de Flask
# Flask            : crée le serveur web
# render_template  : affiche un fichier HTML du dossier templates
# request          : permet de récupérer les données envoyées par le formulaire
# redirect         : redirige le navigateur vers une autre route
from flask import Flask, render_template, request, redirect


# Step_1 (TP slide 33 / cours slide 98) : import du connecteur Flask-MySQL
from flaskext.mysql import MySQL


# Création de l'application Flask
app = Flask(__name__)


# Step_2 (TP slide 33) : création de l'objet connecteur MySQL
mysql = MySQL()


# Step_4 (cours slides 101-102) : configuration de la connexion à MySQL
app.config['MYSQL_DATABASE_HOST'] = 'localhost'     # adresse du serveur MySQL
app.config['MYSQL_DATABASE_PORT'] = 3306            # port de MySQL
app.config['MYSQL_DATABASE_USER'] = 'root'          # utilisateur
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root' # mot de passe
app.config['MYSQL_DATABASE_DB'] = 'db_persons'      # nom de la base de données


# Step_3 (TP slide 33) : on initialise le connecteur avec notre application
mysql.init_app(app)


# ---------------------------------------------------------------------
# Route racine "/" : affiche la liste des personnes                 # NOUVEAU
# (TP slide 44 : sélection de toutes les lignes de la table person)  # NOUVEAU
# (cours slides 103-104 : route de lecture et template)              # NOUVEAU
# ---------------------------------------------------------------------
@app.route('/')                                                      # NOUVEAU
def index():                                                         # NOUVEAU
    # 1. Connexion à la base de données                              # NOUVEAU
    conn = mysql.connect()                                           # NOUVEAU

    # 2. Création du curseur                                         # NOUVEAU
    cursor = conn.cursor()                                           # NOUVEAU

    # 3. Requête SELECT : on demande toutes les colonnes de toutes les lignes  # NOUVEAU
    cursor.execute("SELECT * FROM person")                           # NOUVEAU

    # 4. fetchall() récupère toutes les lignes sous forme de liste de tuples  # NOUVEAU
    #    Exemple : [(1, 'WOOD', 'ROSIE', 13), (2, 'DUPONT', 'Ali', 8)]         # NOUVEAU
    data = cursor.fetchall()                                         # NOUVEAU

    # 5. Fermeture du curseur et de la connexion                     # NOUVEAU
    cursor.close()                                                   # NOUVEAU
    conn.close()                                                     # NOUVEAU

    # 6. Affichage du template index.html en lui envoyant les données # NOUVEAU
    #    data=data permet au HTML d'utiliser la variable "data"       # NOUVEAU
    return render_template('index.html', data=data)                  # NOUVEAU


# ---------------------------------------------------------------------
# Route /formAdd : affiche le formulaire d'ajout
# ---------------------------------------------------------------------
@app.route('/formAdd')
def formAdd():
    # Affiche le fichier templates/formAdd.html
    return render_template('formAdd.html')


# ---------------------------------------------------------------------
# Route /formUpdate : affiche le formulaire de mise à jour
# (TP slide 36 : formulaire avec les champs valId, valNom, valPrenom, valPoints)
# ---------------------------------------------------------------------
@app.route('/formUpdate')
def formUpdate():
    # Affiche le fichier templates/formUpdate.html
    return render_template('formUpdate.html')


# ---------------------------------------------------------------------
# Route /formDelete : affiche le formulaire de suppression
# (TP slide 40 : formulaire avec le champ valId uniquement)
# ---------------------------------------------------------------------
@app.route('/formDelete')
def formDelete():
    # Affiche le fichier templates/formDelete.html
    return render_template('formDelete.html')


# ---------------------------------------------------------------------
# Route /addPerson : reçoit les données du formulaire et insère la ligne
# (TP slide 33 : méthode POST uniquement)
# ---------------------------------------------------------------------
@app.route('/addPerson', methods=["POST"])
def doAddPerson():
    # 1. Récupération des données du formulaire
    #    Le texte entre crochets correspond à l'attribut name du champ HTML
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]

    # 2. Connexion à la base de données
    conn = mysql.connect()

    # 3. Création d'un curseur (objet qui exécute les requêtes SQL)
    cursor = conn.cursor()

    # 4. Calcul du nouvel ID
    #    La table person n'a pas d'AUTO_INCREMENT : on calcule donc l'id nous-mêmes.
    #    MAX(id) renvoie la plus grande valeur existante dans la colonne id.
    cursor.execute("SELECT MAX(id) FROM person")

    #    fetchall() renvoie un tuple de tuples, par exemple ((4,),)
    #    [0][0] permet de récupérer le premier élément : 4
    max_id = cursor.fetchall()[0][0]

    #    Si la table est vide, MAX(id) vaut None : on repart de 0
    if max_id is None:
        max_id = 0

    new_id = max_id + 1

    # 5. Insertion de la nouvelle ligne
    #    Les %s sont remplacés par les valeurs du tuple (plus sûr que la concaténation)
    cursor.execute(
        "INSERT INTO person (id, nom, prenom, points) VALUES (%s, %s, %s, %s)",
        (new_id, nom, prenom, points)
    )

    # 6. Confirmation de la requête : sans commit, rien n'est enregistré
    conn.commit()

    # 7. Fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # 8. Redirection vers le formulaire d'ajout
    return redirect('/formAdd')


# ---------------------------------------------------------------------
# Route /updatePerson : reçoit les données du formulaire et met à jour la ligne
# (TP slide 37 : la route est ajoutée après /addPerson, méthode POST)
# (cours slides 111-113 : opération UPDATE du CRUD)
# ---------------------------------------------------------------------
@app.route('/updatePerson', methods=["POST"])
def doUpdatePerson():
    # 1. Récupération des données du formulaire (attributs name du HTML)
    id = request.form["valId"]
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]

    # 2. Connexion à la base de données
    conn = mysql.connect()

    # 3. Création du curseur
    cursor = conn.cursor()

    # 4. Requête UPDATE : on modifie les champs de la ligne dont l'id est donné
    #    Les %s sont remplacés par les valeurs du tuple, dans l'ordre
    cursor.execute(
        "UPDATE person SET nom = %s, prenom = %s, points = %s WHERE id = %s",
        (nom, prenom, points, id)
    )

    # 5. Confirmation de la modification (sans commit, rien n'est enregistré)
    conn.commit()

    # 6. Fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # 7. Redirection vers le formulaire de mise à jour
    return redirect('/formUpdate')


# ---------------------------------------------------------------------
# Route /deletePerson : reçoit l'id et supprime la ligne correspondante
# (TP slide 41 : route ajoutée après les routes existantes, méthode POST)
# (cours slides 111-113 : opération DELETE du CRUD)
# ---------------------------------------------------------------------
@app.route('/deletePerson', methods=["POST"])
def deletePerson():
    # 1. Récupération de l'id envoyé par le formulaire (attribut name="valId")
    id = request.form["valId"]

    # 2. Connexion à la base de données
    conn = mysql.connect()

    # 3. Création du curseur
    cursor = conn.cursor()

    # 4. Requête DELETE : on supprime la ligne dont l'id est donné
    #    Le tuple (id,) remplace le %s ; la virgule finale est obligatoire pour un tuple à un seul élément
    cursor.execute("DELETE FROM person WHERE id = %s", (id,))

    # 5. Confirmation de la suppression (sans commit, rien n'est supprimé)
    conn.commit()

    # 6. Fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # 7. Redirection vers le formulaire de suppression
    return redirect('/formDelete')


# ---------------------------------------------------------------------
# Lancement du serveur sur le port 5000
# ---------------------------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True, port=5000)