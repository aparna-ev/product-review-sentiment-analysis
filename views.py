import random

from django.contrib import auth, messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.core.files.storage import FileSystemStorage
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.models import User,Group


# Create your views here.
from pip._vendor.requests import Response

from myapp.models import *
from .web_scrapping_sample import amn_single_prdct


def logout(request):
    auth.logout(request)
    return render(request,"logindex.html")



def login_get(request):
    return render(request,"logindex.html")



def login_post(request):
    username=request.POST['textfield']
    password=request.POST['textfield2']
    u = authenticate(request, username=username, password=password)
    if u is not None:
        if u.groups.filter(name='Admin').exists():
            login(request, u)
            return redirect('/admin_home')
        elif u.groups.filter(name='Shop').exists():
            login(request, u)
            return redirect('/shophome')

        elif u.groups.filter(name='Expert').exists():
            login(request, u)
            return redirect('/experthome')

        else:
            messages.warning(request, "Invalid user group.")
            return redirect('/loginpost/')

    else:
        messages.warning(request, 'Invalid username or password.')
        return redirect('/loginpost/')



@login_required(login_url="/")
def admin_addshop(request):
    return render(request,"ADMIN/ADDSHOP.html")

@login_required(login_url="/")
def add_shop_post(request):
    name=request.POST['name']
    place=request.POST['place']
    post=request.POST['post']
    pin=request.POST['pin']
    email = request.POST['email']
    phone = request.POST['phone']
    username = request.POST['username']
    password = request.POST['password']

    ob1=User.objects.create_user(username=username,password=password,email=email,first_name=password)
    ob1.save()
    ob1.groups.add(Group.objects.get(name="Shop"))

    ob=Shoptable()
    ob.name=name
    ob.place=place
    ob.post=post
    ob.pin=pin
    ob.phone=phone
    ob.email=email
    ob.LOGINID=ob1
    ob.save()
    return redirect('/admin_manage_shop')


@login_required(login_url="/")
def admin_home(request):
    res=Feedbacktable.objects.all()
    return render(request,"ADMIN/index.html",{"val":res})




@login_required(login_url="/")
def admin_manage_shop(request):
    ob=Shoptable.objects.all()
    return render(request,"ADMIN/MANAGE SHOP.html",{'ob':ob})

@login_required(login_url="/")
def admin_edit_shop(request,id):
    request.session['sid']=id
    # ob = Shoptable.objects.get(id=id)
    return redirect('/admin_edit_shopnew')


@login_required(login_url="/")
def admin_edit_shopnew(request):
    ob = Shoptable.objects.get(id=request.session['sid'])
    return render(request,"ADMIN/edit_shop.html",{'ob':ob})

@login_required(login_url="/")
def edit_shop(request):
    name=request.POST['textfield2']
    place=request.POST['textfield5']
    post=request.POST['textfield6']
    pin=request.POST['textfield4']
    email = request.POST['textfield8']
    phone = request.POST['textfield7']

    ob=Shoptable.objects.get(id=request.session['sid'])
    ob.name=name
    ob.place=place
    ob.post=post
    ob.pin=pin
    ob.phone=phone
    ob.email=email
    ob.save()
    return redirect('/admin_manage_shop')

@login_required(login_url="/")
def admin_delete_shop(request,lid):
    ob=Shoptable.objects.get(LOGINID=lid)
    ob2=User.objects.get(id=lid)
    ob.delete()
    ob2.delete()
    return redirect('/admin_manage_shop')






@login_required(login_url="/")
def admin_feedback(request):
    ob=Feedbacktable.objects.all()
    return render(request,"ADMIN/FEEDBACK.html",{"val":ob})


@login_required(login_url="/")
def admin_view_complaint(request):
    ob=Complainttable.objects.all().order_by('-id')
    return render(request,"ADMIN/VIEW COMPLAINT.html",{"val": ob})




@login_required(login_url="/")
def send_reply(request,cid):
    request.session['ccid']=cid

    return redirect('/send_replynew')
@login_required(login_url="/")
def send_replynew(request):
    com = Complainttable.objects.get(id=request.session['ccid'])
    return render(request,"ADMIN/SEND REPLY.html",{'com':com})



@login_required(login_url="/")
def send_reply_post(request):
    id = request.POST['id']
    reply=request.POST['textfield2']
    ob=Complainttable.objects.get(id=id)
    ob.reply=reply
    ob.save()
    return redirect('/admin_view_complaint')



@login_required(login_url="/")
def block_unblock(request):
    ob=Usertable.objects.all()
    return render(request,"ADMIN/block and un block.html",{"val":ob})


@login_required(login_url="/")
def block_user(request,id):
    ob=Usertable.objects.get(LOGINID=id)
    ob.status="block"
    ob.save()
    return redirect('/block_unblock')



@login_required(login_url="/")
def unblock_shop(request,id):
    ob=Usertable.objects.get(LOGINID=id)
    ob.status='unblock'
    ob.save()
    return redirect('/block_unblock')


@login_required(login_url="/")
def shop_shop_login(request):
    ob = Productable.objects.filter(shopID__LOGINID__id=request.user.id)

    return render(request,"SHOP/shome.html",{'pdt':ob})




def shophome(request):
    s=Shoptable.objects.get(LOGINID=request.user.id)
    return render(request,'SHOP/newshopindex.html',{'data':s})


@login_required(login_url="/")
def shop_expert_add_new(request):
    return render(request,"SHOP/EXPERT ADD NEW.html")

@login_required(login_url="/")
def shop_expert_add_new_code(request):
    firstname = request.POST['textfield']
    lastname = request.POST['textfield2']
    gender = request.POST['radiobutton']
    pin = request.POST['textfield4']
    PLACE= request.POST['textfield5']
    POST= request.POST['textfield6']
    PHONE= request.POST['textfield7']
    EMAIL = request.POST['textfield8']
    USERNAME = request.POST['textfield9']
    PASSWORD = request.POST['textfield10']
    image = request.FILES['file']
    ob1 = User.objects.create_user(username=USERNAME, password=PASSWORD, email=EMAIL, first_name=PASSWORD)
    ob1.save()
    ob1.groups.add(Group.objects.get(name="Expert"))

    ob = Experttable()
    ob.LOGINID = ob1
    ob.firstname = firstname
    ob.lastname = lastname
    ob.gender = gender
    ob.pin = pin
    ob.place = PLACE
    ob.post = POST
    ob.phone = PHONE
    ob.email = EMAIL
    ob.photo = image
    ob.shopID=Shoptable.objects.get(LOGINID_id=request.user.id)
    ob.save()
    return redirect('/shop_manage_expert')


@login_required(login_url="/")
def shop_manage_expert_edit(request, id):
    request.session['sid'] = id
    ob = Experttable.objects.get(id=id)
    return render(request, "SHOP/shop_edit_expert.html", {'val': ob})

@login_required(login_url="/")
def shop_manage_expert_edit_post(request):
    try:
        firstname=request.POST['textfield']
        lastname=request.POST['textfield2']
        place=request.POST['textfield5']
        post=request.POST['textfield6']
        pin=request.POST['textfield4']
        email = request.POST['textfield8']
        phone = request.POST['textfield7']
        image = request.FILES['file']

        ob=Experttable.objects.get(id=request.session['sid'])
        ob.firstname=firstname
        ob.lastname=lastname
        ob.place=place
        ob.post=post
        ob.pin=pin
        ob.phone=phone
        ob.email=email
        ob.photo = image
        ob.save()
        return redirect('/shop_manage_expert')

    except:
        firstname = request.POST['textfield']
        lastname = request.POST['textfield2']
        place = request.POST['textfield5']
        post = request.POST['textfield6']
        pin = request.POST['textfield4']
        email = request.POST['textfield8']
        phone = request.POST['textfield7']
        ob = Experttable.objects.get(id=request.session['sid'])
        ob.firstname = firstname
        ob.lastname = lastname
        ob.place = place
        ob.post = post
        ob.pin = pin
        ob.phone = phone
        ob.email = email
        ob.save()
        return redirect('/shop_manage_expert')


