# =====================================================================
# Exercice 12 : Formulaire d'insertion d'une personne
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

# Route racine "/" : affiche directement le formulaire d'ajout
@app.route('/')
def index():
    return render_template('formAdd.html')

# ---------------------------------------------------------------------
# Route /formAdd : affiche le formulaire d'ajout
# ---------------------------------------------------------------------
@app.route('/formAdd')
def formAdd():
    # Affiche le fichier templates/formAdd.html
    return render_template('formAdd.html')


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
    #    La table person n'a pas d'AUTO_INCREMENT : on doit donc calculer l'id nous-mêmes.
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
    #    Les %s sont remplacés par les valeurs du tuple (plus sûr que la concaténation de texte)
    cursor.execute(
        "INSERT INTO person (id, nom, prenom, points) VALUES (%s, %s, %s, %s)",
        (new_id, nom, prenom, points)
    )

    # 6. Confirmation de la requête : sans commit, rien n'est enregistré dans la base
    conn.commit()

    # 7. Fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # 8. Redirection vers le formulaire (on ne reste pas sur la page POST)
    return redirect('/formAdd')


# ---------------------------------------------------------------------
# Lancement du serveur sur le port 5000
# ---------------------------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True, port=5000)