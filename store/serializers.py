from rest_framework import serializers
from .models import Season, Category, Product, Color, Size, ProductColorImage, CustomerOrder

# 1. Serializer pour les Saisons
class SeasonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Season
        fields = '__all__'

# 2. Serializer pour les Catégories
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

# 3. Serializer pour les Couleurs
class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['id', 'name', 'hex_code'] 

# 4. Serializer pour les Tailles
class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ['id', 'label']

# 5. Serializer pour les Images liées aux couleurs
class ProductColorImageSerializer(serializers.ModelSerializer):
    color_id = serializers.ReadOnlyField(source='color.id')
    
    class Meta:
        model = ProductColorImage
        fields = ['id', 'color_id', 'image']

# 6. Serializer complet pour les Produits
class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    season_name = serializers.ReadOnlyField(source='season.name')
    colors = ColorSerializer(many=True, read_only=True)
    sizes = SizeSerializer(many=True, read_only=True)
    images = ProductColorImageSerializer(many=True, read_only=True, source='color_images')

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'price', 
            'category_name', 'season_name', 
            'colors', 'sizes', 'images', 
            'show_in_carousel', 'is_active'
        ]

# 7. Serializer pour les Commandes (CELUI QU'ON VEUT !)
class CustomerOrderSerializer(serializers.ModelSerializer):
    # Ces champs vont chercher les infos automatiquement dans le produit lié
    product_name = serializers.ReadOnlyField(source='product.name')
    product_image = serializers.SerializerMethodField()

    class Meta:
        model = CustomerOrder
        fields = [
            'id', 
            'full_name', 
            'address', 
            'city', 
            'phone',  # Tu as ajouté phone, c'est super !
            'product', 
            'product_name', 
            'product_image', 
            'selected_size', 
            'selected_colors', 
            'quantity', 
            'total_price', 
            'created_at'
        ]

    def get_product_image(self, obj):
        first_image = obj.product.color_images.first()
        if first_image:
            # Assure-toi que request est passé au context pour avoir l'URL absolue (http://...)
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(first_image.image.url)
            return first_image.image.url
        return None