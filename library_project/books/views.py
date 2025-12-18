from django.views.generic import TemplateView, ListView, DetailView, FormView, CreateView, UpdateView, DeleteView
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.db.models import Q, Avg, Count
from django.utils import timezone
from django.contrib import messages
from datetime import timedelta
from .models import (Book, Category, Review, UserProfile, BorrowRecord, 
                     Wishlist, ReadingProgress, Reservation, Notification)
from .forms import (ContactForm, BookSearchForm, BookRegistrationForm, BookModelForm,
                    UserRegistrationForm, UserProfileForm, ReviewForm, BorrowBookForm,
                    ReadingProgressForm, CategoryForm)


class HomeView(TemplateView):
    """Enhanced home page with statistics"""
    template_name = 'books/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Statistics
        context['total_books'] = Book.objects.count()
        context['available_books'] = Book.objects.filter(available_copies__gt=0).count()
        context['total_members'] = UserProfile.objects.filter(is_active_member=True).count()
        context['books_borrowed'] = BorrowRecord.objects.filter(return_date__isnull=True).count()
        
        # Featured books (highest rated)
        context['featured_books'] = Book.objects.annotate(
            avg_rating=Avg('reviews__rating')
        ).order_by('-avg_rating')[:6]
        
        # Recent additions
        context['recent_books'] = Book.objects.order_by('-created_at')[:6]
        
        # Popular categories
        context['popular_categories'] = Category.objects.annotate(
            book_count=Count('books')
        ).order_by('-book_count')[:8]
        
        # User-specific data
        if self.request.user.is_authenticated:
            # Ensure user has a profile
            UserProfile.objects.get_or_create(user=self.request.user)
            
            context['user_borrowed'] = BorrowRecord.objects.filter(
                user=self.request.user,
                return_date__isnull=True
            ).count()
            context['user_wishlist'] = Wishlist.objects.filter(user=self.request.user).count()
            context['unread_notifications'] = Notification.objects.filter(
                user=self.request.user,
                is_read=False
            ).count()
        
        return context


class BookListView(ListView):
    """Enhanced book list with advanced filtering"""
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    paginate_by = 12
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = BookSearchForm(self.request.GET or None)
        context['categories'] = Category.objects.all()
        return context
    
    def get_queryset(self):
        queryset = Book.objects.annotate(
            avg_rating=Avg('reviews__rating'),
            review_count=Count('reviews')
        )
        
        # Search
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | 
                Q(author__icontains=search) |
                Q(isbn__icontains=search) |
                Q(description__icontains=search)
            )
        
        # Category filter
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(categories__id=category)
        
        # Availability filter
        status = self.request.GET.get('status')
        if status == 'available':
            queryset = queryset.filter(available_copies__gt=0)
        elif status == 'checked_out':
            queryset = queryset.filter(available_copies=0)
        
        # Rating filter
        min_rating = self.request.GET.get('min_rating')
        if min_rating:
            queryset = queryset.filter(avg_rating__gte=float(min_rating))
        
        # Sorting
        sort_by = self.request.GET.get('sort_by', 'title')
        if sort_by == 'rating':
            queryset = queryset.order_by('-avg_rating')
        elif sort_by == 'oldest':
            queryset = queryset.order_by('created_at')
        else:
            queryset = queryset.order_by(sort_by)
        
        return queryset.distinct()


class BookDetailView(DetailView):
    """Enhanced book detail with reviews and recommendations"""
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        book = self.object
        
        # Reviews
        context['reviews'] = book.reviews.all()[:10]
        context['average_rating'] = book.average_rating()
        context['total_reviews'] = book.total_reviews()
        
        # User-specific data
        if self.request.user.is_authenticated:
            context['user_review'] = book.reviews.filter(user=self.request.user).first()
            context['in_wishlist'] = Wishlist.objects.filter(
                user=self.request.user, book=book
            ).exists()
            context['reading_progress'] = ReadingProgress.objects.filter(
                user=self.request.user, book=book
            ).first()
            context['has_borrowed'] = BorrowRecord.objects.filter(
                user=self.request.user, book=book, return_date__isnull=True
            ).exists()
        
        # Similar books (same categories)
        context['similar_books'] = Book.objects.filter(
            categories__in=book.categories.all()
        ).exclude(id=book.id).distinct()[:6]
        
        return context


