from django.shortcuts import render,redirect,get_object_or_404
from ShopApp.models import Product
from .models import Cart
from django.contrib import messages

# Create your views here.

def addCart(req,id):
        product=get_object_or_404(Product,id=id)
        user_id=None
        
        try:
            user_id=req.session['user']
        except:
            return redirect('user:login')
   
        try:
            cartitem=Cart.objects.get(product=product,user_id=user_id)
            if cartitem.quantity<cartitem.product.stock:
                cartitem.quantity +=1
                cartitem.save()
                
            return redirect('cart:display')
                
        except:
            cartitem=Cart(product=product,user_id=user_id,quantity=1)
            cartitem.save()
            return redirect('cart:display')
  
def display(req):
    try:
        user_id = req.session['user']
        # Retrieve all Cart items associated with the user
        cart_items = Cart.objects.filter(user_id=user_id)
        # Calculate total amount
        total_amount = sum(item.product.price * item.quantity for item in cart_items)
        return render(req, 'cart.html', {"data": cart_items, "total_amount": total_amount})

    except KeyError:
        # If user is not logged in, redirect to login page
        return redirect('user:login')
        
    

# def display(req):
#    try:
#         user_id=req.session['user']

#         data=Cart.objects.all().filter(user_id=user_id)
#         return render(req,'cart.html',{"data":data})
     
#    except:
#             return redirect('user:login')
       

def Remove(req,id):
    if 'user' not in req.session:
        return redirect('user:login')
    product=get_object_or_404(Product,id=id)
    user_id=req.session["user"]
    cartitem=Cart.objects.filter(product=product,user_id=user_id).first()
    if cartitem and cartitem.quantity>1:
        cartitem.quantity -=1
        cartitem.save()
    return redirect('cart:display')

def Delete(req,id):
     if 'user' not in req.session:
         return redirect('user:login')
     user_id=req.session["user"]
     product=get_object_or_404(Product,id=id)
     Cart.objects.filter(product=product,user_id=user_id).delete()
     return redirect('cart:display')
 
def Buy(req):
    if 'user' not in req.session:
        return redirect('user:login')
    user_id = req.session['user']
    cart_items = Cart.objects.filter(user_id=user_id)

    for cart_item in cart_items:
        product = cart_item.product
        quantity_to_purchase = cart_item.quantity

        if product.stock >= quantity_to_purchase:
            product.stock -= quantity_to_purchase
            product.save()
        else:
            cart_item.delete()
            
            # Show an alert box indicating insufficient stock
            messages.warning(req, f"Insufficient stock for {product.name}. Item removed from the cart.")

            return redirect('cart:display')
    cart_items.delete()
    return redirect('/')