@login_required(login_url="/")
def shop_manage_expert_delete(request,lid):
    ob=Experttable.objects.get(LOGINID=lid)
    ob.delete()
    ob2=User.objects.get(id=lid)
    ob2.delete()
    return redirect('/shop_manage_expert')



def shop_manage_expert_search(request):
    name=request.POST['textfield']
    ob=Experttable.objects.filter(shopID__LOGINID__id=request.session['lid'],firstname__icontains=name)
    return render(request,"SHOP/MANAGE EXPERT.html",{"val":ob})



@login_required(login_url="/")
def shop_add_product(request):
    return render(request,"SHOP/ADD PRODUCT.html")


# @login_required(login_url="/")
# def shop_add_product_post(request):
#     name=request.POST['textfield2']
#     price=request.POST['textfield4']
#     brand=request.POST['textfieldb']
#     model = request.POST['textfield5']
#     stock = request.POST['textfield6']
#     rec = request.POST['rec']
#     image = request.FILES['file']
#     pro_link = request.POST['pro_link']
#     description = request.POST['textfield8']
#     ob=Productable()
#     ob.name=name
#     ob.price=price
#     ob.brand=brand
#     ob.recomend=rec
#     ob.model=model
#     ob.pro_link=pro_link
#     ob.stock=stock
#     ob.status="pending"
#     ob.image = image
#     ob.description = description
#     ob.shopID=Shoptable.objects.get(LOGINID=request.user.id)
#     ob.save()
#     return  redirect('/shop_manage_product')
#

@login_required(login_url="/")
def shop_manage_product(request):
    ob=Productable.objects.filter(shopID__LOGINID__id=request.user.id)
    return render(request,"SHOP/MANAGE PRODUCT.html",{"val":ob})


@login_required(login_url="/")
def shop_manage_product_seaarch(request):
    name=request.POST['textfield']
    ob=Productable.objects.filter(shopID__LOGINID__id=request.user.id,name__contains=name)
    return render(request,"SHOP/MANAGE PRODUCT.html",{"val":ob})



@login_required(login_url="/")
def shop_manage_product_edit(request, id):
    request.session['sid'] = id
    ob = Productable.objects.get(id=id)
    return redirect('/shop_manage_product_editnew')

@login_required(login_url="/")
def shop_manage_product_editnew(request):
    ob = Productable.objects.get(id=request.session['sid'])
    return render(request, "SHOP/edit product.html", {'ob': ob})

@login_required(login_url="/")
def shop_manage_product_edit_post(request):
    try:
        name = request.POST['textfield2']
        price = request.POST['textfield4']
        brand = request.POST['textfieldb']
        model = request.POST['textfield5']
        stock = request.POST['textfield6']
        image = request.FILES['file']
        description = request.POST['textfield8']
        ob = Productable.objects.get(id=request.session['sid'])
        ob.name = name
        ob.price = price
        ob.brand = brand
        ob.model = model
        ob.stock = stock
        ob.status = "pending"
        ob.image = image
        ob.description = description
        ob.save()
        return redirect('/shop_manage_product')

    except:
        name = request.POST['textfield2']
        price = request.POST['textfield4']
        brand = request.POST['textfieldb']
        model = request.POST['textfield5']
        stock = request.POST['textfield6']

        description = request.POST['textfield8']
        ob = Productable.objects.get(id=request.session['sid'])
        ob.name = name
        ob.price = price
        ob.brand = brand
        ob.model = model
        ob.stock = stock
        ob.status = "pending"
        ob.description = description
        ob.save()
        return redirect('/shop_manage_product')

@login_required(login_url="/")
def shop_manage_product_delete(request,id):
    ob=Productable.objects.get(id=id)
    ob.delete()
    return redirect('/shop_manage_product')


@login_required(login_url="/")
def shop_update_stock(request):
    return render(request,"SHOP/UPDATE STOCK.html")

@login_required(login_url="/")
def shop_verify_order_request(request):
    a=Orderdetails.objects.filter(PRODUCTID__shopID__LOGINID=request.user.id)
    return render(request,"SHOP/VERIFY ORDER REQUEST.html",{'data':a})







@login_required(login_url="/")
def shop_verify_order_request_approve(request, id):
    # Update the status of the Orderdetails
    c=Ordertable.objects.get(id=id)
    c.status='approved'
    c.save()

    Orderdetails.objects.get(ORDERID_id=c)

    # Update the status of the corresponding Ordertable
    return redirect('/shop_verify_order_request')



@login_required(login_url="/")
def shop_verify_order_request_reject(request, id):
    # Update the status of the Orderdetails
    c=Ordertable.objects.get(id=id)
    c.status='rejected'
    c.save()

    Orderdetails.objects.get(ORDERID_id=c)

    # Update the status of the corresponding Ordertable
    return redirect('/shop_verify_order_request')




@login_required(login_url="/")
def shop_verify_request2(request):
    return render(request,"SHOP/VERIFY ORDER REQUEST2.html")

@login_required(login_url="/")
def shop_view_feedback_rate(request):
    v=Shop_Feedbacktable.objects.filter(PRODUCT__shopID__LOGINID=request.user.id)
    return render(request,"SHOP/VIEW FEEDBACK AND RATE.html",{'data':v})

@login_required(login_url="/")
def shop_view_more_of_assign(request):
    return render(request,"SHOP/VIEW MORE OF ASSIGN.html")

@login_required(login_url="/")
def expert_assigned_work_update(request,id):
    request.session['workid'] = id
    return render(request, "EXPERT/ASSIGNED WORK UPDATE.html")

@login_required(login_url="/")
def expert_update_work_status(request):
    status = request.POST['textfield']
    a = Assignworktable.objects.get(id=request.session['workid'])
    a.status = status
    a.save()

    return redirect('/expert_assigned_work_view')




@login_required(login_url="/")
def expert_assigned_work_view(request):
    ob=Assignworktable.objects.filter(EXPERTID__LOGINID=request.user.id)
    return render(request,"EXPERT/ASSIGNED WORK VIEW.html",{"data":ob})



@login_required(login_url="/")
def expert_assigned_work(request):
    return render(request,"EXPERT/assigned work.html")

@login_required(login_url="/")
def expert_expert_home(request):
    return render(request,"EXPERT/expartindex.html")





@login_required(login_url="/")
def chatwithuser(request):
    ob = Usertable.objects.all()
    return render(request,"Expert/fur_chat.html",{'val':ob})



@login_required(login_url="/")
def chatview(request):
    ob = Usertable.objects.all()
    d=[]
    for i in ob:
        r={"name":i.firstname+i.lastname,'photo':i.photo.url,'email':i.email,'loginid':i.LOGINID.id}
        d.append(r)
    return JsonResponse(d, safe=False)



from datetime import datetime
@login_required(login_url="/")
def coun_insert_chat(request,msg,id):
    ob=chattable()
    ob.fromid=User.objects.get(id=request.user.id)
    ob.toid=User.objects.get(id=id)
    ob.message=msg
    ob.date=datetime.now().strftime("%Y-%m-%d")
    ob.time=datetime.now()
    ob.save()

    return JsonResponse({"task":"ok"})
    # refresh messages chatlist


@login_required(login_url="/")
def coun_msg(request,id):

    ob1=chattable.objects.filter(fromid__id=id,toid__id=request.user.id)
    ob2=chattable.objects.filter(fromid__id=request.user.id,toid__id=id)
    combined_chat = ob1.union(ob2)
    combined_chat=combined_chat.order_by('id')
    res=[]
    for i in combined_chat:
        res.append({"from_id":i.fromid.id,"msg":i.message,"date":i.date,"chat_id":i.id})

    obu=Usertable.objects.get(LOGINID__id=id)


    return JsonResponse({"data":res,"name":obu.firstname+obu.lastname,"photo":obu.photo.url,"user_lid":obu.LOGINID.id})

