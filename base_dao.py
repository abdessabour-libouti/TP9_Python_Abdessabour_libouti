from abc import ABC, abstractmethod
from models import Client, Produit


class BoutiqueDBError(Exception):
    """Exception levée en cas d'erreur de connexion ou d'exécution SQL."""


class BoutiqueDAO(ABC):
    """Contrat commun pour les accès données SQLite et MySQL."""

    @abstractmethod
    def initialiser_tables(self) -> None:
        """Crée les tables produits et clients si elles n'existent pas."""

    @abstractmethod
    def ajouter_produit(self, produit: Produit) -> int:
        """Insère un produit et retourne son identifiant généré."""

    @abstractmethod
    def lister_produits(self) -> list[Produit]:
        """Retourne tous les produits triés par id."""

    @abstractmethod
    def modifier_prix_produit(self, produit_id: int, nouveau_prix: float) -> bool:
        """Met à jour le prix d'un produit ; retourne True si trouvé."""

    @abstractmethod
    def ajouter_client(self, client: Client) -> int:
        """Insère un client et retourne son identifiant généré."""

    @abstractmethod
    def lister_clients(self) -> list[Client]:
        """Retourne tous les clients triés par id."""

    @abstractmethod
    def rechercher_client_par_email(self, email: str) -> Client | None:
        """Recherche un client par son email (ou None si absent)."""