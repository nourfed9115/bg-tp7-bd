# =====================================================================
# Exercice 16 : Mini-application (TP6 repensé avec MySQL)
# Schéma du TP slide 49 : / ↔ formAdd, formUpdate, formDelete, dataJson
# Serveur Web Flask qui écoute sur le port 5000
# =====================================================================


# Import des fonctions nécessaires de Flask
# Flask            : crée le serveur web
# render_template  : affiche un fichier HTML du dossier templates
# request          : récupère les données envoyées par les formulaires
# redirect         : renvoie vers une autre route
from flask import Flask, render_template, request, redirect


# Step_1 (TP slide 33 / cours slide 98) : import du connecteur Flask-MySQL
from flaskext.mysql import MySQL


# Module json (TP6, slides 33 et 50)
import json


# Création de l'application Flask
app = Flask(__name__)


# Step_2 (TP slide 33) : création de l'objet connecteur MySQL
mysql = MySQL()


# Step_4 (cours slides 101-102) : configuration de la connexion à MySQL
app.config['MYSQL_DATABASE_HOST'] = 'localhost'      # adresse du serveur MySQL
app.config['MYSQL_DATABASE_PORT'] = 3306             # port de MySQL
app.config['MYSQL_DATABASE_USER'] = 'root'           # utilisateur
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'  # mot de passe
app.config['MYSQL_DATABASE_DB'] = 'db_persons'       # nom de la base de données


# Step_3 (TP slide 33) : on initialise le connecteur avec notre application
mysql.init_app(app)


# ---------------------------------------------------------------------
# Fonction qui lit toute la table person (cours slides 103-104)
# Elle renvoie une liste de dictionnaires, comme dans le TP6
# ---------------------------------------------------------------------
def lirePersons():
    # 1. Connexion et curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    # 2. Requête SELECT : toutes les lignes, triées par id
    cursor.execute("SELECT id, nom, prenom, points FROM person ORDER BY id")

    # 3. fetchall() renvoie une liste de tuples, par exemple [(1, 'WOOD', 'ROSIE', 13)]
    rows = cursor.fetchall()

    # 4. Fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # 5. Transformation de chaque tuple en dictionnaire (comme dans le TP6)
    #    r[0] = id, r[1] = nom, r[2] = prenom, r[3] = points
    persons = []
    for r in rows:
        persons.append({"id": r[0], "nom": r[1], "prenom": r[2], "points": int(r[3])})

    return persons


# ---------------------------------------------------------------------
# Fonction qui calcule le nombre de lignes et le total des points (TP6)
# ---------------------------------------------------------------------
def calculer(persons):
    lignes = 0
    points = 0
    # Boucle for sur la liste de personnes
    for p in persons:
        lignes = lignes + 1
        points = points + p["points"]
    return lignes, points


# ---------------------------------------------------------------------
# Route "/" : page d'accueil avec le tableau (TP slide 48)
# ---------------------------------------------------------------------
@app.route("/")
def index():
    persons = lirePersons()
    lignes, points = calculer(persons)
    # Envoi des variables au template index.html
    return render_template("index.html", persons=persons, lignes=lignes, points=points)


# ---------------------------------------------------------------------
# Route /formAdd : affiche le formulaire d'ajout (TP slide 49)
# ---------------------------------------------------------------------
@app.route("/formAdd")
def formAdd():
    return render_template("formAdd.html")


# ---------------------------------------------------------------------
# Route /addPerson : insère une personne dans la table (cours slides 106-110)
# Méthode POST uniquement
# ---------------------------------------------------------------------
@app.route("/addPerson", methods=["POST"])
def addPerson():
    # 1. Récupération des données du formulaire (attributs name du HTML)
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = int(request.form["valPoints"])   # int transforme le texte en nombre

    # 2. Connexion et curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    # 3. La table person n'a pas d'AUTO_INCREMENT : on calcule l'id nous-mêmes
    cursor.execute("SELECT MAX(id) FROM person")
    max_id = cursor.fetchall()[0][0]

    # Si la table est vide, MAX(id) vaut None : on repart de 0
    if max_id is None:
        max_id = 0

    new_id = max_id + 1

    # 4. Insertion de la nouvelle ligne (les %s sont remplacés par le tuple)
    cursor.execute(
        "INSERT INTO person (id, nom, prenom, points) VALUES (%s, %s, %s, %s)",
        (new_id, nom, prenom, points)
    )

    # 5. Confirmation : sans commit, rien n'est enregistré
    conn.commit()

    # 6. Fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # 7. Retour à la page d'accueil (TP slide 49 : addPerson -> /)
    return redirect("/")


# ---------------------------------------------------------------------
# Route /formUpdate : affiche le formulaire de modification (TP slide 36)
# ---------------------------------------------------------------------
@app.route("/formUpdate")
def formUpdate():
    return render_template("formUpdate.html")


# ---------------------------------------------------------------------
# Route /updatePerson : modifie une personne (cours slides 111-113 : UPDATE)
# Méthode POST uniquement
# ---------------------------------------------------------------------
@app.route("/updatePerson", methods=["POST"])
def updatePerson():
    # 1. Récupération des données du formulaire
    id = request.form["valId"]
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]

    # 2. Connexion et curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    # 3. Requête UPDATE : on modifie la ligne dont l'id est donné
    cursor.execute(
        "UPDATE person SET nom = %s, prenom = %s, points = %s WHERE id = %s",
        (nom, prenom, points, id)
    )

    # 4. Confirmation de la modification
    conn.commit()

    # 5. Fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # 6. Retour à la page d'accueil (TP slide 49)
    return redirect("/")


# ---------------------------------------------------------------------
# Route /formDelete : affiche le formulaire de suppression (TP slide 40)
# ---------------------------------------------------------------------
@app.route("/formDelete")
def formDelete():
    return render_template("formDelete.html")


# ---------------------------------------------------------------------
# Route /deletePerson : supprime une personne (cours slides 111-113 : DELETE)
# Méthode POST uniquement
# ---------------------------------------------------------------------
@app.route("/deletePerson", methods=["POST"])
def deletePerson():
    # 1. Récupération de l'id envoyé par le formulaire
    id = request.form["valId"]

    # 2. Connexion et curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    # 3. Requête DELETE : le tuple (id,) remplace le %s
    #    La virgule finale est obligatoire pour un tuple à un seul élément
    cursor.execute("DELETE FROM person WHERE id = %s", (id,))

    # 4. Confirmation de la suppression
    conn.commit()

    # 5. Fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # 6. Retour à la page d'accueil (TP slide 49)
    return redirect("/")


# ---------------------------------------------------------------------
# Route /dataJson : affiche les données au format JSON (TP6, slides 33 et 50)
# ---------------------------------------------------------------------
@app.route("/dataJson")
def dataJson():
    persons = lirePersons()
    lignes, points = calculer(persons)

    # json.dumps transforme le dictionnaire en texte JSON
    contenu = json.dumps({
        "persons": persons,
        "lignes": lignes,
        "points": points
    })

    return render_template("dataJson.html", contenu=contenu)


# ---------------------------------------------------------------------
# Lancement du serveur sur le port 5000
# ---------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)