@login_required(login_url="/")
def assigned_view_work(request):
    a=Assignworktable.objects.filter(EXPERTID__shopID__LOGINID_id=request.user.id).order_by('-id')
    return render(request,'SHOP/view assign.html',{'data':a})



@login_required(login_url='/')
def changepassword(request):
    if request.method == "POST":
        oldpasspwrd= request.POST["cpassword"]
        newpassword= request.POST["npassword"]
        print(request.user)
        f=check_password(oldpasspwrd,request.user.password)
        if f:
            user=request.user
            user.set_password(newpassword)
            user.save()

            #update_session_auth_hash(request,user)
            messages.success(request, 'Password changed successfully')
            return redirect('/')
        else:
            messages.success(request, 'Please try again')
            return redirect('/changepassword')


    return render(request,"ADMIN/change password.html")






def flutter_login(request):
        print(request.POST)
        un = request.POST['username']
        pwd = request.POST['password']
        u = authenticate(request, username=un, password=pwd)
        if u is not None:
            if u.groups.filter(name='User').exists():
                print(u.id,"popo")
                ob=Usertable.objects.get(LOGINID__id=u.id)
                if ob.status=='unblock':
                    login(request, u)
                    return JsonResponse({'status': 'ok', 'lid': request.user.id, 'type': 'User'})

                else:
                    print("oooooooooooooooo")
                    return JsonResponse({'status': 'no'})

            else:
                return JsonResponse({'status':'no'})

        else:
            return JsonResponse({'status': 'no'})

def view_shop(request,):
    a=Shoptable.objects.all()
    l=[]
    for i in a:
        l.append({'id':i.id,'name':i.name,"place":i.place,"email":i.email})
    return JsonResponse({'status':'ok','data':l})

def view_expert(request):
    a=Experttable.objects.all()
    l=[]
    for i in a:
        photo=request.build_absolute_uri(i.photo.url)if i.photo else""
        l.append({
            'id':i.LOGINID.id,
            'shop_name': i.shopID.name,
            'firstname':i.firstname,
            'lastname':i.lastname,
            "gender":i.gender,
            "place":i.place,
            "post": i.post,
            "pin": i.pin,
            "photo": photo,
            "phone": i.phone,
            "email": i.email,
        })
    return JsonResponse({'status':'ok','data':l})



def view_product(request,):
    a=Productable.objects.all()
    l=[]
    for i in a:
        l.append({'name':i.name,'price':i.price,"brand":i.brand,"model":i.model,"image":i.image,"description":i.description})
    return JsonResponse({'status':'ok','data':l})


def view_registration(request,):
    a=Usertable.objects.all()
    l=[]
    for i in a:
        l.append({'LOGINID':i.LOGINID,'firstname':i.firstname,"lastname":i.lastname,"gender":i.gender,"placename":i.placename,"post":i.post,"photo":i.photo,"phone":i.phone,"email":i.email})
    return JsonResponse({'status':'ok','data':l})


def view_feedback(request,):
    a=Feedbacktable.objects.all()
    l=[]
    for i in a:
        l.append({'USERID':i.USERID.firstname +i.USERID.lastname ,'rating':i.rating,"feedback":i.feedback,"date":i.date})
    return JsonResponse({'status':'ok','data':l})





def send_feedback(request):
    comp = request.POST['feedback']
    lid = request.POST['lid']
    rating = request.POST['rating']
    lob = Feedbacktable()
    lob.USERID = Usertable.objects.get(LOGINID__id=lid)
    lob.feedback = comp
    lob.rating = rating
    lob.date = datetime.now().today()
    lob.save()
    return JsonResponse({'task': 'ok'})








def upload_image(request):
    image = request.POST['image']
    detail = request.POST['detail']
    lid = request.POST['lid']
    lob = Imagetable()
    lob.USERID = Usertable.objects.get(LOGINID__id=lid)
    lob.image = image
    lob.detail = detail
    lob.save()
    return JsonResponse({'task': 'ok'})





def user_registration(request):
    firstname=request.POST['first_name']
    lastname=request.POST['last_name']
    email=request.POST['email']
    gender=request.POST['gender']
    place=request.POST['place']
    post=request.POST['post']
    phone=request.POST['phone']
    username=request.POST['username']
    password=request.POST['password']
    image = request.FILES['file']
    if User.objects.filter(username=username).exists():
        return JsonResponse({'status': 'not ok','message':'Username Already Exists..!!'})

    ob1 = User.objects.create_user(username=username, password=password, email=email, first_name=password)
    ob1.save()
    ob1.groups.add(Group.objects.get(name="User"))

    b=Usertable()
    b.LOGINID=ob1
    b.firstname=firstname
    b.lastname=lastname
    b.email=email
    b.gender=gender
    b.placename=place
    b.post=post
    b.photo=image
    b.phone=phone
    b.email=email
    b.status='unblock'
    b.save()
    return JsonResponse({'status':'ok'})


def viewprofile(request):
    lid=request.POST['lid']
    user = Usertable.objects.get(LOGINID=lid)
    profile = {
        'id':user.id,
        'firstname':user.firstname,
        'lastname':user.lastname,
        'gender':user.gender,
        'placename':user.placename,
        'post':user.post,
        'photo':user.photo.url[1:],
        'phone':user.phone,
        'email':user.email
    }
    return JsonResponse({'status':'ok','profile':[profile]})

def user_edit_profile(request):
    id = request.POST['id']
    firstname = request.POST['firstname']
    lastname = request.POST['lastname']
    email = request.POST['email']
    phone = request.POST['phone']
    placename = request.POST['placename']
    post = request.POST['post']

    user = Usertable.objects.get(LOGINID=id)

    if 'photo' in request.FILES:
        photo = request.FILES['photo']
        user.photo = photo
        user.save()

    user.firstname = firstname
    user.lastname = lastname
    user.email = email
    user.phone = phone
    user.placename = placename
    user.post = post
    user.save()
    return JsonResponse({'status':'ok'})

def view_shops(request):
    Shops = Shoptable.objects.all()
    shops = []
    for i in Shops:
        shops.append({
            'id':i.id,
            'name':i.name,
            'place':i.place,
            'post':i.post,
            'pin':i.pin,
            'phone':i.phone,
            'email':i.email,
        })
    return JsonResponse({'status':'ok','shops':shops})


def view_shop_product(request):
    shop_id = request.POST['shop_id']
    product = Productable.objects.filter(shopID=shop_id)
    products = []
    for i in product:
        products.append({
            'id':i.id,
            'name':i.name,
            'price':i.price,
            'brand':i.brand,
            'model':i.model,
            'stock':i.stock,
            'status':i.status,
            'image':i.image.url[1:],
            'description':i.description,
        })
    return JsonResponse({'status':'ok','products':products})


def viewmycart(request):
    shop_id = request.POST['lid']
    print(request.POST, "kkkkkkkkkkkkkkk")
    product = Orderdetails.objects.filter(ORDERID__USERID__LOGINID__id=shop_id,status='cart')
    print(product[0].ORDERID,"kkkkkkkkkkkkkkk")
    oid=product[0].ORDERID.id
    total=product[0].ORDERID.total

    products = []
    for i in product:
        products.append({
            'id':i.id,
            'name':i.PRODUCTID.name,
            'brand':i.PRODUCTID.brand,
            'model':i.PRODUCTID.model,
            'quantity':i.quantity,
            'status':i.status,
            'image':i.PRODUCTID.image.url[1:],
            'price':i.price,
        })
    return JsonResponse({'status':'ok','products':products,"oid":oid
                            ,"amt":total})




def ViewMyComplaints(request):
    user = request.POST['id']
    us = Usertable.objects.get(LOGINID=user)
    complaint = Complainttable.objects.filter(USERID=us)
    complaints = []
    for i in complaint:
        complaints.append({
            'id':str(i.id),
            'complaint':str(i.complaint),
            'reply':str(i.reply),
            'date':str(i.date),
        })
    return JsonResponse({'status':'ok','complaints':complaints})

