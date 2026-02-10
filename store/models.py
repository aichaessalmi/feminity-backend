import uuid
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings  # Import pour gérer le domaine local/prod

def gen_uuid():
    return uuid.uuid4()

# --- MODÈLES ---

class Category(models.Model):
    id = models.UUIDField(primary_key=True, default=gen_uuid, editable=False)
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name

class Season(models.Model):
    id = models.UUIDField(primary_key=True, default=gen_uuid, editable=False)
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

class Size(models.Model):
    id = models.UUIDField(primary_key=True, default=gen_uuid, editable=False)
    label = models.CharField(max_length=50)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('label',)
        ordering = ['order', 'label']

    def __str__(self):
        return self.label

class Color(models.Model):
    id = models.UUIDField(primary_key=True, default=gen_uuid, editable=False)
    name = models.CharField(max_length=100)
    hex_code = models.CharField(max_length=7, blank=True, null=True)

    class Meta:
        unique_together = ('name',)
        ordering = ['name']

    def __str__(self):
        return self.name

class Product(models.Model):
    id = models.UUIDField(primary_key=True, default=gen_uuid, editable=False)
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    season = models.ForeignKey(Season, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    sizes = models.ManyToManyField(Size, related_name='products', blank=True)
    colors = models.ManyToManyField(Color, related_name='products', blank=True)
    
    show_in_carousel = models.BooleanField(default=False)
    color_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

class ProductColorImage(models.Model):
    id = models.UUIDField(primary_key=True, default=gen_uuid, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='color_images')
    color = models.ForeignKey(Color, on_delete=models.PROTECT)
    image = models.ImageField(upload_to='product_color_images/')
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('product', 'color')

    def __str__(self):
        return f"{self.product.name} - {self.color.name}"

class CustomerOrder(models.Model):
    CURRENCY_CHOICES = [('MAD', 'MAD'), ('EUR', 'EUR'), ('USD', 'USD')]
    id = models.UUIDField(primary_key=True, default=gen_uuid, editable=False)
    full_name = models.CharField(max_length=255)
    address = models.CharField(max_length=512)
    city = models.CharField(max_length=200)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    selected_color = models.ForeignKey(Color, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='MAD')
    created_at = models.DateTimeField(auto_now_add=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    selected_size = models.CharField(max_length=50, blank=True, null=True)
    selected_colors = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Commande {self.id} - {self.full_name}"


# --- SIGNAL DE SYNCHRONISATION GOOGLE SHEETS ---

@receiver(post_save, sender=CustomerOrder)
def sync_order_to_google_sheet(sender, instance, created, **kwargs):
    if created:
        print(f"\n[SIGNAL] Nouvelle commande détectée (ID: {instance.id})")
        
        from .services.google_sheets import append_order_to_sheet

        # 1. RÉCUPÉRATION DE L'IMAGE PROPREMENT
        product_image_url = ""
        # On cherche l'image correspondant à la couleur sélectionnée
        color_img = ProductColorImage.objects.filter(
            product=instance.product, 
            color=instance.selected_color
        ).first()
        
        # Fallback : si pas d'image couleur, on prend la première disponible
        if not color_img:
            color_img = ProductColorImage.objects.filter(product=instance.product).first()
            
        if color_img:
            image_url = color_img.image.url
            # Si l'image est hébergée sur Cloudinary, l'URL commence déjà par http
            if image_url.startswith('http'):
                product_image_url = image_url
            else:
                # Si on est en local (localhost), on ajoute le domaine manuellement
                # SITE_URL doit être défini dans settings.py (ex: http://127.0.0.1:8000)
                domain = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')
                product_image_url = domain + image_url

        # 2. PRÉPARATION DES DONNÉES POUR LE SHEET
        order_data = {
            "id": str(instance.id),
            "full_name": instance.full_name,
            "address": instance.address,
            "city": instance.city,
            "phone": instance.phone,
            "product_name": instance.product.name,
            "category_name": instance.product.category.name if instance.product.category else "Vêtement",
            "product_image": product_image_url,
            "selected_size": instance.selected_size,
            "selected_colors": instance.selected_colors,
            "quantity": instance.quantity,
            "total_price": str(instance.total_price),
            "created_at": instance.created_at.isoformat(),
        }

        # 3. ENVOI AU SERVICE GOOGLE SHEETS
        try:
            print(f"[SIGNAL] Envoi de la commande de {instance.full_name} vers Google Sheets...")
            result = append_order_to_sheet(order_data)
            
            if result.get('success'):
                print(f"[SIGNAL] SUCCÈS : {result.get('message')}")
            else:
                print(f"[SIGNAL] ÉCHEC : {result.get('error')}")
                
        except Exception as e:
            print(f"[SIGNAL] ERREUR CRITIQUE lors de l'appel : {str(e)}")