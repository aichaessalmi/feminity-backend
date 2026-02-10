# store/admin.py
from django.contrib import admin
from django.forms import ValidationError
from django.utils.safestring import mark_safe # Pour afficher les images
from .models import (
    Category, Season, Size, Color, Product,
    ProductColorImage, CustomerOrder
)

class ProductColorImageInline(admin.TabularInline):
    model = ProductColorImage
    extra = 0
    readonly_fields = ('created_at', 'image_preview')
    
    # Affiche une petite miniature de l'image dans l'admin
    def image_preview(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="80" height="auto" style="border-radius: 5px;"/>')
        return "Pas d'image"
    
    image_preview.short_description = 'Aperçu'

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    list_display = ('label', 'order')
    search_fields = ('label',)
    ordering = ('order',)

@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'hex_code', 'color_swatch')
    
    # Affiche un petit carré de la couleur
    def color_swatch(self, obj):
        if obj.hex_code:
            return mark_safe(f'<div style="width: 20px; height: 20px; background-color: {obj.hex_code}; border: 1px solid #000; border-radius: 3px;"></div>')
        return "-"
    color_swatch.short_description = 'Aperçu'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # Ajout de 'show_in_carousel' dans la liste
    list_display = ('name', 'category', 'price', 'show_in_carousel', 'is_active', 'color_count')
    
    # Ajout de 'show_in_carousel' dans les filtres à droite
    list_filter = ('show_in_carousel', 'category', 'season', 'is_active')
    
    # Permet de cocher "Sélection du moment" directement depuis la liste sans ouvrir le produit
    list_editable = ('show_in_carousel', 'is_active')
    
    search_fields = ('name', 'description')
    filter_horizontal = ('sizes', 'colors')
    inlines = [ProductColorImageInline]

    def save_model(self, request, obj, form, change):
        try:
            obj.full_clean()
        except ValidationError:
            raise
        super().save_model(request, obj, form, change)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        obj = form.instance
        if obj.color_count is not None:
            colors_count = obj.colors.count()
            if colors_count > obj.color_count:
                # Note: Dans l'admin, ce message s'affichera lors de la sauvegarde
                from django.contrib import messages
                messages.error(request, f"Attention: Le produit a {colors_count} couleurs sélectionnées mais le quota est de {obj.color_count}.")

@admin.register(ProductColorImage)
class ProductColorImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'color', 'image_thumbnail', 'created_at')
    
    def image_thumbnail(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="50" height="auto" />')
        return "-"
    image_thumbnail.short_description = 'Image'

@admin.register(CustomerOrder)
class CustomerOrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'product', 'selected_color', 'quantity', 'total_price', 'currency', 'created_at')
    search_fields = ('full_name', 'address', 'city', 'product__name')
    list_filter = ('created_at', 'currency')
    readonly_fields = ('created_at',)