def DeleteMyComplaint(request):
    complaint_id = request.POST['complaint_id']
    complaints = Complainttable.objects.get(id=complaint_id)
    complaints.delete()
    return JsonResponse({'status':'ok'})


from datetime import datetime
def SendAppComplaint(request):
    id = request.POST['id']
    user = Usertable.objects.get(LOGINID=id)
    complaint = request.POST['complaint']
    com = Complainttable()
    com.USERID = user
    com.complaint = complaint
    com.reply = 'pending'
    com.date = datetime.now()
    com.save()
    return JsonResponse({'status':'ok'})

#-----------------------------------------------------------------------------------------------------------



from django.utils import timezone
from django.http import JsonResponse

def User_sendchat(request):
    FROM_id = request.POST['from_id']
    TOID_id = request.POST['to_id']
    msg = request.POST['message']

    c = chattable()
    c.fromid_id = FROM_id
    c.toid_id = TOID_id
    c.message = msg
    c.time=datetime.now().strftime('%H:%M')
    c.date = timezone.now()  # ✅ timezone-aware UTC
    c.save()
    return JsonResponse({'status': "ok"})


def User_viewchat(request):
    fromid = request.POST["from_id"]
    toid = request.POST["to_id"]
    from django.db.models import Q

    res = chattable.objects.filter(Q(fromid_id=fromid, toid_id=toid) | Q(fromid_id=toid, toid_id=fromid)).order_by('id')
    l = []

    for i in res:
        l.append({"id": i.id,
                  "msg": i.message,
                  "from": i.fromid_id,
                  "date": i.date,
                  "time": i.time,
                  "to": i.toid_id})

    return JsonResponse({"status":"ok",'data':l})



#------------------------------------------------------------------------------------------------------------------------------------------------------

from django.http import JsonResponse
from django.utils import timezone

def add_to_cart(request):
    user_id = request.POST.get('lid')
    product_id = request.POST.get('product_id')
    quantity = int(request.POST.get('quantity'))  # ✅ convert once

    user = Usertable.objects.get(LOGINID_id=user_id)
    product = Productable.objects.get(id=product_id)

    stock = int(product.stock)

    if quantity > stock:
        return JsonResponse({"status": "error", "message": "Not enough stock"})

    # Reduce stock
    product.stock = stock - quantity
    product.save()

    total_amount = quantity * product.price

    # Get existing cart order
    order = Ordertable.objects.filter(
        USERID__LOGINID_id=user_id,
        status='cart'
    ).first()  # ✅ correct way

    if order is None:
        order = Ordertable.objects.create(
            USERID=user,
            total=total_amount,
            date=timezone.now(),
            status='cart'
        )
    else:
        order.total += total_amount
        order.save()

    Orderdetails.objects.create(
        ORDERID=order,
        PRODUCTID=product,
        quantity=quantity,
        price=product.price,
        status='cart'
    )

    return JsonResponse({"status": "ok", "message": "Added to cart"})


def SendRequest(request):
    from datetime import datetime

    user_id = request.POST['lid']
    product_id = request.POST['product_id']
    quantity = int(request.POST['quantity'])

    user = Usertable.objects.get(LOGINID=user_id)

    product = Productable.objects.get(id=product_id)
    kk = int(product.stock) - int(quantity)
    product.stock = kk
    product.save()

    if quantity > product.stock:
        return JsonResponse({"status": "error", "message": "Not enough stock."})
    else:
        total_amount = quantity * product.price
        # order = Ordertable.objects.filter(USERID=user, status='requested').first()
        #
        # if order is None:
        order = Ordertable(USERID=user, total=total_amount, date=datetime.now(), status='requested')
        order.save()
        # else:
        #     order.total += total_amount
        #     order.save()

        order_details = Orderdetails(
            ORDERID=order,
            PRODUCTID=product,
            quantity=quantity,
            price=product.price,
            status='requested'
        )
        order_details.save()
        return JsonResponse({"status": "ok", 'message': 'Request Sent Successfully'})

def view_cart(request):
    # lid = request.POST['lid']
    lid = 22
    user = Usertable.objects.get(LOGINID=lid)
    order = Ordertable.objects.get(USERID=user,status='cart')
    orders = Orderdetails.objects.filter(ORDERID=order,status='cart')
    my_orders = []
    for i in orders:
        my_orders.append({
            'product_name': i.PRODUCTID.name,
            'model': i.PRODUCTID.model,
            'brand': i.PRODUCTID.brand,
            'description': i.PRODUCTID.description,
            'image': i.PRODUCTID.image.url ,
            'quantity':i.PRODUCTID.quantity,
            'price': i.PRODUCTID.price,
            'status': i.PRODUCTID.status
        })
        return JsonResponse({'status': 'ok','data':my_orders})




# def remove_from_cart(request):
#     qty = request.POST['qty']
#     oid = request.POST['oid']
#     print(qty, oid, "Removing from cart...")
#
#     # Get the Orderdetails object
#     try:
#         obd = Orderdetails.objects.get(id=oid)
#     except Orderdetails.DoesNotExist:
#         return JsonResponse({'status': 'error', 'message': 'Order detail not found'})
#
#     # Store the ORDERID before deleting the Orderdetails record
#     order_id = obd.ORDERID.id
#
#     # Delete the Orderdetails entry
#     obd.delete()
#
#     # Get the Productable object and update stock
#     try:
#         obp = Productable.objects.get(id=obd.PRODUCTID.id)
#     except Productable.DoesNotExist:
#         return JsonResponse({'status': 'error', 'message': 'Product not found'})
#
#     # Update the stock by adding the quantity back
#     obp.stock = float(obp.stock) + int(qty)
#     obp.save()
#
#     # Check if there are no more Orderdetails for the given ORDERID
#     if not Orderdetails.objects.filter(ORDERID__id=order_id).exists():
#         # If no more details exist, delete the Order
#         try:
#             ob1 = Ordertable.objects.get(id=order_id)
#             ob1.delete()
#         except Ordertable.DoesNotExist:
#             return JsonResponse({'status': 'error', 'message': 'Order not found'})
#
#     # Return success response
#     return JsonResponse({'status': 'ok'})


def remove_from_cart(request):
    try:
        oid = request.POST.get('oid')
        print(oid, "Removing from cart...")

        # Get order detail
        obd = Orderdetails.objects.get(id=oid)

        order = obd.ORDERID
        product = obd.PRODUCTID
        qty = obd.quantity
        price = obd.price

        # ✅ Reduce order total
        order.total -= (qty * price)

        # Prevent negative total
        if order.total < 0:
            order.total = 0

        order.save()

        # ✅ Restore product stock
        product.stock += qty
        product.save()

        # ✅ Delete order detail
        obd.delete()

        # ✅ If cart empty → delete order
        if not Orderdetails.objects.filter(ORDERID=order).exists():
            order.delete()

        return JsonResponse({
            'status': 'ok',
            'message': 'Item removed from cart'
        })

    except Orderdetails.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Cart item not found'
        })

    except Exception as e:
        print("REMOVE CART ERROR:", e)
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        })



def place_order(request):
    oid=request.POST['oid']
    ob=Ordertable.objects.get(id=oid)
    ob.status='order'
    ob.save()
    kk=Orderdetails.objects.filter(ORDERID__id=oid)
    for i in kk:
        i.status='order'
        i.save()
    return JsonResponse({'status': 'ok'})



def userpayment(request):
    oid=request.POST['oid']
    ob=Ordertable.objects.get(id=oid)
    ob.status='paid'
    ob.save()
    kk=Orderdetails.objects.filter(ORDERID__id=oid)
    for i in kk:
        i.status='paid'
        i.save()
    return JsonResponse({'status': 'ok'})


