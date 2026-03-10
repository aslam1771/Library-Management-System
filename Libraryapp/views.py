from django.shortcuts import render,redirect
from django.http import HttpResponse, JsonResponse
from . import models
from django.db import IntegrityError
import razorpay
from django.conf import settings
import json
import hmac
import hashlib


# Create your views here.
def index(request):
    return render(request,'index.html')


def logout(request):
    # clear payment flag as well
    request.session.pop('is_paid', None)
    request.session.flush()
    return redirect('index')


import re
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth.hashers import make_password
from . import models


def registration(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        phone = request.POST.get('phone', '').strip()
        gender = request.POST.get('gender', '').strip()
        address = request.POST.get('address', '').strip()
        image = request.FILES.get('image')

        # 1. Empty Field Check
        if not username or not email or not password or not phone or not gender:
            messages.error(request, "All required fields must be filled.")
            return render(request, 'registration.html')

        # 2. Username Validation
        if len(username) < 3:
            messages.error(request, "Username must be at least 3 characters.")
            return render(request, 'registration.html')

        # 3. Email Validation
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Invalid email format.")
            return render(request, 'registration.html')

        if models.User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, 'registration.html')

        # 4. Password Validation
        if len(password) < 6:
            messages.error(request, "Password must be at least 6 characters.")
            return render(request, 'registration.html')

        if not re.search(r"[A-Z]", password) or not re.search(r"[0-9]", password):
            messages.error(request, "Password must contain uppercase and number.")
            return render(request, 'registration.html')

        # 5. Phone Validation
        if not re.fullmatch(r"\d{10}", phone):
            messages.error(request, "Phone must be 10 digits.")
            return render(request, 'registration.html')

        # 6. Gender Validation
        if gender not in ['Male', 'Female']:
            messages.error(request, "Invalid gender selected.")
            return render(request, 'registration.html')

        # 7. Image Validation
        if image:
            if not image.name.lower().endswith(('.png', '.jpg', '.jpeg')):
                messages.error(request, "Only JPG, JPEG, PNG images allowed.")
                return render(request, 'registration.html')

        # 8. Save User
        user = models.User(
            username=username,
            email=email,
            password=password,
            phone=phone,
            gender=gender,
            address=address,
            image=image
        )
        user.save()

        messages.success(request, "Registration successful!")
        return redirect('/')

    return render(request, 'registration.html')
def login(request):
    if request.method=='POST':
        email=request.POST.get("email")
        password=request.POST.get("password")
        try:
            user=models.User.objects.get(email=email)
            if user.password==password:
                request.session['email']=email
                payment = models.Payment.objects.filter(user=user, is_paid=True).first()
                if payment:
                    request.session['is_paid'] = True
                    return redirect('home')
                else:
                    request.session['is_paid'] = False
                    return redirect('payment')

            return HttpResponse('<script>alert("invalid password");window.history.back();</script>')
        except models.User.DoesNotExist:
            return HttpResponse('<script>alert("invalid email");window.history.back();</script>')
    return render(request,'login.html')

def home(request):
    return render(request,'home.html')


def user_profile(request):
    user = models.User.objects.get(email=request.session['email'])
    return render(request,'profile.html',{'user':user})


def user_editprofile(request):
    user = models.User.objects.get(email=request.session['email'])
    if request.method=='POST':
        user.username=request.POST.get('name')
        user.phone=request.POST.get('phone')
        user.address=request.POST.get('address')
        user.gender=request.POST.get('gender')
        if request.FILES.get('image'):
            user.image=request.FILES.get('image')

        user.save()
        return redirect('user_profile')
    return render(request,'editprofile.html',{'user':user})



def changepassword(request):
    email = request.session.get('email')
    user = models.User.objects.get(email=email)
    if request.method=='POST':
        old_password=request.POST.get('old_password')
        new_password=request.POST.get('new_password')
        if user.password==old_password:
            user.password=new_password
            user.save()
            return HttpResponse('<script>alert("password changed successfully");window.location.href="/user_profile/";</script>')
        return HttpResponse('<script>alert("old password is wrong");window.history.back()";</script>')
    
    return render(request,'changepassword.html')


