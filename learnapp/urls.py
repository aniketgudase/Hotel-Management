from django.urls import path
from learnapp import views
urlpatterns = [
    path('',views.registration,name='register'),
    path('login',views.user_login,name='login'),
    path('home',views.home,name='home'),
    path('profile',views.profile,name='profile'),
    path('logout',views.user_logout,name='logout'),
    path('update',views.userupdate,name='update'),
    path('allfoods',views.AllFoods,name='AllFoods'),
    path('addnewfood',views.AddNewFood,name='addnewfood'),
    path('customize',views.customize,name='customize'),
    path('cart/',views.cart, name='cart'),
    path('cart/remove/<int:index>/',views.remove_from_cart, name='remove_from_cart'),
]