# from django.db import transaction
# from django.http import JsonResponse
# from django.utils import timezone
#
# def userpayment2(request):
#     oid = request.POST.get('oid')
#     lid = request.POST.get('lid')
#
#     try:
#         oid = int(oid)
#     except ValueError:
#         return JsonResponse({'status': 'error', 'message': 'Invalid Order ID'})
#
#
#     with transaction.atomic():
#
#         # Lock order
#         order = Ordertable.objects.get(id=oid)
#         if order.status == 'paid':
#             return JsonResponse({'status': 'error', 'message': 'Order already paid'})
#
#         # Lock order items
#         order_items = Orderdetails.objects.select_for_update().filter(ORDERID=order)
#
#         for item in order_items:
#             # Lock product row
#             product = Productable.objects.select_for_update().get(id=item.PRODUCTID.id)
#
#             if product.stock < item.quantity:
#                 raise ValueError(f'Insufficient stock for {product.name}')
#
#             # Reduce stock
#             product.stock -= item.quantity
#             product.save()
#
#             # Update item status
#             item.status = 'paid'
#             item.save()
#
#         # Update order status
#         order.status = 'paid'
#         order.date = timezone.now().date()
#         order.save()
#
#     return JsonResponse({'status': 'ok'})



def buy_single_product(request):
    pid = request.POST.get('pid')
    lid = request.POST.get('lid')
    qty = int(request.POST.get('qty', 1))

    try:
        user = Usertable.objects.get(LOGINID=lid)
        product = Productable.objects.get(id=pid)

        if product.stock < qty:
            return JsonResponse({
                'status': 'error',
                'message': 'Insufficient stock'
            })

        total_price = product.price * qty

        order = Ordertable.objects.create(
            USERID=user,
            total=total_price,
            status='pending'
        )

        Orderdetails.objects.create(
            ORDERID=order,
            PRODUCTID=product,
            quantity=qty,
            price=product.price,
            status='pending'
        )

        return JsonResponse({
            'status': 'ok',
            'oid': order.id,
            'amount': total_price
        })

    except Productable.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Product not found'})


def userpayment2(request):
    oid = request.POST.get('oid')

    if not oid:
        return JsonResponse({'status': 'error', 'message': 'Order ID missing'})

    try:
        from django.db import transaction
        with transaction.atomic():

            # Lock order
            order = Ordertable.objects.select_for_update().get(id=oid)

            if order.status == 'paid':
                return JsonResponse({'status': 'ok', 'message': 'Already paid'})

            # Lock order items
            items = Orderdetails.objects.select_for_update().filter(ORDERID=order)

            for item in items:
                # Lock product row
                product = Productable.objects.select_for_update().get(
                    id=item.PRODUCTID.id
                )

                if product.stock < item.quantity:
                    raise Exception('Insufficient stock')

                # 🔥 REDUCE STOCK HERE
                product.stock -= item.quantity
                product.save()

                item.status = 'paid'
                item.save()

            order.status = 'paid'
            order.save()

        return JsonResponse({'status': 'ok'})

    except Ordertable.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Order not found'
        })


# def custom_order(request):
#     ob.productid = Cu.objects.get(i
#
#     ob.save()
#
#     return JsonResponse({"task": "ok"})


def view_custom_order(request,):
    a=Customtable.objects.all()
    l=[]
    for i in a:
        l.append({'id':i.id,
                  'PRODUCTID':i.PRODUCTID,
                  "description":i.description,"date":i.date})
    return JsonResponse({'status':'ok','data':l})


def customorderadd(request):
    print(request.POST,"hhhhhhhh")
    description = request.POST['customorder']
    date = request.POST['date']
    pid = request.POST['pid']
    lid = request.POST['lid']
    ob=Customtable()
    ob.PRODUCTID = Productable.objects.get(id=pid)
    ob.description = description
    ob.date = date
    ob.USERID=Usertable.objects.get(LOGINID__id=lid)
    ob.save()
    return JsonResponse({'status': 'ok'})


def Viewcustomsdesign(request):
    user = request.POST['lid']
    pid = request.POST['pid']
    us = Usertable.objects.get(LOGINID__id=user)
    complaint = Customtable.objects.filter(USERID=us,PRODUCTID__id=pid)
    complaints = []
    for i in complaint:
        complaints.append({
            'id':str(i.id),
            'description':str(i.description),
            'date':str(i.date),
        })
    return JsonResponse({'status':'ok','data':complaints})



# def uploadimage(request):
#
#     image = request.FILES['file']
#     fn=FileSystemStorage()
#     fs=fn.save(image.name,image)
#     from myapp.newcnn1 import predict
#     res=predict(r'C:\Users\Acer\PycharmProjects\styleai_web\media\/'+fs)
#
#     result=""
#     ls=[]
#     if res[0]==0:
#         result="dark"
#     elif res[0] == 1:
#         result="light"
#     elif res[0]==2:
#         result="mid"
#     # else:
#     #     result = "mid-light"
#
#         #
#         # ob=Productable.objects.filter(recomend="dark")
#         #
#         # for i in ob:
#         #     r={"id":i.id,"pname":i.pr}
#
#
#     print(res)
#     print(result)
#     return JsonResponse({'status':'ok',"result":result})

def uploadimage(request):
    image = request.FILES['file']
    fs = FileSystemStorage()
    filename = fs.save(image.name, image)
    image_path = fs.path(filename)

    from myapp.newcnn1 import predict
    result = predict(image_path)

    print(result)
    return JsonResponse({'status': 'ok', 'result': result})


def show_skintone_products(request):
    skin=request.POST["skin"]

    ob=Productable.objects.filter(recomend=skin)
    products=[]
    for i in ob:
        products.append({
            'id': i.id,
            'name': i.name,
            'price': i.price,
            'brand': i.brand,
            'model': i.model,
            'stock': i.stock,
            'status': i.status,
            'image': i.image.url[1:],
            'description': i.description,
        })
    return JsonResponse({'status': 'ok', 'products': products})
#
#

def view_user_orders(request):
    lid=request.POST['lid']
    sh = Orderdetails.objects.filter(ORDERID__USERID__LOGINID_id=lid)
    l = []
    for i in sh:
        image=request.build_absolute_uri(i.PRODUCTID.image.url)if i.PRODUCTID.image else""
        l.append({
            'id':i.id,
            'pname':i.PRODUCTID.name,
            'image':image,
            'quantity':i.quantity,
            'total':i.ORDERID.total,
            'date':i.ORDERID.date,
        })
    return JsonResponse({'status':'ok','shops':l})



import os
import cv2
from math import hypot
from datetime import datetime

from django.http import JsonResponse
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.views.decorators.csrf import csrf_exempt

from .models import *


# --------------------------------
# Utility function
# --------------------------------
def getdistance(x1, y1, x2, y2):
    return hypot(x2 - x1, y2 - y1)