def userbooklist(request):
    email = request.session.get('email')
    user = models.User.objects.get(email=email)

    books = models.book_model.objects.all()

    # Only currently rented books
    rented_books = models.Rent.objects.filter(
        user=user,
        status='taken'
    ).values_list('book_id', flat=True)

    booked_books = models.Booking.objects.filter(
        user=user
    ).values_list('book_id', flat=True)

    wishlist_books = models.Wishlist.objects.filter(
        user=user
    ).values_list('book_id', flat=True)

    return render(request, 'userbooklist.html', {
        'books': books,
        'wishlist_books': wishlist_books,
        'rented_books': rented_books,
        'booked_books': booked_books,
    })



#admin module
def adminlogin(request):
    if request.method == 'POST':
        email = request.POST.get("email")
        password = request.POST.get("password")

        adminemail = 'admin@gmail.com'
        adminpassword = '1234567'

        if email == adminemail and password == adminpassword:
            request.session['admin_email'] = email   # ✅ ADMIN SESSION
            return redirect('adminhome')

        return HttpResponse(
            '<script>alert("Invalid admin credentials");window.history.back();</script>'
        )

    return render(request, 'adminlogin.html')

# views.py
from django.shortcuts import render
from .models import User, book_model, Rent, Booking  # import your models explicitly

def adminhome(request):
   
    return render(request, 'adminhome.html')


def userlist(request):
    user=models.User.objects.all()
    return render(request,'userlist.html',{'user':user})


def deleteuser(request,id):
    user=models.User.objects.get(id=id)
    user.delete()
    return redirect('userlist')



from django.shortcuts import render, redirect
from django.db import IntegrityError
from django.contrib import messages
from . import models
from django.shortcuts import render, redirect
from django.db import IntegrityError
from django.contrib import messages
from datetime import datetime
from . import models
import re
from django.shortcuts import render, redirect
from django.db import IntegrityError
from django.contrib import messages
from datetime import datetime
from . import models

def add_books(request):
    admin_email = request.session.get('admin')

    # 🔒 ADMIN AUTH CHECK
    if not admin_email:
        return redirect('admin_login')

    if request.method == 'POST':
        book_name = request.POST.get('book_name', '').strip()
        author = request.POST.get('author', '').strip()
        genre = request.POST.get('genre', '').strip()
        isbn = request.POST.get('isbn', '').strip()
        publication_year = request.POST.get('publication_year', '').strip()
        available_copies = request.POST.get('available_copies', '').strip()
        book_price = request.POST.get('book_price', '').strip()
        image = request.FILES.get('image')

        # ✅ Server-side Validation
        errors = []
        current_year = datetime.now().year

        if not book_name:
            errors.append("Book name is required.")
        if not author:
            errors.append("Author is required.")
        if not genre:
            errors.append("Genre is required.")
        else:
            # Only alphabets and spaces allowed in genre
            if not re.fullmatch(r'[A-Za-z ]+', genre):
                errors.append("Genre can only contain letters and spaces.")
        if not isbn:
            errors.append("ISBN is required.")

        # Validate publication year
        if not publication_year.isdigit():
            errors.append("Publication year must be a valid number.")
        else:
            pub_year_int = int(publication_year)
            if pub_year_int <= 0:
                errors.append("Publication year must be a positive number.")
            elif pub_year_int > current_year:
                errors.append(f"Publication year cannot be greater than {current_year}.")

        # Validate available copies
        if not available_copies.isdigit() or int(available_copies) < 0:
            errors.append("Available copies must be a non-negative number.")

        # Validate book price
        try:
            price_float = float(book_price)
            if price_float < 0:
                errors.append("Book price must be a positive number.")
        except:
            errors.append("Book price must be a valid number.")

        # Validate image
        if not image:
            errors.append("Book image is required.")

        # If there are errors, show in HTML
        if errors:
            for err in errors:
                messages.error(request, err)
            return render(request, 'add_books.html', {
                'book_name': book_name,
                'author': author,
                'genre': genre,
                'isbn': isbn,
                'publication_year': publication_year,
                'available_copies': available_copies,
                'book_price': book_price,
            })

        # ✅ Save Book
        try:
            book = models.book_model.objects.create(
                book_name=book_name,
                author=author,
                genre=genre,
                isbn=isbn,
                publication_year=pub_year_int,
                available_copies=int(available_copies),
                image=image,
                book_price=price_float
            )
            # Add notification
            notification = models.Notification(
                title="New book added",
                message=f"A new book '{book.book_name}' was added to the app"
            )
            notification.save()
            messages.success(request, f"Book '{book.book_name}' added successfully!")
            return redirect('adminbooklist')

        except IntegrityError:
            messages.error(request, "ISBN already exists.")
            return render(request, 'add_books.html', {
                'book_name': book_name,
                'author': author,
                'genre': genre,
                'isbn': isbn,
                'publication_year': publication_year,
                'available_copies': available_copies,
                'book_price': book_price,
            })

    return render(request, 'add_books.html')
