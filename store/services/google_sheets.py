import json
import os
from datetime import datetime
from typing import List, Dict, Any

# Bibliothèques officielles Google
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# ============================================================================
# CONFIGURATION
# ============================================================================

# ID du Google Sheet (extrait de l'URL)
SPREADSHEET_ID = "1vLuYrgpdE4T22QhzEJrRUM2sARxgH5kl8lawBIb7UvY"

# Nom exact de l'onglet dans le Google Sheet
SHEET_NAME = "25-26 Sales"

# Chemin dynamique vers votre fichier JSON
# Comme le script est dans 'store/services/', on cherche le fichier dans le même dossier
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
GOOGLE_CREDENTIALS_PATH = os.path.join(CURRENT_DIR, 'google_keys.json')

# Valeurs par défaut pour le tableau
DEFAULT_COMPTE = "siteWeb"
DEFAULT_CONFIRMATION = "A telephoner"

# ============================================================================
# FONCTIONS D'AUTHENTIFICATION
# ============================================================================

def load_google_credentials():
    """
    Charge les credentials standards de Google Service Account.
    """
    if not os.path.exists(GOOGLE_CREDENTIALS_PATH):
        raise FileNotFoundError(
            f"Fichier de credentials non trouvé : {GOOGLE_CREDENTIALS_PATH}\n"
            "Vérifiez que google_keys.json est bien dans le dossier store/services/"
        )
    
    # Autorisations requises (Scopes)
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    
    # Utilisation de la méthode officielle Service Account
    return service_account.Credentials.from_service_account_file(
        GOOGLE_CREDENTIALS_PATH, 
        scopes=SCOPES
    )

def get_sheets_service():
    """
    Crée et retourne un service Google Sheets API.
    """
    creds = load_google_credentials()
    return build('sheets', 'v4', credentials=creds)

# ============================================================================
# LOGIQUE DE TRAITEMENT DES DONNÉES
# ============================================================================

def parse_selected_colors(selected_colors: str) -> List[Dict[str, str]]:
    """
    Parse la chaîne "Couleur: Taille | Couleur: Taille"
    """
    if not selected_colors or not selected_colors.strip():
        return [{"color": "", "size": ""}]
    
    combinations = []
    parts = selected_colors.split("|")
    
    for part in parts:
        part = part.strip()
        if not part: continue
            
        if ":" in part:
            color_size = part.split(":", 1)
            combinations.append({
                "color": color_size[0].strip(),
                "size": color_size[1].strip() if len(color_size) > 1 else ""
            })
        else:
            combinations.append({"color": part, "size": ""})
    
    return combinations if combinations else [{"color": "", "size": ""}]

def format_date(iso_date: str) -> str:
    if not iso_date: return ""
    try:
        # On convertit la date ISO
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        
        # Liste des mois en anglais (abrégés)
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", 
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        
        # On récupère le nom du mois via l'index (dt.month - 1)
        month_name = months[dt.month - 1]
        
        # On formate le jour sur 2 chiffres (07, 08...)
        day = dt.strftime("%d")
        
        # On retourne le format final : "Feb 07"
        return f"{month_name} {day}"
    except:
        return iso_date
def build_row_data(order: Dict[str, Any], color: str, size: str, is_first: bool) -> List[str]:
    """
    Mapping exact A à U. 
    Le prix total s'affiche uniquement sur la première ligne.
    """
    # On crée une ligne vide de 21 colonnes (Index 0 à 20)
    row = [""] * 21 
    
    row[0]  = ""                                       # A: Vide (pour laisser votre ID auto)
    row[1]  = format_date(order.get("created_at", "")) # B: Date
    row[2]  = order.get("product_name", "")            # C: note Produit
    row[3]  = ""                                       # D: Ste
    row[5]  = "web site"                               # F: Compte
    
    img_url = order.get("product_image", "")
    if img_url:
        row[7] = f'=IMAGE("{img_url}")'                # H: Photo
    else:
        row[7] = ""
        
    row[8]  = order.get("category_name", "")           # I: Category
    row[9]  = color                                    # J: Color
    row[10] = size                                     # K: Taille
    row[11] = order.get("city", "")                    # L: Ville
    row[12] = order.get("address", "")                 # M: Address
    row[13] = order.get("phone", "")                   # N: Tel
    row[16] = order.get("full_name", "")               # Q: Nom
    
    # --- LOGIQUE DU PRIX (R: Index 17) ---
    if is_first:
        # Première ligne : Prix Total (incluant les 15 DH)
        row[17] = f"{order.get('total_price', '')} DH"
    else:
        # Lignes suivantes : On met 0 pour ne pas fausser le total
        row[17] = "0 DH Inclus"
    
    row[18] = "A téléphoner"                           # S: Confirmation
    
    return row
def append_order_to_sheet(order: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ajoute la commande au Google Sheet en gérant le prix unique.
    """
    try:
        service = get_sheets_service()
        combinations = parse_selected_colors(order.get("selected_colors", ""))
        
        rows_to_add = []
        # On utilise enumerate pour savoir quelle ligne est la première (index 0)
        for index, combo in enumerate(combinations):
            is_first = (index == 0)
            row = build_row_data(order, combo["color"], combo["size"], is_first)
            rows_to_add.append(row)
        
        # On garde votre plage A:U
        range_name = f"'{SHEET_NAME}'!A:U"
        body = {"values": rows_to_add}
        
        result = service.spreadsheets().values().append(
            spreadsheetId=SPREADSHEET_ID,
            range=range_name,
            valueInputOption="USER_ENTERED",
            insertDataOption="INSERT_ROWS",
            body=body
        ).execute()
        
        return {"success": True, "message": "Commande ajoutée !"}
        
    except HttpError as e:
        return {"success": False, "error": f"Erreur Google API: {e}"}
    except Exception as e:
        return {"success": False, "error": str(e)}
# Test rapide si lancé directement
if __name__ == "__main__":
    test_order = {
        "full_name": "Test Client",
        "product_name": "Produit Test",
        "selected_colors": "Rouge: M",
        "total_price": "100",
        "created_at": datetime.now().isoformat()
    }
    print("Test d'envoi...")
    print(append_order_to_sheet(test_order))