@csrf_exempt
def poseestimation(request):
    try:
        # --------------------------------
        # 1. Read inputs
        # --------------------------------
        heightofperson = float(request.POST.get("height"))
        lid = request.POST.get("lid")
        image_file = request.FILES.get("file")

        if not image_file or heightofperson <= 0:
            return JsonResponse({
                'status': 'error',
                'msg': 'Invalid height or image'
            })

        # --------------------------------
        # 2. Save uploaded image
        # --------------------------------
        fs = FileSystemStorage()
        filename = fs.save(
            datetime.now().strftime("%Y%m%d%H%M%S") + ".jpg",
            image_file
        )
        image_path = os.path.join(settings.MEDIA_ROOT, filename)

        # --------------------------------
        # 3. Load OpenPose MPI model
        # --------------------------------
        protoFile = r"C:\Users\Acer\PycharmProjects\styleai_web\myapp\openpose_pose_mpi_faster_4_stages.prototxt.txt"
        weightsFile = r"C:\Users\Acer\PycharmProjects\styleai_web\myapp\pose_iter_160000.caffemodel"

        net = cv2.dnn.readNetFromCaffe(protoFile, weightsFile)

        frame = cv2.imread(image_path)
        if frame is None:
            return JsonResponse({
                'status': 'error',
                'msg': 'Image read failed'
            })

        h, w, _ = frame.shape

        blob = cv2.dnn.blobFromImage(
            frame,
            1.0 / 255,
            (368, 368),
            (0, 0, 0),
            swapRB=False,
            crop=False
        )

        net.setInput(blob)
        output = net.forward()

        H, W = output.shape[2], output.shape[3]

        # --------------------------------
        # 4. Extract keypoints (MPI = 15)
        # --------------------------------
        points = [None] * 15

        for i in range(15):
            probMap = output[0, i, :, :]
            _, prob, _, point = cv2.minMaxLoc(probMap)

            x = int((w * point[0]) / W)
            y = int((h * point[1]) / H)

            if prob > 0.6:
                points[i] = (x, y)
                cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)

        cv2.imwrite(
            os.path.join(settings.MEDIA_ROOT, "pose_output.jpg"),
            frame
        )

        # --------------------------------
        # 5. Calculate pixel → cm ratio
        # Head (0) to ankle (13)
        # --------------------------------
        if points[0] is None or points[13] is None:
            return JsonResponse({
                'status': 'error',
                'msg': 'Pose not detected correctly'
            })

        pixel_height = getdistance(
            points[0][0], points[0][1],
            points[13][0], points[13][1]
        )

        pixel_to_cm = pixel_height / heightofperson

        # --------------------------------
        # 6. Measurement helper
        # --------------------------------
        def measure(p1, p2):
            if points[p1] and points[p2]:
                return getdistance(
                    points[p1][0], points[p1][1],
                    points[p2][0], points[p2][1]
                ) / pixel_to_cm
            return 0

        # --------------------------------
        # 7. Body measurements (cm)
        # --------------------------------
        m1 = measure(2, 5)     # shoulder width
        m2 = measure(2, 3)
        m3 = measure(3, 4)
        m4 = measure(5, 6)
        m5 = measure(6, 7)
        m6 = measure(8, 11)    # hip width
        m7 = measure(8, 9)
        m8 = measure(9, 10)
        m9 = measure(11, 12)
        m10 = measure(12, 13)

        # --------------------------------
        # 8. Save to database
        # --------------------------------
        m = Measurments()
        m.USER = Usertable.objects.get(LOGINID_id=lid)
        m.height=heightofperson
        m.m1 = str(m1)
        m.m2 = str(m2)
        m.m3 = str(m3)
        m.m4 = str(m4)
        m.m5 = str(m5)
        m.m6 = str(m6)
        m.m7 = str(m7)
        m.m8 = str(m8)
        m.m9 = str(m9)
        m.m10 = str(m10)
        m.save()

        # --------------------------------
        # 9. Response
        # --------------------------------
        return JsonResponse({
            'status': 'ok',
            'measurements': {
                'shoulder': round(m1, 2),
                'hip': round(m6, 2),
                'height': heightofperson
            }
        })

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'msg': str(e)
        })




def add_to_cart2(request):
    print("POST DATA:", request.POST)

    try:
        user_id = request.POST.get('lid')
        product_id = request.POST.get('pid')     # ✅ FIX
        quantity = int(request.POST.get('qty'))  # ✅ FIX
    except (TypeError, ValueError):
        return JsonResponse({
            "status": "error",
            "message": "Invalid quantity"
        })

    user = Usertable.objects.get(LOGINID_id=user_id)
    product = Productable.objects.get(id=product_id)

    if quantity > product.stock:
        return JsonResponse({
            "status": "error",
            "message": "Not enough stock"
        })

    product.stock -= quantity
    product.save()

    total_amount = quantity * product.price

    order = Ordertable.objects.filter(
        USERID__LOGINID_id=user_id,
        status='cart'
    ).first()

    if not order:
        order = Ordertable.objects.create(
            USERID=user,
            total=total_amount,
            date=datetime.now(),
            status='cart'
        )
    else:
        order.total += total_amount
        order.save()

    Orderdetails.objects.create(
        ORDERID=order,
        PRODUCTID=product,
        quantity=quantity,
        price=product.price,
        status='cart'
    )

    return JsonResponse({
        "status": "ok",
        "message": "Added to cart"
    })



from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


def scrape_amazon_product(request):
    if request.method == 'POST':
        url = request.POST.get('url')

        if not url:
            return JsonResponse({'status': 'error', 'message': 'URL required'})

        try:
            data = amn_single_prdct(url)

            # ---- Extra sentiment summary ----
            total_reviews = len(data['product_reviews'])

            return JsonResponse({
                'status': 'ok',
                'product': {
                    'name': data['product_name'],
                    'price': data['product_price'],
                    'image': data['product_photo'],
                    'features': data['product_features'],
                    'reviews': data['product_reviews'],
                    'total_reviews': total_reviews
                }
            })

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': str(e)
            })

    return JsonResponse({'status': 'invalid'})




from googletrans import Translator
from langdetect import detect

def analyze_sentiment_multilang(text):
    translator = Translator()
    sid = SentimentIntensityAnalyzer()

    try:
        lang = detect(text)
    except:
        lang = "en"

    # Translate Malayalam & Hindi to English
    if lang in ["ml", "hi"]:
        try:
            text = translator.translate(text, src=lang, dest="en").text
        except:
            pass  # fallback to original text

    scores = sid.polarity_scores(text)
    compound = scores['compound']

    if compound >= 0.05:
        return "Positive"
    elif compound <= -0.05:
        return "Negative"
    else:
        return "Neutral"

from django.http import JsonResponse
from django.utils import timezone
from .models import Productable, Usertable, Shop_Feedbacktable

def add_product_feedback(request):
    pid = request.POST.get("pid")
    lid = request.POST.get("lid")
    rating = request.POST.get("rating")
    feedback = request.POST.get("feedback")

    product = Productable.objects.get(id=pid)
    user = Usertable.objects.get(LOGINID__id=lid)

    # ---- MULTI-LANGUAGE SENTIMENT ----
    emotion = analyze_sentiment_multilang(feedback)

    Shop_Feedbacktable.objects.create(
        PRODUCT=product,
        USERID=user,
        rating=rating,
        feedback=feedback,
        emotion=emotion,
        date=timezone.now().date()
    )

    return JsonResponse({
        "status": "ok",
        "message": "Feedback added successfully",
        "emotion": emotion
    })


# def add_product_feedback(request):
#     print(request.POST, "kkkkkkkkkkk")
#
#     pid = request.POST.get("pid")
#     lid = request.POST.get("lid")
#     rating = request.POST.get("rating")
#     feedback = request.POST.get("feedback")
#
#     product = Productable.objects.get(id=pid)
#     user = Usertable.objects.get(LOGINID__id=lid)
#
#     # -------- SENTIMENT ANALYSIS --------
#     sid = SentimentIntensityAnalyzer()
#     sentiment_score = sid.polarity_scores(feedback)
#     compound = sentiment_score['compound']
#
#     if compound >= 0.05:
#         emotion = "Positive"
#     elif compound <= -0.05:
#         emotion = "Negative"
#     else:
#         emotion = "Neutral"
#
#     # -------- SAVE FEEDBACK --------
#     Shop_Feedbacktable.objects.create(
#         PRODUCT=product,
#         USERID=user,
#         rating=rating,
#         feedback=feedback,
#         emotion=emotion,
#         date=timezone.now().date()
#     )
#
#     return JsonResponse({
#         "status": "ok",
#         "message": "Feedback added successfully",
#         "emotion": emotion
#     })

# "=================================================================================================================================="
from urllib.request import urlretrieve
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from django.core.files import File