def adminbooklist(request):
    book=models.book_model.objects.all()
    return render(request,'adminbooklist.html',{'user':book})
def adminbookinglist(request):
    bookings = models.Booking.objects.all()  # use clear variable name
    return render(request, 'adminbookinglist.html', {'bookings': bookings})

def adminRentlist(request):
    book=models.Booking.objects.all()
    return render(request,'adminRentlist.html',{'user':book})

def deletebook(request,id):
    book=models.book_model.objects.get(id=id)
    book.delete()
    return redirect('adminbooklist')


def editbook(request, id):
    admin_email = request.session.get('admin')
    if not admin_email:
        return redirect('admin_login')

    book = models.book_model.objects.get(id=id)

    if request.method == 'POST':
        book.book_name = request.POST.get('book_name')
        book.author = request.POST.get('author')
        book.genre = request.POST.get('genre')
        book.isbn = request.POST.get('isbn')
        book.publication_year = request.POST.get('publication_year')
        book.available_copies = request.POST.get('available_copies')
        book.book_price = request.POST.get('book_price')

        # ✅ ADD THIS LINE
        book.status = request.POST.get('status')

        if request.FILES.get('image'):
            book.image = request.FILES.get('image')

        book.save()

        return HttpResponse(
            "<script>alert('Book Update successfully');window.location.href='/adminbooklist/';</script>"
        )

    return render(request, 'editbook.html', {'book': book})
def notificationlist(request):
    notifications = models.Notification.objects.all()
    return render(request,'notification list.html',{'notifications':notifications})


def addwishlist(request, bookid):
    email=request.session.get('email')
    user = models.User.objects.get(email=email)
    book = models.book_model.objects.get(id=bookid)
    models.Wishlist.objects.get_or_create(user=user, book=book)
    return redirect('userbooklist')


def userwishlist(request):
    email=request.session.get('email')
    user = models.User.objects.get(email=email)
    wishlistbooks = models.Wishlist.objects.filter(user=user)
    return render(request, 'userwishlist.html', {'wishlistbooks': wishlistbooks})

def deletewishlist(request,id):
    wishlist=models.Wishlist.objects.get(id=id)
    wishlist.delete()
    return redirect('userwishlist')



from django.core.mail import send_mail
from .models import PasswordResetOTP
import random
from django.contrib import messages

