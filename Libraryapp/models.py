from django.db import models

# Create your models here.
class User(models.Model):
    username=models.CharField(max_length=50,null=True,blank=True)
    email=models.EmailField(unique=True,max_length=100)
    password=models.CharField(max_length=8,null=True,blank=True)
    phone=models.IntegerField()
    gender_choices=[
        ('M','Male'),('F','Female')
    ]
    gender=models.CharField(max_length=1,choices=gender_choices,null=True,blank=True)
    address=models.TextField(null=True,blank=True)
    image=models.FileField(upload_to="images/",null=True,blank=True)




class book_model(models.Model):
    book_name=models.CharField(max_length=100,null=True,blank=True)
    author=models.CharField(max_length=100,null=True,blank=True)
    genre=models.CharField(max_length=50,null=True,blank=True)
    isbn=models.CharField(max_length=13,unique=True,null=True,blank=True)
    publication_year=models.IntegerField()
    available_copies=models.IntegerField(default=0)
    image=models.FileField(upload_to='books/',null=True,blank=True)
    STATUS_CHOICES=[
        ('available','Available'),
        ('Not Available','Not Available'),
        ('reserved','Reserved'),
     ]
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default='available')
    book_price=models.IntegerField(null=True,blank=True)


   
class Wishlist(models.Model):
    user = models.ForeignKey('User', on_delete=models.CASCADE, related_name='wishlist')
    book = models.ForeignKey('book_model', on_delete=models.CASCADE, related_name='wishlisted_by')
    added_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'book')

class Notification(models.Model):
    title=models.CharField( max_length=50,null=True)
    message=models.TextField(null=True)
    added_on = models.DateTimeField(auto_now_add=True)
from django.db import models

class Rent(models.Model):
    STATUS_CHOICES = (
        ('taken', 'Taken'),
        ('returned', 'Returned'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True,blank=True)
    book = models.ForeignKey(book_model, on_delete=models.CASCADE, null=True,blank=True)
    rented_on = models.DateTimeField(auto_now_add=True,null=True,blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='taken',null=True,blank=True)

    def __str__(self):
        return f"{self.user.name} - {self.book.book_name}"
from django.db import models
from django.utils import timezone
from datetime import timedelta
class PasswordResetOTP(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    otp=models.IntegerField(null=True)
    created_at =models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now()>self.created_at + timedelta(minutes=10)
    

class Booking(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    book=models.ForeignKey(book_model,on_delete=models.CASCADE,null=True)
    booked_on =models.DateTimeField(auto_now_add=True)
    booking_date = models.DateField(null=True, blank=True)
    


    
class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    razorpay_order_id = models.CharField(max_length=255, null=True, blank=True)
    razorpay_payment_id = models.CharField(max_length=255, null=True, blank=True)
    razorpay_signature = models.CharField(max_length=255, null=True, blank=True)
    is_paid = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment({self.user}, paid={self.is_paid})"




class Feedback(models.Model):
    user = models.ForeignKey('User', on_delete=models.CASCADE)
    message = models.TextField()
    rating = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.rating}⭐"
from django.db import models
from django.utils.timezone import now
