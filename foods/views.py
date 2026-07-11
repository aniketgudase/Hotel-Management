from django.shortcuts import render, redirect
from django.http import Http404
from foods.models import FoodItems, SizeChart, BaseType, Toppings, Sauce, size_chart, base_type, food_toppings, sauce_choices, order_details
from foods.forms import AddFoodForm, CustomizeForm
from decimal import Decimal
from django.utils import timezone

# Create your views here.
def Food_details(request, food_name):
    try:
        fooditem = FoodItems.objects.get(name=food_name)
    except FoodItems.DoesNotExist:
        raise Http404("Food item not found.")
    
    if request.method == 'POST':
        # Add item to cart with default/no customization
        if 'cart' not in request.session:
            request.session['cart'] = []
        
        # Create cart item with no customization
        cart_item = {
            'food_id': fooditem.id,
            'food_name': fooditem.name,
            'base_price': str(fooditem.price),
            'additional_price': '0',
            'total_price': str(fooditem.price),
            'food_img': fooditem.food_img.url if fooditem.food_img else None,
            'rating': fooditem.rating,
            'quantity': 1,
            'customization': {
                'size': 'Default',
                'base': 'Default',
                'toppings': 'None',
                'sauce': 'Default'
            },
            'selected_size_id': None,
            'selected_base_id': None,
            'selected_toppings': [],
            'selected_sauce_id': None,
        }
        
        # Add to cart
        request.session['cart'].append(cart_item)
        request.session.modified = True
        
        return redirect('cart')
    
    return render(request, "foodDetails.html", {'fooditem': fooditem})


def allfoods(request):
    fooditems = FoodItems.objects.all()
    return render(request,"allfoods.html",{'fooditems':fooditems}) 


def addnewfood(request):
    form = AddFoodForm()
    return render(request,"addnewfood.html",{'form':form})

def customize(request, food_name):
    fooditem = FoodItems.objects.get(name=food_name)
    
    # Try to get data from database, fall back to static lists
    sizes = SizeChart.objects.all()
    bases = BaseType.objects.all()
    toppings = Toppings.objects.all()
    sauces = Sauce.objects.all()
    
    # Use static options if database is empty
    if not sizes.exists():
        sizes = size_chart
    if not bases.exists():
        bases = base_type
    if not toppings.exists():
        toppings = food_toppings
    if not sauces.exists():
        sauces = sauce_choices
    
    # Check if we're editing an existing cart item
    edit_index = request.GET.get('edit_index')
    is_editing = edit_index is not None
    cart_items = request.session.get('cart', [])
    existing_item = None
    if is_editing:
        try:
            existing_item = cart_items[int(edit_index)]
        except (IndexError, ValueError):
            is_editing = False
    
    if request.method == 'POST':
        # Initialize cart in session if it doesn't exist
        if 'cart' not in request.session:
            request.session['cart'] = []
        
        # Get edit_index from POST if it was submitted via form (for re-submission)
        post_edit_index = request.POST.get('edit_index')
        if post_edit_index and not edit_index:
            edit_index = post_edit_index
            is_editing = True
            try:
                existing_item = cart_items[int(edit_index)]
            except (IndexError, ValueError):
                is_editing = False
        
        # Get selected customization options
        selected_size = request.POST.get('size')
        selected_base = request.POST.get('base')
        selected_toppings = request.POST.getlist('toppings')
        selected_sauce = request.POST.get('sauce')
        
        # Validate that all required fields are selected
        if not all([selected_size, selected_base, selected_sauce]):
            context = {
                'fooditem': fooditem,
                'sizes': sizes,
                'bases': bases,
                'toppings': toppings,
                'sauces': sauces,
                'use_static': not SizeChart.objects.exists(),
                'error': 'Please select size, base, and sauce.',
                'is_editing': is_editing,
                'edit_index': edit_index,
                'existing_item': existing_item,
            }
            return render(request, "customize.html", context)
        
        # Calculate additional price from customizations
        additional_price = Decimal('0')
        customization_details = {}
        
        # Get size price and details
        use_static = not SizeChart.objects.exists()
        if use_static:
            # Find size in static list
            for size in sizes:
                if size[0] == selected_size:
                    customization_details['size'] = size[1]
                    additional_price += Decimal(str(size[2]))
                    break
        else:
            size_obj = SizeChart.objects.get(id=selected_size)
            additional_price += Decimal(str(size_obj.price))
            customization_details['size'] = f"{size_obj.size_type} ({size_obj.size_in_cm} cm)"
        
        # Get base price and details
        if use_static:
            # Find base in static list
            for base in bases:
                if base[0] == selected_base:
                    customization_details['base'] = base[1]
                    additional_price += Decimal(str(base[2]))
                    break
        else:
            base_obj = BaseType.objects.get(id=selected_base)
            additional_price += Decimal(str(base_obj.price))
            customization_details['base'] = base_obj.base_name
        
        # Get toppings price and details
        toppings_list = []
        if selected_toppings:
            if use_static:
                # Find toppings in static list
                for topping_id in selected_toppings:
                    for topping in toppings:
                        if topping[0] == topping_id:
                            toppings_list.append(topping[1])
                            additional_price += Decimal(str(topping[2]))
                            break
            else:
                for topping_id in selected_toppings:
                    topping_obj = Toppings.objects.get(id=topping_id)
                    additional_price += Decimal(str(topping_obj.price))
                    toppings_list.append(topping_obj.name)
        
        if toppings_list:
            customization_details['toppings'] = ', '.join(toppings_list)
        
        # Get sauce price and details
        if use_static:
            # Find sauce in static list
            for sauce in sauces:
                if sauce[0] == selected_sauce:
                    customization_details['sauce'] = sauce[1]
                    additional_price += Decimal(str(sauce[2]))
                    break
        else:
            sauce_obj = Sauce.objects.get(id=selected_sauce)
            additional_price += Decimal(str(sauce_obj.price))
            customization_details['sauce'] = sauce_obj.sauce_name
        
        # Create cart item
        cart_item = {
            'food_id': fooditem.id,
            'food_name': fooditem.name,
            'base_price': str(fooditem.price),
            'additional_price': str(additional_price),
            'total_price': str(Decimal(str(fooditem.price)) + additional_price),
            'food_img': fooditem.food_img.url if fooditem.food_img else None,
            'rating': fooditem.rating,
            'quantity': 1 if not is_editing else existing_item.get('quantity', 1),
            'customization': customization_details,
            'selected_size': selected_size,
            'selected_base': selected_base,
            'selected_toppings': selected_toppings,
            'selected_sauce': selected_sauce,
        }
        
        # Update existing item or add new one
        if is_editing and edit_index is not None:
            try:
                cart_items[int(edit_index)] = cart_item
            except (IndexError, ValueError):
                cart_items.append(cart_item)
        else:
            cart_items.append(cart_item)
        
        request.session['cart'] = cart_items
        request.session.modified = True
        
        return redirect('cart')
    
    form = CustomizeForm()
    
    context = {
        'fooditem': fooditem,
        'sizes': sizes,
        'bases': bases,
        'toppings': toppings,
        'sauces': sauces,
        'form': form,
        'use_static': not SizeChart.objects.exists(),
        'is_editing': is_editing,
        'edit_index': edit_index,
        'existing_item': existing_item,
    }
    return render(request, "customize.html", context)

