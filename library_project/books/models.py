from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import timedelta

class Category(models.Model):
    """Book categories/genres"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']
    
    def __str__(self):
        return self.name

class Book(models.Model):
    """Enhanced Book model with all features"""
    CONDITION_CHOICES = [
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
    ]
    
    # Basic information
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    
    # Book details
    description = models.TextField()
    isbn = models.CharField(max_length=13, unique=True)
    publication_year = models.IntegerField(null=True, blank=True)
    publisher = models.CharField(max_length=200, blank=True)
    pages = models.IntegerField(null=True, blank=True)
    language = models.CharField(max_length=50, default='English')
    
    # Categories and classification
    categories = models.ManyToManyField(Category, related_name='books', blank=True)
    
    # Book cover
    cover_image = models.ImageField(upload_to='book_covers/', null=True, blank=True)
    
    # Status and condition
    is_available = models.BooleanField(default=True)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    total_copies = models.IntegerField(default=1)
    available_copies = models.IntegerField(default=1)
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def average_rating(self):
        """Calculate average rating"""
        ratings = self.reviews.all()
        if ratings:
            return sum(r.rating for r in ratings) / len(ratings)
        return 0
    
    def total_reviews(self):
        """Count total reviews"""
        return self.reviews.count()

class UserProfile(models.Model):
    """Extended user profile for library members"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    membership_date = models.DateField(auto_now_add=True)
    is_active_member = models.BooleanField(default=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    bio = models.TextField(blank=True, max_length=500)
    
    # Preferences
    favorite_genres = models.ManyToManyField(Category, related_name='favorite_users', blank=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def books_borrowed_count(self):
        """Count currently borrowed books"""
        return self.user.borrowings.filter(return_date__isnull=True).count()
    
    def overdue_books_count(self):
        """Count overdue books"""
        return self.user.borrowings.filter(
            return_date__isnull=True,
            due_date__lt=timezone.now()
        ).count()

class BorrowRecord(models.Model):
    """Track book borrowing"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrowings')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrowings')
    borrow_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    return_date = models.DateTimeField(null=True, blank=True)
    
    # Fine management
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fine_paid = models.BooleanField(default=False)
    
    # Notes
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-borrow_date']
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title}"
    
    def is_overdue(self):
        """Check if book is overdue"""
        if self.return_date:
            return False
        return timezone.now() > self.due_date
    
    def days_overdue(self):
        """Calculate days overdue"""
        if not self.is_overdue():
            return 0
        return (timezone.now() - self.due_date).days
    
    def calculate_fine(self, daily_rate=1.00):
        """Calculate fine for overdue books"""
        if self.is_overdue():
            self.fine_amount = self.days_overdue() * daily_rate
            self.save()
        return self.fine_amount

class Review(models.Model):
    """Book reviews and ratings"""
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(max_length=200)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    helpful_count = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['book', 'user']  # One review per user per book
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title} ({self.rating}★)"

class Wishlist(models.Model):
    """User's wishlist/favorites"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='wishlisted_by')
    added_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'book']
        ordering = ['-added_date']
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title}"

class ReadingProgress(models.Model):
    """Track user's reading progress"""
    STATUS_CHOICES = [
        ('want_to_read', 'Want to Read'),
        ('currently_reading', 'Currently Reading'),
        ('finished', 'Finished'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reading_progress')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reading_progress')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    progress_percentage = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    started_date = models.DateField(null=True, blank=True)
    finished_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['user', 'book']
        ordering = ['-started_date']
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title} ({self.status})"

class Reservation(models.Model):
    """Book reservation system"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reservations')
    reservation_date = models.DateTimeField(auto_now_add=True)
    expiry_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    notified = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['reservation_date']
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title}"
    
    def is_expired(self):
        """Check if reservation has expired"""
        return timezone.now() > self.expiry_date

class Notification(models.Model):
    """User notifications"""
    NOTIFICATION_TYPES = [
        ('due_soon', 'Book Due Soon'),
        ('overdue', 'Book Overdue'),
        ('available', 'Reserved Book Available'),
        ('new_book', 'New Book Added'),
        ('review', 'New Review on Your Book'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    related_book = models.ForeignKey(Book, on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"