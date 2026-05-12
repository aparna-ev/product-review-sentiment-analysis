from tkinter import CASCADE

from django.db import models
from django.contrib.auth.models import User

class Usertable(models.Model):
    LOGINID=models.ForeignKey(User,on_delete=models.CASCADE)
    firstname=models.CharField(max_length=100)
    lastname = models.CharField(max_length=100)
    gender = models.CharField(max_length=100)
    placename = models.CharField(max_length=100)
    post = models.CharField(max_length=100)
    photo = models.FileField()
    phone = models.BigIntegerField()
    email = models.CharField(max_length=100)
    status = models.CharField(max_length=100,default="pending")

class Shoptable(models.Model):
    LOGINID = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    place = models.CharField(max_length=100)
    post = models.CharField(max_length=100)
    pin = models.IntegerField()
    phone = models.BigIntegerField()
    email = models.CharField(max_length=100)


class Complainttable(models.Model):
    USERID=models.ForeignKey(Usertable,on_delete=models.CASCADE)
    complaint = models.CharField(max_length=200)
    reply = models.CharField(max_length=100)
    date = models.DateField()


class PasswordResetOTP(models.Model):
    email = models.EmailField()
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)


class Productable(models.Model):
    name = models.CharField(max_length=100)
    price = models.IntegerField()
    brand = models.CharField(max_length=200)
    model = models.CharField(max_length=100)
    stock = models.IntegerField()
    status = models.CharField(max_length=100)
    recomend = models.CharField(max_length=100)
    image = models.FileField()
    description = models.CharField(max_length=1000)
    pro_link = models.CharField(max_length=1000)
    shopID = models.ForeignKey(Shoptable,on_delete=models.CASCADE)

class Ordertable(models.Model):
    USERID=models.ForeignKey(Usertable,on_delete=models.CASCADE)
    total = models.IntegerField()
    date = models.DateField(auto_now=True)
    status = models.CharField(max_length=200)


class Orderdetails(models.Model):
    ORDERID=models.ForeignKey(Ordertable,on_delete=models.CASCADE)
    PRODUCTID=models.ForeignKey(Productable,on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.IntegerField()
    status=models.CharField(max_length=40)



class Feedbacktable(models.Model):
    USERID = models.ForeignKey(Usertable, on_delete=models.CASCADE)
    rating = models.FloatField()
    feedback = models.CharField(max_length=200)
    date = models.DateField()


class Shop_Feedbacktable(models.Model):
    PRODUCT = models.ForeignKey(Productable, on_delete=models.CASCADE)
    USERID = models.ForeignKey(Usertable, on_delete=models.CASCADE)
    rating = models.FloatField()
    feedback = models.CharField(max_length=1000)
    emotion = models.CharField(max_length=1000)
    date = models.DateField()





class Productreviewww_table(models.Model):
    PRODUCT = models.ForeignKey(Productable, on_delete=models.CASCADE)
    name = models.CharField(max_length=500)
    url = models.CharField(max_length=10000)
    photo = models.FileField()
    price = models.CharField(max_length=100)

    avg_compound = models.FloatField(default=0)
    avg_positive = models.FloatField(default=0)
    avg_neutral = models.FloatField(default=0)
    avg_negative = models.FloatField(default=0)

    positive_percentage = models.FloatField(default=0)
    negative_percentage = models.FloatField(default=0)

    sentiment_result = models.CharField(max_length=50)  # Good / Bad
    created_at = models.DateTimeField(auto_now_add=True)



