from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SeasonViewSet, CategoryViewSet, ProductViewSet,CustomerOrderViewSet

router = DefaultRouter()
router.register(r'seasons', SeasonViewSet, basename='season')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
# Ajoute cette ligne dans ton router
router.register(r'orders', CustomerOrderViewSet, basename='order')
urlpatterns = [
    path('', include(router.urls)),
]