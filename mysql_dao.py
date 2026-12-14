from contextlib import contextmanager

from base_dao import BoutiqueDAO, BoutiqueDBError
from models import Client, Produit

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
except ImportError as import_err:
    mysql = None
    MySQLError = Exception
    _IMPORT_ERROR = import_err
else:
    _IMPORT_ERROR = None


class MySQLBoutiqueDAO(BoutiqueDAO):
    def __init__(
        self,
        host: str = "localhost",
        port: int = 3306,
        user: str = "root",
        password: str = "",
        database: str = "boutique",
    ) -> None:
        self.config = {
            "host": host,
            "port": port,
            "user": user,
            "password": password,
            "database": database,
        }

    @contextmanager
    def _connexion(self):
        if mysql is None:
            raise BoutiqueDBError(
                f"Le pilote 'mysql-connector-python' n'est pas installé : {_IMPORT_ERROR}"
            )

        try:
            conn = mysql.connector.connect(**self.config)
        except MySQLError as err:
            raise BoutiqueDBError(
                f"Connexion MySQL impossible sur {self.config['host']}:{self.config['port']} "
                f"(base '{self.config['database']}') : {err}"
            ) from err

        try:
            yield conn
            conn.commit()
        except MySQLError as err:
            conn.rollback()
            raise BoutiqueDBError(f"Erreur MySQL pendant l'opération : {err}") from err
        finally:
            if conn.is_connected():
                conn.close()

    def initialiser_tables(self) -> None:
        sql_produits = """
        CREATE TABLE IF NOT EXISTS produits (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nom VARCHAR(150) NOT NULL,
            prix DECIMAL(10, 2) NOT NULL CHECK (prix >= 0)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        sql_clients = """
        CREATE TABLE IF NOT EXISTS clients (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nom VARCHAR(150) NOT NULL,
            email VARCHAR(190) NOT NULL UNIQUE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        with self._connexion() as conn:
            cur = conn.cursor()
            cur.execute(sql_produits)
            cur.execute(sql_clients)
            cur.close()

    def ajouter_produit(self, produit: Produit) -> int:
        sql = "INSERT INTO produits (nom, prix) VALUES (%s, %s);"
        with self._connexion() as conn:
            cur = conn.cursor()
            cur.execute(sql, (produit.nom, produit.prix))
            produit.id = cur.lastrowid
            cur.close()
            return int(produit.id)

    def lister_produits(self) -> list[Produit]:
        sql = "SELECT id, nom, prix FROM produits ORDER BY id ASC;"
        with self._connexion() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(sql)
            rows = cur.fetchall()
            cur.close()
            return [Produit(id=r["id"], nom=r["nom"], prix=float(r["prix"])) for r in rows]

    def modifier_prix_produit(self, produit_id: int, nouveau_prix: float) -> bool:
        if nouveau_prix < 0:
            raise ValueError("Le nouveau prix ne peut pas être négatif.")
        sql = "UPDATE produits SET prix = %s WHERE id = %s;"
        with self._connexion() as conn:
            cur = conn.cursor()
            cur.execute(sql, (float(nouveau_prix), produit_id))
            modifie = cur.rowcount > 0
            cur.close()
            return modifie

    def ajouter_client(self, client: Client) -> int:
        sql = "INSERT INTO clients (nom, email) VALUES (%s, %s);"
        try:
            with self._connexion() as conn:
                cur = conn.cursor()
                cur.execute(sql, (client.nom, client.email))
                client.id = cur.lastrowid
                cur.close()
                return int(client.id)
        except BoutiqueDBError as err:
            if "1062" in str(err) or "Duplicate entry" in str(err):
                raise BoutiqueDBError(f"Un client avec l'email '{client.email}' existe déjà.") from err
            raise

    def lister_clients(self) -> list[Client]:
        sql = "SELECT id, nom, email FROM clients ORDER BY id ASC;"
        with self._connexion() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(sql)
            rows = cur.fetchall()
            cur.close()
            return [Client(id=r["id"], nom=r["nom"], email=r["email"]) for r in rows]

    def rechercher_client_par_email(self, email: str) -> Client | None:
        sql = "SELECT id, nom, email FROM clients WHERE LOWER(email) = LOWER(%s) LIMIT 1;"
        with self._connexion() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(sql, (email.strip(),))
            row = cur.fetchone()
            cur.close()
            if row is None:
                return None
            return Client(id=row["id"], nom=row["nom"], email=row["email"])