def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")
        try:

            user = models.User.objects.get(email=email)
            userid=user.id

            # Generate 6-digit OTP
            otp = str(random.randint(100000, 999999))

            # Save OTP
            PasswordResetOTP.objects.create(user=user, otp=otp)

            # Send OTP via email
            send_mail(
                subject="OTP for Citizen Card Password Reset",
                message=f"""
Hello,

We received a request to reset the password for your Citizen Card Management System account.

Your One-Time Password (OTP) is: {otp}

This code is valid for the next 10 minutes. Please do not share it with anyone.

If you did not request a password reset, please ignore this email or contact support immediately.

Regards,
Citizen Card Management System Support Team
                """,
                from_email="noreply@citizencard.gov",
                recipient_list=[email],
                fail_silently=False,
                html_message=f"""
                <div style="font-family: 'Segoe UI', Tahoma, sans-serif; max-width: 520px; margin: auto; padding: 25px; border: 1px solid #eee; border-radius: 12px;">
                    
                    <div style="text-align: center; border-bottom: 2px solid #f4f4f4; padding-bottom: 15px;">
                        <h2 style="color: #1f4e79; margin: 0;">
                            Citizen Card Management System
                        </h2>
                    </div>

                    <div style="padding: 20px 0;">
                        <h3 style="color: #333;">Password Reset Request</h3>
                        <p style="color: #555; font-size: 15px; line-height: 1.6;">
                            Dear Citizen,<br><br>
                            We received a request to reset your account password. Please use the One-Time Password (OTP) below to continue.
                        </p>

                        <div style="background-color: #f9fbfd; border: 1px dashed #1f4e79; padding: 20px; text-align: center; margin: 25px 0; border-radius: 8px;">
                            <span style="font-size: 32px; font-weight: bold; letter-spacing: 10px; color: #1f4e79;">
                                {otp}
                            </span>
                        </div>

                        <p style="color: #c0392b; font-size: 13px; font-weight: bold;">
                            ⏳ This OTP will expire in 10 minutes.
                        </p>
                    </div>

                    <div style="background-color: #eef5ff; padding: 15px; border-radius: 6px; border-left: 4px solid #1f4e79;">
                        <p style="margin: 0; font-size: 12px; color: #2c3e50;">
                            <strong>Security Alert:</strong> If you did not request this password reset, please ignore this email or contact our support team immediately.
                        </p>
                    </div>

                    <div style="text-align: center; padding-top: 20px; border-top: 1px solid #eee; margin-top: 25px; color: #999; font-size: 11px;">
                        <p>&copy; 2026 Citizen Card Management System. All rights reserved.</p>
                    </div>
                </div>
                """
            )

            request.session['reset_user_id'] = userid
            messages.success(request, "OTP has been sent to your registered email.")
            return redirect('verify_otp')

        except models.User.DoesNotExist:
            messages.error(request, "Email not registered.")

    return render(request, 'forgot_password.html')

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import PasswordResetOTP, User  # make sure your User import is correct

