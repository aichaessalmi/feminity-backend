from rest_framework import viewsets, permissions
from .models import Season, Category, Product
from .serializers import SeasonSerializer, CategorySerializer, ProductSerializer
from .models import CustomerOrder
from .serializers import CustomerOrderSerializer

class CustomerOrderViewSet(viewsets.ModelViewSet): # ModelViewSet permet le POST (création)
    queryset = CustomerOrder.objects.all()
    serializer_class = CustomerOrderSerializer
    permission_classes = [permissions.AllowAny]
class SeasonViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Liste les saisons (Printemps/Été, etc.)
    """
    queryset = Season.objects.all()
    serializer_class = SeasonSerializer

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Liste les catégories (Robes, Ensembles, etc.)
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Liste les produits avec support des filtres :
    - category : filtrer par ID de catégorie
    - season : filtrer par ID de saison
    - featured : si 'true', renvoie uniquement la "Sélection du moment"
    - search : recherche par nom
    """
    serializer_class = ProductSerializer

    def get_queryset(self):
        # On ne récupère que les produits actifs par défaut
        queryset = Product.objects.filter(is_active=True)

        # 1. Filtre "Sélection du moment" (Carousel)
        # Utilisation : /api/products/?featured=true
        featured = self.request.query_params.get('featured')
        if featured == 'true':
            queryset = queryset.filter(show_in_carousel=True)

        # 2. Filtre par Catégorie
        # Utilisation : /api/products/?category=UUID_DE_LA_CAT
        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # 3. Filtre par Saison
        # Utilisation : /api/products/?season=UUID_DE_LA_SAISON
        season_id = self.request.query_params.get('season')
        if season_id:
            queryset = queryset.filter(season_id=season_id)

        # 4. Recherche par nom (SearchBar)
        # Utilisation : /api/products/?search=nom_du_vêtement
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search)

        return queryset.order_by('-created_at')