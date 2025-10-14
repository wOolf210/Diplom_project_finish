from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import user_passes_test
from django.views.generic import ListView, DetailView
from django.utils.text import slugify
from .models import Category, Product
from .forms import ProductForm, CategoryForm

def is_admin(user):
    return user.is_staff

class ProductListView(ListView):
    model = Product
    template_name = "catalog/product_list.html"
    context_object_name = "products"

class ProductDetailView(DetailView):
    model = Product
    template_name = "catalog/product_detail.html"
    context_object_name = "product"

class CategoryListView(ListView):
    model = Category
    template_name = "catalog/category_list.html"
    context_object_name = "categories"

@user_passes_test(is_admin)
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            if not product.slug:
                product.slug = slugify(product.name)
            product.save()
            return redirect("catalog:product_list")
    else:
        form = ProductForm()
    return render(request, "catalog/product_form.html", {"form": form, "title": "Добавить товар"})

@user_passes_test(is_admin)
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save(commit=False)
            if not product.slug:
                product.slug = slugify(product.name)
            product.save()
            return redirect("catalog:product_list")
    else:
        form = ProductForm(instance=product)
    return render(request, "catalog/product_form.html", {"form": form, "title": "Редактировать товар"})

@user_passes_test(is_admin)
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        return redirect("catalog:product_list")
    return render(request, "catalog/confirm_delete.html", {"object": product, "type": "товар"})

@user_passes_test(is_admin)
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            if not category.slug:
                category.slug = slugify(category.name)
            category.save()
            return redirect("catalog:category_list")
    else:
        form = CategoryForm()
    return render(request, "catalog/category_form.html", {"form": form, "title": "Добавить категорию"})

@user_passes_test(is_admin)
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            category = form.save(commit=False)
            if not category.slug:
                category.slug = slugify(category.name)
            category.save()
            return redirect("catalog:category_list")
    else:
        form = CategoryForm(instance=category)
    return render(request, "catalog/category_form.html", {"form": form, "title": "Редактировать категорию"})

@user_passes_test(is_admin)
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.delete()
        return redirect("catalog:category_list")
    return render(request, "catalog/confirm_delete.html", {"object": category, "type": "категорию"})

from django.shortcuts import render

def home(request):
    return render(request, 'home.html')  # если шаблон лежит в templates/

