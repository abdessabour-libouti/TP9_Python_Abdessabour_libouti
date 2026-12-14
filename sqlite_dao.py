from contextlib import contextmanager
from pathlib import Path
import sqlite3

from base_dao import BoutiqueDAO, BoutiqueDBError
from models import Client, Produit


class SQLiteBoutiqueDAO(BoutiqueDAO):
    def __init__(self, db_path: str | Path = "boutique.db") -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connexion(self):
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
        except sqlite3.Error as err:
            raise BoutiqueDBError(f"Connexion SQLite impossible ('{self.db_path}') : {err}") from err

        try:
            yield conn
            conn.commit()
        except sqlite3.Error as err:
            conn.rollback()
            raise BoutiqueDBError(f"Erreur SQLite pendant l'opération : {err}") from err
        finally:
            conn.close()

    def initialiser_tables(self) -> None:
        sql_produits = """
        CREATE TABLE IF NOT EXISTS produits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prix REAL NOT NULL CHECK (prix >= 0)
        );
        """
        sql_clients = """
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        );
        """
        with self._connexion() as conn:
            cur = conn.cursor()
            cur.execute(sql_produits)
            cur.execute(sql_clients)

    def ajouter_produit(self, produit: Produit) -> int:
        sql = "INSERT INTO produits (nom, prix) VALUES (?, ?);"
        with self._connexion() as conn:
            cur = conn.cursor()
            cur.execute(sql, (produit.nom, produit.prix))
            produit.id = cur.lastrowid
            return int(produit.id)

    def lister_produits(self) -> list[Produit]:
        sql = "SELECT id, nom, prix FROM produits ORDER BY id ASC;"
        with self._connexion() as conn:
            rows = conn.execute(sql).fetchall()
            return [Produit(id=r["id"], nom=r["nom"], prix=r["prix"]) for r in rows]

    def modifier_prix_produit(self, produit_id: int, nouveau_prix: float) -> bool:
        if nouveau_prix < 0:
            raise ValueError("Le nouveau prix ne peut pas être négatif.")
        sql = "UPDATE produits SET prix = ? WHERE id = ?;"
        with self._connexion() as conn:
            cur = conn.cursor()
            cur.execute(sql, (float(nouveau_prix), produit_id))
            return cur.rowcount > 0

    def ajouter_client(self, client: Client) -> int:
        sql = "INSERT INTO clients (nom, email) VALUES (?, ?);"
        try:
            with self._connexion() as conn:
                cur = conn.cursor()
                cur.execute(sql, (client.nom, client.email))
                client.id = cur.lastrowid
                return int(client.id)
        except BoutiqueDBError as err:
            if "UNIQUE constraint failed: clients.email" in str(err):
                raise BoutiqueDBError(f"Un client avec l'email '{client.email}' existe déjà.") from err
            raise

    def lister_clients(self) -> list[Client]:
        sql = "SELECT id, nom, email FROM clients ORDER BY id ASC;"
        with self._connexion() as conn:
            rows = conn.execute(sql).fetchall()
            return [Client(id=r["id"], nom=r["nom"], email=r["email"]) for r in rows]

    def rechercher_client_par_email(self, email: str) -> Client | None:
        sql = "SELECT id, nom, email FROM clients WHERE LOWER(email) = LOWER(?);"
        with self._connexion() as conn:
            row = conn.execute(sql, (email.strip(),)).fetchone()
            if row is None:
                return None
            return Client(id=row["id"], nom=row["nom"], email=row["email"])