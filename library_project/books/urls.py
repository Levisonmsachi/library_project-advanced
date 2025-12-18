from django.urls import path
from django.contrib.auth import views as auth_views
from .views import (
    HomeView, BookListView, BookDetailView, BookCreateView, BookUpdateView,
    ContactView, BookRegistrationView, UserRegisterView, UserProfileView,
    UserProfileUpdateView, DashboardView, CategoryListView, CategoryDetailView,
    borrow_book, return_book, add_review, toggle_wishlist, update_reading_progress
)

urlpatterns = [
    # Home
    path('', HomeView.as_view(), name='home'),
    
    # Books
    path('books/', BookListView.as_view(), name='book_list'),
    path('books/<int:pk>/', BookDetailView.as_view(), name='book_detail'),
    path('books/add/', BookCreateView.as_view(), name='add_book'),
    path('books/<int:pk>/edit/', BookUpdateView.as_view(), name='edit_book'),
    path('books/register/', BookRegistrationView.as_view(), name='register_book'),
    
    # Categories
    path('categories/', CategoryListView.as_view(), name='category_list'),
    path('categories/<int:pk>/', CategoryDetailView.as_view(), name='category_detail'),
    
    # User Authentication
    path('register/', UserRegisterView.as_view(), name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='books/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # User Profile
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('profile/edit/', UserProfileUpdateView.as_view(), name='profile_edit'),
    
    # Borrowing
    path('books/<int:pk>/borrow/', borrow_book, name='borrow_book'),
    path('borrow/<int:pk>/return/', return_book, name='return_book'),
    
    # Reviews
    path('books/<int:pk>/review/', add_review, name='add_review'),
    
    # Wishlist
    path('books/<int:pk>/wishlist/', toggle_wishlist, name='toggle_wishlist'),
    
    # Reading Progress
    path('books/<int:pk>/progress/', update_reading_progress, name='update_progress'),
    
    # Dashboard
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    
    # Contact
    path('contact/', ContactView.as_view(), name='contact'),
]