def amn_single_prdct(url):
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=chrome_options)
    driver.get(url)
    time.sleep(3)

    data = {
        "product_name": "",
        "product_photo": "",
        "product_price": "",
        "product_reviews": []
    }

    # ---------- TITLE ----------
    try:
        data["product_name"] = driver.find_element(By.ID, "productTitle").text.strip()
    except:
        pass

    # ---------- IMAGE ----------
    try:
        data["product_photo"] = driver.find_element(By.ID, "landingImage").get_attribute("src")
    except:
        pass

    # ---------- PRICE ----------
    try:
        data["product_price"] = driver.find_element(By.CSS_SELECTOR, "span.a-price .a-offscreen").text
    except:
        pass

    # ---------- REVIEWS ----------
    reviews = driver.find_elements(By.CSS_SELECTOR, "span[data-hook='review-body']")
    for r in reviews:
        txt = r.text.strip()
        if txt:
            data["product_reviews"].append(txt)

    driver.quit()

    # ---------- SENTIMENT ----------
    sid = SentimentIntensityAnalyzer()

    total_compound = total_pos = total_neu = total_neg = 0

    for review in data["product_reviews"]:
        s = sid.polarity_scores(review)
        total_compound += s["compound"]
        total_pos += s["pos"]
        total_neu += s["neu"]
        total_neg += s["neg"]

    count = len(data["product_reviews"]) or 1

    avg_compound = total_compound / count
    avg_positive = total_pos / count
    avg_neutral = total_neu / count
    avg_negative = total_neg / count

    pos_percent = (avg_positive / (avg_positive + avg_negative)) * 100 if (avg_positive + avg_negative) else 0
    neg_percent = 100 - pos_percent

    sentiment = "Good" if pos_percent > 80 else "Bad"

    return {
        "name": data["product_name"],
        "photo": data["product_photo"],
        "price": data["product_price"],
        "avg_compound": avg_compound,
        "avg_positive": avg_positive,
        "avg_neutral": avg_neutral,
        "avg_negative": avg_negative,
        "positive_percentage": pos_percent,
        "negative_percentage": neg_percent,
        "sentiment_result": sentiment
    }


def shop_add_product_post(request):
    name = request.POST['textfield2']
    price = request.POST['textfield4']
    brand = request.POST['textfieldb']
    model = request.POST['textfield5']
    stock = request.POST['textfield6']

    image = request.FILES['file']
    pro_link = request.POST['pro_link']
    description = request.POST['textfield8']

    # ---- SAVE PRODUCT ----
    ob = Productable()
    ob.name = name
    ob.price = price
    ob.brand = brand
    ob.recomend = 'pending'
    ob.model = model
    ob.pro_link = pro_link
    ob.stock = stock
    ob.status = "pending"
    ob.image = image
    ob.description = description
    ob.shopID = Shoptable.objects.get(LOGINID=request.user.id)
    ob.save()

    # ---- WEB SCRAPING ----
    try:
        result = amn_single_prdct(pro_link)

        # Download product image
        img_temp_path = os.path.join(settings.MEDIA_ROOT, "scraped.jpg")
        urlretrieve(result["photo"], img_temp_path)

        with open(img_temp_path, "rb") as f:
            review = Productreviewww_table()
            review.PRODUCT = ob
            review.name = result["name"]
            review.url = pro_link
            review.price = price
            review.photo.save("scraped.jpg", File(f))

            review.avg_compound = result["avg_compound"]
            review.avg_positive = result["avg_positive"]
            review.avg_neutral = result["avg_neutral"]
            review.avg_negative = result["avg_negative"]

            review.positive_percentage = result["positive_percentage"]
            review.negative_percentage = result["negative_percentage"]
            review.sentiment_result = result["sentiment_result"]

            review.save()

        os.remove(img_temp_path)

    except Exception as e:
        print("Scraping failed:", e)

    return redirect('/shop_manage_product')




from .models import Shop_Feedbacktable

def view_product_reviews(request):
    pid = request.POST.get("pid")

    reviews = Shop_Feedbacktable.objects.filter(PRODUCT_id=pid)

    data = []
    for r in reviews:
        data.append({
            "username": r.USERID.firstname,   # adjust field if needed
            "rating": r.rating,
            "feedback": r.feedback,
            "emotion": r.emotion,
            "date": r.date.strftime("%Y-%m-%d")
        })

    return JsonResponse({
        "status": "ok",
        "reviews": data
    })


def view_feedback(request):
    lid = request.POST.get("lid")
    user = Usertable.objects.get(LOGINID__id=lid)

    data = []
    for f in Feedbacktable.objects.filter(USERID=user).order_by("-id"):
        data.append({
            "id": f.id,
            "rating": f.rating,
            "feedback": f.feedback,
            "date": f.date.strftime("%d-%m-%Y")
        })

    return JsonResponse({"status": "ok", "data": data})




def viewreply(request):
    lid = request.POST.get("lid")
    user = Usertable.objects.get(LOGINID__id=lid)

    data = []
    for f in Complainttable.objects.filter(USERID=user).order_by("-id"):
        data.append({
            "id": f.id,
            "reply": f.reply,
            "complaint": f.complaint,
            "date": f.date.strftime("%d-%m-%Y")
        })

    return JsonResponse({"status": "ok", "data": data})

from django.http import JsonResponse
from django.utils import timezone

def add_feedback(request):
    lid = request.POST.get("lid")
    rating = request.POST.get("rating")
    feedback = request.POST.get("feedback")

    user = Usertable.objects.get(LOGINID__id=lid)

    Feedbacktable.objects.create(
        USERID=user,
        rating=rating,
        feedback=feedback,
        date=timezone.now().date()
    )

    return JsonResponse({"status": "ok"})



def complaintadd(request):
    lid = request.POST.get("lid")
    feedback = request.POST.get("complaint")

    user = Usertable.objects.get(LOGINID__id=lid)

    Complainttable.objects.create(
        USERID=user,
        reply='pending',
        complaint=feedback,
        date=timezone.now().date()
    )

    return JsonResponse({"status": "ok"})


def delete_feedback(request):
    if request.method == "POST":
        fid = request.POST.get("fid")

        try:
            fb = Feedbacktable.objects.get(id=fid)
            fb.delete()
            return JsonResponse({"status": "ok"})
        except Feedbacktable.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Feedback not found"})

    return JsonResponse({"status": "error", "message": "Invalid request"})


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Productreviewww_table

def view_product_reviewsnew(request):
    reviews = Productreviewww_table.objects.all().order_by('-created_at')

    data = []
    for r in reviews:
        data.append({
            "id": r.id,
            "name": r.name,
            "url": r.url,
            "photo": request.build_absolute_uri(r.photo.url),
            "price": r.price,
            "avg_compound": r.avg_compound,
            "avg_positive": r.avg_positive,
            "avg_neutral": r.avg_neutral,
            "avg_negative": r.avg_negative,
            "positive_percentage": r.positive_percentage,
            "negative_percentage": r.negative_percentage,
            "sentiment_result": r.sentiment_result,
            "created_at": r.created_at.strftime("%Y-%m-%d"),
        })

    return JsonResponse({"status": "ok", "data": data})




from django.http import JsonResponse
from django.db.models import Avg, Count
from .models import (
    Productable,
    Shop_Feedbacktable,
    Productreviewww_table
)

def best_products(request):
    result = []

    products = Productable.objects.all()

    for p in products:

        # ---------------- USER REVIEWS ----------------
        user_reviews = Shop_Feedbacktable.objects.filter(PRODUCT=p)
        avg_rating = user_reviews.aggregate(
            avg=Avg('rating')
        )['avg'] or 0

        review_count = user_reviews.count()

        # ---------------- SENTIMENT REVIEWS ----------------
        senti = Productreviewww_table.objects.filter(PRODUCT=p)
        avg_senti = senti.aggregate(
            avg=Avg('avg_compound')
        )['avg'] or 0
        # if senti:
        #     positive_percentage = senti.positive_percentage
        # else:
        #     positive_percentage = 0

        # ---------------- FINAL SCORE ----------------
        if review_count>0 and len(senti)>0:
            final_score = round(
                ((avg_rating * len(user_reviews)) + (avg_senti * len(senti)))/(len(user_reviews)+len(senti)),
                2
            )
        else:
            final_score = round(
                (avg_rating * 0.6) + (avg_senti * 0.4) ,
                2
            )

        print({
            "product_id": p.id,
            "name": p.name,
            "brand": p.brand,
            "price": p.price,
            "image": p.image.url if p.image else "",
            "avg_rating": round(avg_rating, 1),
            "review_count": review_count,
            "positive_percentage": avg_senti,
            "final_score": final_score,
            "shop": p.shopID.name
        })
        print("======================================================================================")
        result.append({
            "product_id": p.id,
            "name": p.name,
            "brand": p.brand,
            "price": p.price,
            "image": p.image.url if p.image else "",
            "avg_rating": round(avg_rating, 1),
            "review_count": review_count,
            "positive_percentage": avg_senti,
            "final_score": final_score,
            "shop": p.shopID.name
        })

    # sort by best score
    result.sort(key=lambda x: x['final_score'], reverse=True)

    return JsonResponse({
        "status": "ok",
        "data": result
    })




