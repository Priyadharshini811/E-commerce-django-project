from django.http import JsonResponse 
from django.shortcuts import render, redirect
from shop.form import CustomUserForm
from . models import *
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
import json

# Create your views here.
def home(request):
    return render(request,"shop/index.html")

def cart_page(request):
    if request.user.is_authenticated:
        cart=Cart.objects.filter(user=request.user)
        return render(request,"shop/cart.html",{"cart":cart})
        pass
    else:
        return redirect("/")
    
def remove_cart(request,cid):
    cartitem=Cart.objects.get(id=cid)
    cartitem.delete()
    return redirect("/cart")

def fav_page(request):
    if request.headers.get('X-requested-With ')=='XMLHttpRequest':
        if request.user.is_authenticated:
            data=json.load(request)
            product_id=data['pid']
            product_status=Product.objects.get(id=product_id)
            if product_status:
                if Favourite.objects.filter(user=request.user_id,product_id=product_id):
                    return JsonResponse({"status": "Product Already in Favourite"}, status=200)
                else:
                    Favourite.objects.create(user=request.user, product_id= product_id)
                    return JsonResponse({"status": "Product Added to Favourite"}, status=200)
        else:
            return JsonResponse({"status": "Login to Add Favourite"}, status=200)
    else:
        return JsonResponse({"status": "Invalid Access"}, status=200)
    
def favviewpage(request):
    if request.user.is_authenticated:
            fav=Favourite.objects.filter(user=request.user)
            return render(request,"shop/fav.html",{"fav":fav})
    else:
        return redirect("/")




def add_to_cart(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':

        if request.user.is_authenticated:
            data = json.loads(request.body)
            product_qty = int(data.get('product_qty'))
            product_id = int(data.get('pid'))

            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                return JsonResponse({'status': 'Product not found'})

            if Cart.objects.filter(user=request.user, product=product).exists():
                return JsonResponse({'status': 'Product already in cart'})

            if product.quantity >= product_qty:
                Cart.objects.create(
                    user=request.user,
                    product=product,
                    product_qty=product_qty
                )
                return JsonResponse({'status': 'Product added to cart'})
            else:
                return JsonResponse({'status': 'Insufficient stock'})

        return JsonResponse({'status': 'Login to add cart'})

    return JsonResponse({'status': 'Invalid Access'})

def favourite_list(request):
    favourites = Favourite.objects.filter(user=request.user)
    return render(request, 'shop/favourite_list.html', {'favourites': favourites})



def logout_page(request):
    if request.user.is_authenticated:
        logout(request)
        messages.error(request,"Logged out Successfully")
    return redirect("/")
        

def login_page(request):
    if request.method=='POST':
        name=request.POST.get('username')
        pwd=request.POST.get('password')
        user=authenticate(request,username=name,password=pwd)
        if user is not None:
            login(request,user)
            messages.error(request,"Logged in Successfully")
            return redirect("/")
        else:
            messages.error(request,"Invalid User Name or password")
    return render(request,"shop/login.html")

def register(request):
    form=CustomUserForm()
    if request.method=='POST':
        form=CustomUserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,"Registration success you can Login Now.")
            return redirect('/login')
    return render(request,"shop/register.html",{"form":form})

def Collections(request):
    catagory=Category.objects.filter(status=0)
    return render(request,"shop/collections.html",{"catagory":catagory})

def Collectionsview(request,name):
    if(Category.objects.filter(name=name,status=0)):
        products = Product.objects.filter(Category__name=name)
        return render(request,"shop/products/intex.html",{"products":products,"category_name":name})
    else:
        messages.WARNING(request,"No Such Catagory Found")
        return redirect('collections')

def product_details(request, cname, pname):
    if Category.objects.filter(name=cname, status=0).exists():

        if Product.objects.filter(name=pname, status=0).exists():
            product = Product.objects.filter(name=pname, status=0).first()
            return render(request,
                          "shop/products/product_details.html",
                          {"product": product}
                        )


        else:
            messages.error(request, "No Such Product Found")
            return redirect('collections')

    else:
        messages.error(request, "No Such Category Found")
        return redirect('collections')
    
