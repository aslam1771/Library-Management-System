from django.urls import path
from .import views
urlpatterns =[
    path('',views.index,name='index'),

    path('registration/',views.registration,name='registration'),
    path('login/',views.login,name="login"),
    path('logout/',views.logout,name="logout"),
    path('home/',views.home,name="home"),
    path('user_profile/',views.user_profile,name="user_profile"),
    path('user_editprofile/',views.user_editprofile,name="user_editprofile"),

    path('userbooklist/',views.userbooklist,name="userbooklist"),
    path('rent_now/<int:book_id>/',views.rent_now,name="rent_now"),
    path('book_now/<int:book_id>/',views.book_now,name="book_now"),

    #path('adminlogin/',views.adminlogin,name="adminlogin"),
    #path('adminhome/',views.adminhome,name="adminhome"),

    path('userlist/',views.userlist,name="userlist"),
    path('deleteuser/<int:id>/',views.deleteuser,name="deleteuser"),

  
    path('add_books/',views.add_books,name="add_books"),
    path('adminbooklist/',views.adminbooklist,name="adminbooklist"),
    path('deletebook/<int:id>/',views.deletebook,name="deletebook"),
    path('editbook/<int:id>/',views.editbook,name="editbook"),


    path('addwishlist/<int:bookid>/', views.addwishlist, name='addwishlist'),
    path('userwishlist/', views.userwishlist, name='userwishlist'),
    path('deletewishlist/<int:id>/',views.deletewishlist,name="deletewishlist"),

    path('notificationlist/',views.notificationlist,name="notificatonlist"),

    path('changepassword/', views.changepassword, name='changepassword'),

    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('reset-password/', views.reset_password, name='reset_password'),

    path('adminlogin/',views.admin_login,name="admin_login"),
    path('adminhome/',views.admin_home,name="admin_home"),

    path('adminbookinglist/',views.adminbookinglist,name="adminbookinglist"),
    
    path('payment/', views.payment, name='payment'),
    path('payment-callback/', views.payment_callback, name='payment_callback'),

    path('my_bookings/', views.my_bookings, name='my_bookings'),

    path('rent_now/<int:book_id>/', views.rent_now, name='rent_now'),

    path('user_rented_books/', views.user_rented_books, name='user_rented_books'),
path('feedback_list/', views.feedback_list, name='feedback_list'),
    path('admin_rented_books/', views.admin_rented_books, name='admin_rented_books'),
    path('feedback/', views.feedback, name='feedback'),
    path('update_rent_status/<int:rent_id>/', views.update_rent_status, name='update_rent_status'),
  path('release-past-bookings/', views.release_past_bookings, name='release_past_bookings'),

]