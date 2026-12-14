from dataclasses import dataclass


@dataclass
class Produit:
    nom: str
    prix: float
    id: int | None = None

    def __post_init__(self) -> None:
        if not self.nom or not self.nom.strip():
            raise ValueError("Le nom du produit est obligatoire.")
        if self.prix < 0:
            raise ValueError("Le prix d'un produit ne peut pas être négatif.")
        self.nom = self.nom.strip()
        self.prix = float(self.prix)

    def __str__(self) -> str:
        ref = self.id if self.id is not None else "nouveau"
        return f"[Produit #{ref}] {self.nom} — {self.prix:.2f} €"


@dataclass
class Client:
    nom: str
    email: str
    id: int | None = None

    def __post_init__(self) -> None:
        if not self.nom or not self.nom.strip():
            raise ValueError("Le nom du client est obligatoire.")
        if not self.email or "@" not in self.email:
            raise ValueError("Adresse email invalide.")
        self.nom = self.nom.strip()
        self.email = self.email.strip().lower()

    def __str__(self) -> str:
        ref = self.id if self.id is not None else "nouveau"
        return f"[Client #{ref}] {self.nom} <{self.email}>"