class BookCreateView(LoginRequiredMixin, CreateView):
    """Create new book (admin/staff only)"""
    model = Book
    form_class = BookModelForm
    template_name = 'books/book_create.html'
    success_url = reverse_lazy('book_list')
    
    def form_valid(self, form):
        messages.success(self.request, f'Book "{form.instance.title}" created successfully!')
        return super().form_valid(form)


class BookUpdateView(LoginRequiredMixin, UpdateView):
    """Update book details"""
    model = Book
    form_class = BookModelForm
    template_name = 'books/book_update.html'
    success_url = reverse_lazy('book_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Book updated successfully!')
        return super().form_valid(form)


class UserRegisterView(CreateView):
    """User registration"""
    form_class = UserRegistrationForm
    template_name = 'books/register.html'
    success_url = reverse_lazy('home')
    
    def form_valid(self, form):
        user = form.save()
        # Create user profile
        UserProfile.objects.create(user=user)
        # Log the user in
        login(self.request, user)
        messages.success(self.request, 'Welcome! Your account has been created.')
        return super().form_valid(form)


class UserProfileView(LoginRequiredMixin, TemplateView):
    """User profile dashboard"""
    template_name = 'books/profile.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Profile - create if doesn't exist
        profile, created = UserProfile.objects.get_or_create(user=user)
        context['profile'] = profile
        
        # Borrowed books
        context['current_borrows'] = BorrowRecord.objects.filter(
            user=user, return_date__isnull=True
        )
        context['borrow_history'] = BorrowRecord.objects.filter(
            user=user, return_date__isnull=False
        ).order_by('-return_date')[:10]
        
        # Wishlist
        context['wishlist'] = Wishlist.objects.filter(user=user)
        
        # Reading progress
        context['currently_reading'] = ReadingProgress.objects.filter(
            user=user, status='currently_reading'
        )
        context['finished_books'] = ReadingProgress.objects.filter(
            user=user, status='finished'
        ).order_by('-finished_date')[:10]
        
        # Reviews
        context['user_reviews'] = Review.objects.filter(user=user).order_by('-created_at')[:10]
        
        # Statistics
        context['total_borrowed'] = BorrowRecord.objects.filter(user=user).count()
        context['books_read'] = ReadingProgress.objects.filter(user=user, status='finished').count()
        context['reviews_written'] = Review.objects.filter(user=user).count()
        
        return context


class UserProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Update user profile"""
    model = UserProfile
    form_class = UserProfileForm
    template_name = 'books/profile_update.html'
    success_url = reverse_lazy('profile')
    
    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile
    
    def form_valid(self, form):
        messages.success(self.request, 'Profile updated successfully!')
        return super().form_valid(form)


@login_required
def borrow_book(request, pk):
    """Borrow a book"""
    book = get_object_or_404(Book, pk=pk)
    
    # Check if book is available
    if book.available_copies <= 0:
        messages.error(request, 'This book is currently not available.')
        return redirect('book_detail', pk=pk)
    
    # Check if user already has this book
    if BorrowRecord.objects.filter(user=request.user, book=book, return_date__isnull=True).exists():
        messages.error(request, 'You already have this book borrowed.')
        return redirect('book_detail', pk=pk)
    
    # Check borrowing limit
    current_borrows = BorrowRecord.objects.filter(user=request.user, return_date__isnull=True).count()
    if current_borrows >= 5:  # MAX_BOOKS_PER_USER
        messages.error(request, 'You have reached the maximum borrowing limit (5 books).')
        return redirect('book_detail', pk=pk)
    
    if request.method == 'POST':
        form = BorrowBookForm(request.POST)
        if form.is_valid():
            borrow = form.save(commit=False)
            borrow.user = request.user
            borrow.book = book
            if not borrow.due_date:
                borrow.due_date = timezone.now() + timedelta(days=14)
            borrow.save()
            
            # Update book availability
            book.available_copies -= 1
            if book.available_copies == 0:
                book.is_available = False
            book.save()
            
            messages.success(request, f'You have successfully borrowed "{book.title}"!')
            return redirect('profile')
    else:
        initial_due_date = timezone.now() + timedelta(days=14)
        form = BorrowBookForm(initial={'due_date': initial_due_date.date()})
    
    return render(request, 'books/borrow_book.html', {'form': form, 'book': book})


@login_required
def return_book(request, pk):
    """Return a borrowed book"""
    borrow = get_object_or_404(BorrowRecord, pk=pk, user=request.user, return_date__isnull=True)
    
    borrow.return_date = timezone.now()
    borrow.calculate_fine()
    borrow.save()
    
    # Update book availability
    book = borrow.book
    book.available_copies += 1
    book.is_available = True
    book.save()
    
    if borrow.fine_amount > 0:
        messages.warning(request, f'Book returned. You have a fine of ${borrow.fine_amount}.')
    else:
        messages.success(request, 'Book returned successfully!')
    
    return redirect('profile')


@login_required
def add_review(request, pk):
    """Add or update book review"""
    book = get_object_or_404(Book, pk=pk)
    
    # Check if user already reviewed
    review = Review.objects.filter(user=request.user, book=book).first()
    
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.book = book
            review.save()
            messages.success(request, 'Review submitted successfully!')
            return redirect('book_detail', pk=pk)
    else:
        form = ReviewForm(instance=review)
    
    return render(request, 'books/add_review.html', {'form': form, 'book': book})


@login_required
def toggle_wishlist(request, pk):
    """Add/remove book from wishlist"""
    book = get_object_or_404(Book, pk=pk)
    wishlist_item = Wishlist.objects.filter(user=request.user, book=book).first()
    
    if wishlist_item:
        wishlist_item.delete()
        messages.success(request, 'Removed from wishlist.')
    else:
        Wishlist.objects.create(user=request.user, book=book)
        messages.success(request, 'Added to wishlist!')
    
    return redirect('book_detail', pk=pk)


@login_required
def update_reading_progress(request, pk):
    """Update reading progress"""
    book = get_object_or_404(Book, pk=pk)
    progress = ReadingProgress.objects.filter(user=request.user, book=book).first()
    
    if request.method == 'POST':
        form = ReadingProgressForm(request.POST, instance=progress)
        if form.is_valid():
            progress = form.save(commit=False)
            progress.user = request.user
            progress.book = book
            progress.save()
            messages.success(request, 'Reading progress updated!')
            return redirect('book_detail', pk=pk)
    else:
        form = ReadingProgressForm(instance=progress)
    
    return render(request, 'books/reading_progress.html', {'form': form, 'book': book})


class DashboardView(LoginRequiredMixin, TemplateView):
    """Admin dashboard with analytics"""
    template_name = 'books/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Overall statistics
        context['total_books'] = Book.objects.count()
        context['total_users'] = UserProfile.objects.count()
        context['active_borrows'] = BorrowRecord.objects.filter(return_date__isnull=True).count()
        context['overdue_books'] = BorrowRecord.objects.filter(
            return_date__isnull=True,
            due_date__lt=timezone.now()
        ).count()
        
        # Most borrowed books
        context['popular_books'] = Book.objects.annotate(
            borrow_count=Count('borrowings')
        ).order_by('-borrow_count')[:10]
        
        # Most active users
        context['active_users'] = UserProfile.objects.annotate(
            borrow_count=Count('user__borrowings')
        ).order_by('-borrow_count')[:10]
        
        # Recent activities
        context['recent_borrows'] = BorrowRecord.objects.order_by('-borrow_date')[:10]
        context['recent_reviews'] = Review.objects.order_by('-created_at')[:10]
        
        return context


class CategoryListView(ListView):
    """List all categories"""
    model = Category
    template_name = 'books/category_list.html'
    context_object_name = 'categories'
    
    def get_queryset(self):
        return Category.objects.annotate(book_count=Count('books')).order_by('name')


class CategoryDetailView(DetailView):
    """Category detail with books"""
    model = Category
    template_name = 'books/category_detail.html'
    context_object_name = 'category'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['books'] = self.object.books.all()
        return context


class ContactView(FormView):
    template_name = 'books/contact.html'
    form_class = ContactForm
    success_url = reverse_lazy('home')
    
    def form_valid(self, form):
        # In production: Send email
        print(f"Contact from: {form.cleaned_data['name']}")
        print(f"Email: {form.cleaned_data['email']}")
        print(f"Message: {form.cleaned_data['message']}")
        messages.success(self.request, 'Thank you for contacting us!')
        return super().form_valid(form)


class BookRegistrationView(FormView):
    template_name = 'books/book_registration.html'
    form_class = BookRegistrationForm
    success_url = reverse_lazy('book_list')
    
    def form_valid(self, form):
        title = form.cleaned_data['title']
        author = form.cleaned_data['author']
        isbn = form.cleaned_data['isbn']
        description = form.cleaned_data.get('description', '')
        
        Book.objects.create(
            title=title,
            author=author,
            isbn=isbn,
            description=description,
            is_available=True
        )
        
        messages.success(self.request, f'Book "{title}" registered successfully!')
        return super().form_valid(form)