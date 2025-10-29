from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from catalog.models import Product
from .models import Cart, CartItem, Order, OrderItem, ORDER_STATUS
from .forms import CheckoutForm

PROMOCODES = {
    'CYBER10': Decimal('10'),
    'WELCOME5': Decimal('5'),
}


def get_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, _ = CartItem.objects.get_or_create(cart=cart, product=product)

    if cart_item.quantity + 1 > product.stock:
        messages.warning(request, f"Нельзя добавить больше {product.stock} единиц товара {product.name}.")
    else:
        cart_item.quantity += 1
        cart_item.save()
        messages.success(request, f"{product.name} добавлен в корзину.")

    return redirect('orders:cart')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    messages.info(request, f"{item.product.name} удалён из корзины.")
    return redirect('orders:cart')


@login_required
def cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('product').all()
    total_price = sum(item.product.price * item.quantity for item in items)
    return render(request, 'orders/cart.html', {
        'cart_items': items,
        'total_price': total_price
    })


@login_required
def checkout_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('product').all()

    if not items:
        messages.warning(request, "Ваша корзина пуста!")
        return redirect('orders:cart')

    discount = Decimal('0')
    promocode_input = ''

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            promocode_input = form.cleaned_data.get('promo_code', '').upper()
            discount = PROMOCODES.get(promocode_input, Decimal('0'))

            total_price = sum(Decimal(item.product.price) * item.quantity for item in items)
            total_price_with_discount = total_price * (Decimal('100') - discount) / Decimal('100')

            order = Order.objects.create(
                user=request.user,
                total_price=total_price_with_discount,
                promocode=promocode_input if discount > 0 else '',
                discount_percent=discount
            )

            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )

            cart.items.all().delete()
            messages.success(request, "Заказ успешно оформлен!")
            return redirect('orders:order_list')
    else:
        form = CheckoutForm()

    total_price = sum(Decimal(item.product.price) * item.quantity for item in items)
    total_price_with_discount = total_price * (Decimal('100') - discount) / Decimal('100')

    return render(request, 'orders/checkout.html', {
        'cart_items': items,
        'total_price': total_price,
        'discount': discount,
        'total_price_with_discount': total_price_with_discount,
        'form': form,
        'promocode_input': promocode_input
    })


@login_required
def order_list_view(request):
    status_filter = request.GET.get('status')
    if hasattr(request.user, 'profile') and request.user.profile.role in ['admin', 'moderator']:
        orders = Order.objects.all()
    else:
        orders = Order.objects.filter(user=request.user)

    if status_filter:
        orders = orders.filter(status=status_filter)

    orders = orders.order_by('-created_at')

    return render(request, 'orders/order_list.html', {
        'orders': orders,
        'status_filter': status_filter,
        'order_status_choices': ORDER_STATUS
    })


@login_required
def order_detail_view(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if request.user != order.user and not (
        request.user.is_staff or getattr(request.user.profile, 'role', '') in ['admin', 'moderator']
    ):
        messages.error(request, "У вас нет доступа к этому заказу.")
        return redirect('orders:order_list')

    return render(request, 'orders/order_detail.html', {
        'order': order,
        'order_status_choices': ORDER_STATUS,
    })


@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == 'new':
        order.status = 'cancelled'
        order.save()
        messages.warning(request, "Заказ отменён.")
    else:
        messages.error(request, "Этот заказ уже нельзя отменить.")
    return redirect('orders:order_list')


@require_POST
@login_required
def change_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if not (request.user.is_staff or getattr(request.user.profile, 'role', '') in ['admin', 'moderator']):
        messages.error(request, "У вас нет прав для изменения статуса.")
        return redirect('orders:order_detail', order_id=order.id)

    new_status = request.POST.get('status')
    if new_status in dict(ORDER_STATUS):
        order.status = new_status
        order.save()
        messages.success(request, "✅ Статус заказа успешно обновлён!")
    else:
        messages.error(request, "❌ Недопустимый статус.")

    return redirect('orders:order_detail', order_id=order.id)
