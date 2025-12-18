from django.contrib import admin
from .models import (Book, Category, UserProfile, BorrowRecord, Review, 
                     Wishlist, ReadingProgress, Reservation, Notification)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'isbn', 'condition', 'available_copies', 'total_copies', 'is_available']
    list_filter = ['is_available', 'condition', 'categories', 'created_at']
    search_fields = ['title', 'author', 'isbn']
    filter_horizontal = ['categories']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'membership_date', 'is_active_member']
    list_filter = ['is_active_member', 'membership_date']
    search_fields = ['user__username', 'user__email', 'phone']
    filter_horizontal = ['favorite_genres']


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ['user', 'book', 'borrow_date', 'due_date', 'return_date', 'fine_amount', 'fine_paid']
    list_filter = ['fine_paid', 'borrow_date', 'due_date']
    search_fields = ['user__username', 'book__title']
    readonly_fields = ['borrow_date']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Highlight overdue books
        return qs


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['book', 'user', 'rating', 'title', 'created_at', 'helpful_count']
    list_filter = ['rating', 'created_at']
    search_fields = ['book__title', 'user__username', 'title']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'book', 'added_date']
    list_filter = ['added_date']
    search_fields = ['user__username', 'book__title']


@admin.register(ReadingProgress)
class ReadingProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'book', 'status', 'progress_percentage', 'started_date', 'finished_date']
    list_filter = ['status', 'started_date', 'finished_date']
    search_fields = ['user__username', 'book__title']


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['user', 'book', 'reservation_date', 'expiry_date', 'is_active', 'notified']
    list_filter = ['is_active', 'notified', 'reservation_date']
    search_fields = ['user__username', 'book__title']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['user__username', 'title', 'message']
    readonly_fields = ['created_at']