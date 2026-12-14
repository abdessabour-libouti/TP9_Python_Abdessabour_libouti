from base_dao import BoutiqueDAO, BoutiqueDBError
from models import Client, Produit
from mysql_dao import MySQLBoutiqueDAO
from sqlite_dao import SQLiteBoutiqueDAO


def choisir_dao() -> BoutiqueDAO:
    print("\n=== Choix de la base de données ===")
    print("1. SQLite (boutique.db)")
    print("2. MySQL  (boutique)")
    choix = input("Votre choix [1/2] : ").strip()

    if choix == "2":
        host = input("Hôte MySQL [localhost] : ").strip() or "localhost"
        port_raw = input("Port [3306] : ").strip() or "3306"
        user = input("Utilisateur [root] : ").strip() or "root"
        password = input("Mot de passe [] : ")
        database = input("Base de données [boutique] : ").strip() or "boutique"
        return MySQLBoutiqueDAO(
            host=host,
            port=int(port_raw),
            user=user,
            password=password,
            database=database,
        )

    return SQLiteBoutiqueDAO("boutique.db")


def test_rapide_crud(dao: BoutiqueDAO) -> None:
    """Exécute un scénario de test automatique d'insertion, lecture, mise à jour et recherche."""
    print("\n--- Exécution du scénario de test CRUD ---")
    dao.initialiser_tables()

    p1 = Produit(nom="Clavier Mécanique", prix=89.90)
    p2 = Produit(nom="Souris Sans Fil", prix=39.50)
    dao.ajouter_produit(p1)
    dao.ajouter_produit(p2)

    modifie = dao.modifier_prix_produit(p1.id, 74.90)
    print("Prix modifié :", modifie)

    print("Produits en base :")
    for prod in dao.lister_produits():
        print(" ", prod)

    c1 = Client(nom="Salma Bennani", email="salma.bennani@exemple.com")
    dao.ajouter_client(c1)
    print("Clients en base :")
    for cli in dao.lister_clients():
        print(" ", cli)

    trouve = dao.rechercher_client_par_email("SALMA.BENNANI@EXEMPLE.COM")
    print("Recherche par email :", trouve)


def afficher_menu() -> None:
    print("\n=== Menu Boutique ===")
    print("1. Ajouter un produit")
    print("2. Lister tous les produits")
    print("3. Modifier le prix d'un produit")
    print("4. Ajouter un client")
    print("5. Lister tous les clients")
    print("6. Rechercher un client par email")
    print("7. Lancer le test CRUD automatique")
    print("0. Quitter")


def executer_cli() -> None:
    try:
        dao = choisir_dao()
        dao.initialiser_tables()
    except (ValueError, BoutiqueDBError) as err:
        print(f"[Erreur d'initialisation] {err}")
        return

    while True:
        afficher_menu()
        option = input("Choisissez une option : ").strip()

        try:
            if option == "1":
                nom = input("Nom du produit : ")
                prix = float(input("Prix : "))
                produit = Produit(nom=nom, prix=prix)
                pid = dao.ajouter_produit(produit)
                print(f"Produit ajouté avec l'ID #{pid}.")

            elif option == "2":
                produits = dao.lister_produits()
                if not produits:
                    print("Aucun produit enregistré.")
                else:
                    for p in produits:
                        print(" ", p)

            elif option == "3":
                pid = int(input("ID du produit à modifier : "))
                nouveau_prix = float(input("Nouveau prix : "))
                if dao.modifier_prix_produit(pid, nouveau_prix):
                    print("Prix mis à jour avec succès.")
                else:
                    print(f"Aucun produit trouvé avec l'ID #{pid}.")

            elif option == "4":
                nom = input("Nom du client : ")
                email = input("Email du client : ")
                client = Client(nom=nom, email=email)
                cid = dao.ajouter_client(client)
                print(f"Client ajouté avec l'ID #{cid}.")

            elif option == "5":
                clients = dao.lister_clients()
                if not clients:
                    print("Aucun client enregistré.")
                else:
                    for c in clients:
                        print(" ", c)

            elif option == "6":
                email = input("Email à rechercher : ")
                client = dao.rechercher_client_par_email(email)
                if client:
                    print("Client trouvé :", client)
                else:
                    print("Aucun client trouvé pour cet email.")

            elif option == "7":
                test_rapide_crud(dao)

            elif option == "0":
                print("Fermeture de l'application.")
                break

            else:
                print("Option invalide.")

        except ValueError as err:
            print(f"[Erreur de saisie / validation] {err}")
        except BoutiqueDBError as err:
            print(f"[Erreur base de données] {err}")


if __name__ == "__main__":
    executer_cli()