def cart(request):
    cart_items = request.session.get('cart', [])
    total_price = Decimal('0')
    
    # Calculate total price - for each item, use the stored total_price which now includes quantity
    for item in cart_items:
        total_price += Decimal(str(item.get('total_price', '0')))
    
    context = {
        'cart_items': cart_items,
        'total_price': total_price,
    }
    return render(request, "cart.html", context)

def remove_from_cart(request, index):
    if request.method == 'POST':
        cart_items = request.session.get('cart', [])
        
        # Validate index
        if 0 <= int(index) < len(cart_items):
            cart_items.pop(int(index))
            request.session['cart'] = cart_items
            request.session.modified = True
    
    return redirect('cart')

def update_quantity(request, index):
    if request.method == 'POST':
        cart_items = request.session.get('cart', [])
        action = request.POST.get('action')
        
        # Validate index
        if 0 <= int(index) < len(cart_items):
            # Ensure quantity field exists (for items added before this feature)
            if 'quantity' not in cart_items[int(index)]:
                cart_items[int(index)]['quantity'] = 1
            
            if action == 'increment':
                cart_items[int(index)]['quantity'] += 1
            elif action == 'decrement':
                if cart_items[int(index)]['quantity'] > 1:
                    cart_items[int(index)]['quantity'] -= 1
            
            # Recalculate total_price for this item based on updated quantity
            base_price = Decimal(str(cart_items[int(index)]['base_price']))
            additional_price = Decimal(str(cart_items[int(index)]['additional_price']))
            item_unit_price = base_price + additional_price
            cart_items[int(index)]['total_price'] = str(item_unit_price * cart_items[int(index)]['quantity'])
            
            request.session['cart'] = cart_items
            request.session.modified = True
    
    return redirect('cart')


def create_order(request):
    if request.method == 'POST':
        cart_items = request.session.get('cart', [])
        
        # Calculate total amount
        total_amount = Decimal('0')
        for item in cart_items:
            total_amount += Decimal(str(item.get('total_price', '0')))
        
        # Create order with cart items
        order = order_details.objects.create(
            items=cart_items,
            total_amount=total_amount
        )
        
        # Clear the cart
        request.session['cart'] = []
        request.session.modified = True
        
        # Redirect to order details page
        return redirect('order_details', order_id=order.order_id)
    
    return redirect('cart')


def order_details_view(request, order_id):
    try:
        order = order_details.objects.get(order_id=order_id)
    except order_details.DoesNotExist:
        raise Http404("Order not found.")
    
    context = {
        'order': order,
        'items': order.items,
    }
    return render(request, 'order.html', context)
