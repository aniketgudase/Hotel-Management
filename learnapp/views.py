from django.shortcuts import render, redirect
from foods.models import FoodItems
from learnapp.utils import send_email_view
from learnapp.forms import UserForm, UserProfileForm, UserUpdateForm, UserProfileUpdateForm
from learnapp.models import UserDetails
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from foods.forms import AddFoodForm
from decimal import Decimal

def registration(request):
    registered = False
    if request.method == "POST":
        form1 = UserForm(request.POST)
        form2 = UserProfileForm(request.POST, request.FILES)

        if form1.is_valid() and form2.is_valid():
            user = form1.save()
            user.set_password(user.password)
            user.save()
            # print(form1.cleaned_data['username'])
            # print(form2.cleaned_data['address'])
            profile = form2.save(commit=False)
            profile.user = user # connecting two models to save the final data
            profile.save()  
            registered = True

    else:
        form1 = UserForm()
        form2 = UserProfileForm()

    context = {
        'form1': form1,
        'form2': form2,
        'registered': registered
    }

    return render(request, "registeration.html", context)

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(username=username,password=password)
        if user:
            if user.is_active:
                login(request,user)
                return redirect("home")
            else:
                return HttpResponse("User is not activate")
        else:
            return HttpResponse("Please check your Credentials")
    return render(request, "login.html")

@login_required(login_url='login')
def home(request):
    allfoods = FoodItems.objects.all()
    return render(request,"home.html", {'allfoods': allfoods})

@login_required(login_url='login')
def user_logout(request):
    logout(request)
    return redirect('login')

@login_required(login_url='login')
def profile(request):
    return render(request,'profile.html')

@login_required(login_url='login')
def userupdate(request):
    # Get or create UserDetails for the user
    try:
        user_details = request.user.userdetails
    except UserDetails.DoesNotExist:
        user_details = UserDetails.objects.create(
            user=request.user,
            phone=0,
            address='',
            street='',
            city='',
            zipcode=0
        )
    
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, instance=request.user)
        form1 = UserProfileUpdateForm(request.POST, request.FILES, instance=user_details)
        if form.is_valid() and form1.is_valid():
            user = form.save()
            user.save()
            profile = form1.save(commit=False)
            profile.user = user
            profile.save()
            return redirect('profile')
    else:
        form = UserUpdateForm(instance=request.user)
        form1 = UserProfileUpdateForm(instance=user_details)
    context = {'form': form, 'form1': form1}

    return render(request,'update.html', context)

@login_required(login_url='login')
def AllFoods(request):
    allfoods = FoodItems.objects.all()
    return render(request, "allfoods.html", {'allfoods': allfoods})

@login_required(login_url='login')
def AddNewFood(request):
    try:
        user_details = request.user.userdetails
        if user_details.user_type != 'vendor':
            return HttpResponse("Access Denied: Only vendors can add food items.")
    except UserDetails.DoesNotExist:
        return HttpResponse("Access Denied: User profile not found.")
    
    if request.method == 'POST':
        form = AddFoodForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('AllFoods')
    else:
        form = AddFoodForm()
    return render(request, "addnewfood.html", {"form": form})

@login_required(login_url='login')
def customize(request):
    return render(request, "customize.html")

@login_required(login_url='login')
def cart(request):
    cart_items = request.session.get('cart', [])
    total_price = sum(Decimal(item['total_price']) for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total_price': total_price,
    }
    return render(request, "cart.html", context)

@login_required(login_url='login')
def remove_from_cart(request, index):
    if request.method == 'POST':
        cart_items = request.session.get('cart', [])
        
        # Validate index
        if 0 <= int(index) < len(cart_items):
            cart_items.pop(int(index))
            request.session['cart'] = cart_items
            request.session.modified = True
    
    return redirect('cart')

def index(request):
    form = UserForm()
    if request.method == "POST":
        form = UserForm(request.POST)
        if form.is_valid():
            print("success")
            email = form.cleaned_data['email']
            print
            response = send_email_view(email)
            print('Email Sent')
            return response

    return render(request, "index.html", {'form': form})