def forgotpasswordflutter(request):
    email = request.POST['email']
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Email not found'})

    otp = random.randint(100000, 999999)
    PasswordResetOTP.objects.create(email=email, otp=otp)

    send_mail('Your Verification Code',
              f'Your verification code is {otp}',
              settings.EMAIL_HOST_USER,
              [email],
              fail_silently=False)
    return JsonResponse({'status': 'ok', 'message': 'OTP sent'})


def verifyOtpflutterPost(request):
    email = request.POST['email']
    entered_otp = request.POST['entered_otp']
    otp_obj = PasswordResetOTP.objects.filter(email=email).latest('created_at')
    if otp_obj.otp == entered_otp:
        return JsonResponse({'status': 'ok'})
    else:
        return JsonResponse({'status': 'error'})


def changePasswordflutter(request):
    email = request.POST['email']
    newpassword = request.POST['newPassword']
    confirmPassword = request.POST['confirmPassword']
    if newpassword == confirmPassword:
        try:
            user = User.objects.get(email=email)
            user.set_password(confirmPassword)
            user.save()
            return JsonResponse({'status': 'ok'})
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'User not found'})
    else:
        return JsonResponse({'status': 'error', 'message': 'Passwords do not match'})





#
# from django.http import JsonResponse
# from .models import Productreviewww_table, Shop_Feedbacktable
#
#
# def sentiment_pie_by_product_name(request, product_name):
#     try:
#         review = Productreviewww_table.objects.get(
#             PRODUCT__name=product_name
#         )
#
#         data = [
#             {"label": "Positive", "value": float(review.avg_positive)},
#             {"label": "Neutral", "value": float(review.avg_neutral)},
#             {"label": "Negative", "value": float(review.avg_negative)},
#         ]
#
#         return JsonResponse({
#             "status": "ok",
#             "data": data
#         })
#
#     except Productreviewww_table.DoesNotExist:
#         return JsonResponse({
#             "status": "error",
#             "data": []
#         })


# def rating_graph_by_product_name(request, product_name):
#     feedbacks = Shop_Feedbacktable.objects.filter(
#         PRODUCT__name=product_name
#     ).order_by('date')
#
#     data = []
#     for f in feedbacks:
#         data.append({
#             "date": f.date.strftime("%Y-%m-%d"),
#             "rating": float(f.rating)
#         })
#
#     return JsonResponse({
#         "status": "ok",
#         "data": data
#     })

from django.http import JsonResponse
from .models import Productreviewww_table, Shop_Feedbacktable


def sentiment_pie_by_product_name(request, product_name):
    user_reviews = Shop_Feedbacktable.objects.filter(PRODUCT__name=product_name)
    avg_rating = user_reviews.aggregate(
        avg=Avg('rating')
    )['avg'] or 0

    review_count = user_reviews.count()

    # ---------------- SENTIMENT REVIEWS ----------------
    senti = Productreviewww_table.objects.filter(PRODUCT__name=product_name)
    avg_senti = senti.aggregate(
        avg=Avg('avg_compound')
    )['avg'] or 0
    # if senti:
    #     positive_percentage = senti.positive_percentage
    # else:
    #     positive_percentage = 0

    # ---------------- FINAL SCORE ----------------
    if review_count > 0 and len(senti) > 0:
        final_score = round(
            ((avg_rating * len(user_reviews)) + (avg_senti * len(senti))) / (len(user_reviews) + len(senti)),
            2
        )
    else:
        final_score = round(
            (avg_rating * 0.6) + (avg_senti * 0.4),
            2
        )
    if final_score>2.5:
        pv=final_score
        nv=5-final_score
    else:
        pv=final_score
        nv=5-final_score
    data = [
        {"label": "Positive", "value": float(pv)},
        {"label": "Neutral", "value": float(0)},
        {"label": "Negative", "value": float(nv)},
    ]
    # print({
    #     "product_id": p.id,
    #     "name": p.name,
    #     "brand": p.brand,
    #     "price": p.price,
    #     "image": p.image.url if p.image else "",
    #     "avg_rating": round(avg_rating, 1),
    #     "review_count": review_count,
    #     "positive_percentage": avg_senti,
    #     "final_score": final_score,
    #     "shop": p.shopID.name
    # })
    # print("======================================================================================")
    # result.append({
    #     "product_id": p.id,
    #     "name": p.name,
    #     "brand": p.brand,
    #     "price": p.price,
    #     "image": p.image.url if p.image else "",
    #     "avg_rating": round(avg_rating, 1),
    #     "review_count": review_count,
    #     "positive_percentage": avg_senti,
    #     "final_score": final_score,
    #     "shop": p.shopID.name
    # })


    # try:
    #     review = Productreviewww_table.objects.get(
    #         PRODUCT__name=product_name
    #     )
    #     print(review,"nhhhhhhhhh")
    #     data = [
    #         {"label": "Positive", "value": float(review.avg_positive)},
    #         {"label": "Neutral", "value": float(review.avg_neutral)},
    #         {"label": "Negative", "value": float(review.avg_negative)},
    #     ]
    #     print(data,"kkkkkkkkkkkkkkk")
    return JsonResponse({
        "status": "ok",
        "data": data
    })
    #
    # except Productreviewww_table.DoesNotExist:
    #     return JsonResponse({
    #         "status": "error",
    #         "data": []
    #     })

def rating_graph_by_product_name(request, product_name):
    feedbacks = Shop_Feedbacktable.objects.filter(
        PRODUCT__name=product_name
    ).order_by('date')

    data = []
    for f in feedbacks:
        data.append({
            "date": f.date.strftime("%Y-%m-%d"),
            "rating": float(f.rating)
        })

    return JsonResponse({
        "status": "ok",
        "data": data
    })


from django.http import JsonResponse
from django.db.models import Avg
from .models import Productable, Shop_Feedbacktable, Productreviewww_table
from django.http import JsonResponse
from django.db.models import Avg, Count, Q
from .models import Productable, Shop_Feedbacktable, Productreviewww_table


def best_productsnew(request):

    products = Productable.objects.all()

    result = []

    for p in products:

        # ---------------- USER REVIEW DATA ----------------
        feedback = Shop_Feedbacktable.objects.filter(PRODUCT=p)

        avg_rating = feedback.aggregate(avg=Avg('rating'))['avg'] or 0

        positive_users = feedback.filter(emotion="Positive").count()
        negative_users = feedback.filter(emotion="Negative").count()

        # ---------------- SCRAPED SENTIMENT ----------------
        try:
            review = Productreviewww_table.objects.get(PRODUCT=p)

            positive_percent = review.positive_percentage

        except Productreviewww_table.DoesNotExist:

            positive_percent = 0

        # ---------------- DECISION LOGIC ----------------

        if avg_rating >= 3 and positive_percent >= 60:
            status = "Recommended"

        elif avg_rating < 3 and positive_percent >= 70:
            status = "Average"

        elif negative_users > positive_users:
            status = "Not Recommended"

        else:
            status = "Average"

        score = (avg_rating * 20) + positive_percent

        result.append({
            "id": p.id,
            "name": p.name,
            "brand": p.brand,
            "price": p.price,
            "image": p.image.url if p.image else "",
            "avg_rating": avg_rating,
            "positive_percentage": positive_percent,
            "negative_users": negative_users,
            "status": status,
            "score": score
        })

    result.sort(key=lambda x: x["score"], reverse=True)

    return JsonResponse({
        "status": "ok",
        "data": result
    })