def verify_otp(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('forgot_password')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('forgot_password')

    if request.method == "POST":
        entered_otp = request.POST.get('otp')
        try:
            # Get latest OTP for this user
            otp_obj = PasswordResetOTP.objects.filter(user=user, otp=entered_otp).latest('created_at')
            
            if otp_obj.is_expired():
                messages.error(request, "OTP expired. Request a new one.")
                return redirect('forgot_password')
            
            # OTP is valid → redirect to reset password
            return redirect('reset_password')

        except PasswordResetOTP.DoesNotExist:
            messages.error(request, "Invalid OTP.")

    return render(request, 'verify_otp.html')

from django.contrib.auth.hashers import make_password

def reset_password(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('forgot_password')
    
    user =models.User.objects.get(id=user_id)

    if request.method == "POST":
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('reset_password')

        user.password = password
        user.save()
        messages.success(request, "Password changed successfully. Login now.")
        return redirect('login')

    return render(request, 'reset_password.html')
from datetime import date
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponse
from . import models
from datetime import date
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponse
from datetime import date
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponse
from datetime import date
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponse

def rent_now(request, book_id):

    if not request.session.get('email'):
        return redirect('user_login')

    user = models.User.objects.get(email=request.session['email'])
    book = get_object_or_404(models.book_model, id=book_id)
    today = date.today()

    # ✅ Check if user already has an active rent
    active_rent = models.Rent.objects.filter(user=user, status='taken').exists()

    if active_rent:
        return HttpResponse('<script>alert("Return your current rented book before renting another.");window.history.back();</script>')

    # booking for this book
    user_booking = models.Booking.objects.filter(book=book, user=user).first()

    # CASE 1: User has booking for today
    if user_booking and user_booking.booking_date == today:

        if book.available_copies <= 0:
            return HttpResponse('<script>alert("No copies available.");window.history.back();</script>')

        models.Rent.objects.create(book=book, user=user)

        book.available_copies -= 1
        book.save()

        user_booking.delete()

        return HttpResponse('<script>alert("Book rented successfully from reservation");window.location.href="/userbooklist/";</script>')


    # CASE 2: User has booking but NOT today
    elif user_booking and user_booking.booking_date != today:

        return HttpResponse('<script>alert("You can only rent this book on your booked date.");window.history.back();</script>')


    # CASE 3: No booking but copies available
    elif book.available_copies > 0:

        models.Rent.objects.create(book=book, user=user)

        book.available_copies -= 1
        book.save()

        return HttpResponse('<script>alert("Book rented successfully");window.location.href="/userbooklist/";</script>')


    # CASE 4: No booking and no copies
    else:
        return HttpResponse('<script>alert("No copies available.");window.history.back();</script>')
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from . import models
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse
from datetime import date
from . import models

from datetime import date
from django.shortcuts import get_object_or_404, render, redirect
from django.http import HttpResponse
from . import models
from datetime import date, timedelta
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from datetime import date, timedelta
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse
from datetime import date, timedelta
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse
from datetime import date, timedelta
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse

def book_now(request, book_id):
    book = get_object_or_404(models.book_model, id=book_id)
    user = models.User.objects.get(email=request.session['email'])

    tomorrow = date.today() + timedelta(days=1)
    max_date = date.today() + timedelta(days=150)

    # ❗ Check if user currently renting this same book
    active_rent = models.Rent.objects.filter(
        user=user,
        book=book,
        status='taken'
    ).exists()

    if active_rent:
        return HttpResponse('<script>alert("You must return this book before booking it again.");window.history.back();</script>')

    if request.method == "POST":
        booking_date_str = request.POST.get('booking_date')

        if not booking_date_str:
            return HttpResponse('<script>alert("Please select a booking date.");window.history.back();</script>')

        booking_date = date.fromisoformat(booking_date_str)

        # Tomorrow validation
        if booking_date < tomorrow:
            return HttpResponse('<script>alert("Booking allowed only from tomorrow onwards.");window.history.back();</script>')

        # 5 month validation
        if booking_date > max_date:
            return HttpResponse('<script>alert("Booking allowed only within 5 months from today.");window.history.back();</script>')

        # Copy check
        if book.available_copies <= 0:
            return HttpResponse('<script>alert("Sorry, no copies available.");window.history.back();</script>')

        # Create booking
        booking = models.Booking(book=book, user=user, booking_date=booking_date)
        booking.save()

        book.available_copies -= 1
        book.save()

        return HttpResponse('<script>alert("Book reserved successfully");window.location.href="/userbooklist/";</script>')

    return render(request, 'book_now.html', {
        'book': book,
        'tomorrow': tomorrow,
        'max_date': max_date
    })
from datetime import date

from datetime import date

def release_past_bookings():
    today = date.today()
    past_bookings = models.Booking.objects.filter(booking_date__lt=today)
    for booking in past_bookings:
        # Increase available copies since the booking expired
        book = booking.book
        book.available_copies += 1
        book.save()

        # Delete the expired booking
        booking.delete()
   
def admin_login(request):
    if request.method=="POST":
        username=request.POST.get('username')
        password=request.POST.get('password')
        if username=="admin" and password=="12345678":
            request.session['admin']=username
            return redirect('admin_home')
        return HttpResponse('invalid username or password')
    return render(request,'adminlogin.html')

def admin_home(request):
    if 'admin'not in request.session:
        return redirect('admin_login')
    return render(request,'adminhome.html')


def payment(request):
    """Create Razorpay order for one-time payment"""
    if 'email' not in request.session:
        return redirect('login')
    
    email = request.session.get('email')
    user = models.User.objects.get(email=email)
    
    # Initialize Razorpay client
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    
    # Create order
    amount = settings.PAYMENT_AMOUNT  # in paise (e.g., 50000 = 500 INR)
    
    order_data = {
        'amount': amount,
        'currency': 'INR',
        'payment_capture': '1'  # Auto capture payment
    }
    
    try:
        order = client.order.create(data=order_data)
        order_id = order['id']
        
        # Save order in database
        payment_obj = models.Payment.objects.create(
            user=user,
            razorpay_order_id=order_id
        )
        
        context = {
            'order_id': order_id,
            'razorpay_key_id': settings.RAZORPAY_KEY_ID,
            'amount': amount,
            'user_email': email,
            'user_name': user.username,
            'user_phone': str(user.phone) if user.phone else '',
        }
        
        return render(request, 'payment.html', context)
    
    except Exception as e:
        return HttpResponse(f'<script>alert("Error: {str(e)}");window.history.back();</script>')


def payment_callback(request):
    """Verify Razorpay payment callback and mark as paid"""
    if request.method == 'POST':
        try:
            # Get payment details from callback
            payment_id = request.POST.get('razorpay_payment_id')
            order_id = request.POST.get('razorpay_order_id')
            signature = request.POST.get('razorpay_signature')
            
            # Verify signature
            message = order_id + '|' + payment_id
            generated_signature = hmac.new(
                settings.RAZORPAY_KEY_SECRET.encode(),
                message.encode(),
                hashlib.sha256
            ).hexdigest()
            
            if generated_signature == signature:
                # Payment verified - update database
                email = request.session.get('email')
                user = models.User.objects.get(email=email)
                
                payment = models.Payment.objects.get(razorpay_order_id=order_id)
                payment.razorpay_payment_id = payment_id
                payment.razorpay_signature = signature
                payment.is_paid = True
                payment.save()
                
                # Update session
                request.session['is_paid'] = True
                
                return HttpResponse('<script>alert("Payment successful!");window.location.href="/home/";</script>')
            else:
                return HttpResponse('<script>alert("Payment failed: Invalid signature");window.history.back();</script>')
        
        except models.Payment.DoesNotExist:
            return HttpResponse('<script>alert("Payment record not found");window.history.back();</script>')
        except Exception as e:
            return HttpResponse(f'<script>alert("Error: {str(e)}");window.history.back();</script>')
    
    return HttpResponse('<script>alert("Invalid request");window.history.back();</script>')

def my_bookings(request):
    release_past_bookings()  
    email = request.session.get('email')
    user = models.User.objects.get(email=email)
    bookings = models.Booking.objects.filter(user=user)
    return render(request,'my_bookings.html', {'bookings': bookings})


def user_rented_books(request):
    if not request.session.get('email'):
        return redirect('user_login')

    user = models.User.objects.get(email=request.session['email'])
    rents = models.Rent.objects.filter(user=user)

    return render(request, 'user_rented_books.html', {'rents': rents})

def admin_rented_books(request):
    if not request.session.get('admin'):
        return redirect('admin_login')

    rents = models.Rent.objects.all()

    return render(request, 'admin_rented_books.html', {'rents': rents})

def update_rent_status(request, rent_id):
    if not request.session.get('admin'):
        return redirect('admin_login')

    rent = models.Rent.objects.get(id=rent_id)

    if rent.status == 'taken':
        rent.status = 'returned'
        rent.book.available_copies += 1
        rent.book.save()
    else:
        rent.status = 'taken'
        rent.book.available_copies -= 1
        rent.book.save()

    rent.save()

    return redirect('admin_rented_books')

from django.shortcuts import render, redirect
from django.contrib import messages
from . import models


def feedback(request):
    if 'email' not in request.session:
        messages.error(request, "Please login first.")
        return redirect('login')

    user = models.User.objects.get(email=request.session['email'])

    if request.method == 'POST':
        message = request.POST.get('message')
        rating = request.POST.get('rating')

        if not message or not rating:
            messages.error(request, "All fields are required.")
            return render(request, 'feedback.html')

        models.Feedback.objects.create(
            user=user,
            message=message,
            rating=rating
        )

        messages.success(request, "Thank you for your feedback!")
        return redirect('feedback')

    return render(request, 'feedback.html')

def feedback_list(request):
    feedbacks = models.Feedback.objects.all().order_by('-created_at')
    return render(request, 'feedback_list.html', {'feedbacks': feedbacks})

