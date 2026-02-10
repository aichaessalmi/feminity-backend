import os
from store.services.google_sheets import append_order_to_sheet

# Simulation d'une commande
commande_test = {
    "id": "test-123",
    "full_name": "Test Diagnostic",
    "phone": "0600000000",
    "city": "Casablanca",
    "address": "Rue de test",
    "product_name": "Produit Test",
    "selected_colors": "Rouge: M",
    "total_price": "100",
    "created_at": "2026-02-08T12:00:00Z"
}

print("--- Début du test ---")
try:
    resultat = append_order_to_sheet(commande_test)
    print(f"Résultat : {resultat}")
except Exception as e:
    print(f"ERREUR : {e}")