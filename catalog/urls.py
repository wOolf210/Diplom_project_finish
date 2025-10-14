from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.ProductListView.as_view(), name="product_list"),
    path("product/<int:pk>/", views.ProductDetailView.as_view(), name="product_detail"),

    path("product/add/", views.product_create, name="product_add"),
    path("product/<int:pk>/edit/", views.product_update, name="product_edit"),
    path("product/<int:pk>/delete/", views.product_delete, name="product_delete"),

    path("categories/", views.CategoryListView.as_view(), name="category_list"),
    path("categories/add/", views.category_create, name="category_add"),
    path("categories/<int:pk>/edit/", views.category_update, name="category_edit"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),

    path("home/", views.home, name="home"),
]
