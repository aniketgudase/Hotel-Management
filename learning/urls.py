"""
URL configuration for learning project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from learnapp import views
from foods import views 
from django.conf.urls.static import static
urlpatterns = [
    path('', include('learnapp.urls')),
    path('admin/', admin.site.urls),
    path('cart/',views.cart, name='cart'),
    path('cart/remove/<int:index>/',views.remove_from_cart, name='remove_from_cart'),
    path('cart/update-quantity/<int:index>/',views.update_quantity, name='update_quantity'),
    path('cart/create-order/', views.create_order, name='create_order'),
    path('order/<str:order_id>/', views.order_details_view, name='order_details'),
    path('<str:food_name>/',views.Food_details),
    path('<str:food_name>/customize/',views.customize, name='customize'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
