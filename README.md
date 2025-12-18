# 📚 Modern Library Management System

A comprehensive, Google-level awesome library management system built with Django. This system provides a complete solution for managing books, users, borrowing, reviews, and much more.

## ✨ Features

### 📖 Book Management
- **Comprehensive Book Catalog** - Store detailed information about books including title, author, ISBN, publication year, publisher, pages, language, and condition
- **Book Categories** - Organize books by genres and topics
- **Book Cover Images** - Upload and display book cover images
- **Multiple Copies** - Track total and available copies of each book
- **Advanced Search & Filtering** - Search by title, author, ISBN, category, rating, and availability
- **Book Ratings & Reviews** - Users can rate and review books

### 👥 User Management
- **User Authentication** - Secure registration and login system
- **User Profiles** - Extended profiles with phone, address, bio, profile picture, and favorite genres
- **Membership Tracking** - Track membership dates and active status

### 📚 Borrowing System
- **Book Checkout** - Users can borrow available books
- **Due Date Management** - Automatic due date calculation (14 days default)
- **Return Processing** - Easy book return with automatic availability updates
- **Borrowing Limits** - Maximum 5 books per user
- **Overdue Tracking** - Automatic detection of overdue books
- **Fine Calculation** - Automatic fine calculation for overdue books ($1/day)
- **Borrowing History** - Complete history of all borrowings

### ⭐ Review & Rating System
- **Book Reviews** - Users can write detailed reviews with ratings (1-5 stars)
- **Average Ratings** - Automatic calculation of average book ratings
- **Review Management** - One review per user per book
- **Helpful Count** - Track helpful reviews

### 💝 Wishlist & Reading Progress
- **Wishlist** - Save books to read later
- **Reading Status** - Track books as "Want to Read", "Currently Reading", or "Finished"
- **Progress Tracking** - Track reading progress percentage
- **Reading Notes** - Add personal notes about books

### 🔔 Notifications
- **Due Date Reminders** - Notifications for books due soon
- **Overdue Alerts** - Notifications for overdue books
- **Reservation Alerts** - Notifications when reserved books become available
- **New Book Notifications** - Alerts for new additions to the library

### 📊 Dashboard & Analytics
- **Admin Dashboard** - Comprehensive statistics and analytics
- **Popular Books** - Track most borrowed books
- **Active Users** - Monitor most active library members
- **Recent Activities** - View recent borrows and reviews
- **Overdue Reports** - Track overdue books and fines

### 🎨 Modern UI/UX
- **Responsive Design** - Works perfectly on desktop, tablet, and mobile
- **Beautiful Gradient Design** - Modern purple gradient theme
- **Material Icons** - Google Material Design icons throughout
- **Smooth Animations** - Polished transitions and hover effects
- **Dark Mode Ready** - CSS variables for easy theme switching

## 🚀 Installation

### Prerequisites
- Python 3.10+
- pip
- Virtual environment (recommended)

### Setup Instructions

1. **Navigate to the project directory**
```bash
cd library_project
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run migrations**
```bash
python manage.py makemigrations
python manage.py migrate
```

4. **Create a superuser (admin)**
```bash
python manage.py createsuperuser
```

5. **Create sample data (optional)**
```bash
python manage.py create_sample_data
```

6. **Run the development server**
```bash
python manage.py runserver
```

7. **Access the application**
- Main site: http://localhost:8000/
- Admin panel: http://localhost:8000/admin/

## 📁 Project Structure

```
library_project/
├── books/                      # Main app
│   ├── management/
│   │   └── commands/
│   │       └── create_sample_data.py
│   ├── migrations/
│   ├── static/
│   │   └── books/
│   │       └── css/
│   │           └── style.css   # Main stylesheet
│   ├── templates/
│   │   └── books/              # All HTML templates
│   ├── admin.py                # Admin configuration
│   ├── forms.py                # All forms
│   ├── models.py               # Database models
│   ├── urls.py                 # URL routing
│   └── views.py                # View logic
├── library_project/            # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── media/                      # User uploaded files
├── db.sqlite3                  # SQLite database
└── manage.py
```

## 🗃️ Database Models

### Core Models
- **Book** - Main book information with categories, cover images, and availability
- **Category** - Book categories/genres
- **UserProfile** - Extended user information
- **BorrowRecord** - Track book borrowings with due dates and fines
- **Review** - Book reviews and ratings
- **Wishlist** - User's favorite books
- **ReadingProgress** - Track reading status and progress
- **Reservation** - Book reservation system
- **Notification** - User notifications

## 🎯 Key Features Explained

### Borrowing System
- Users can borrow up to 5 books simultaneously
- Default borrowing period: 14 days
- Automatic fine calculation: $1 per day for overdue books
- Books automatically marked as unavailable when all copies are borrowed

### Rating System
- 1-5 star ratings
- One review per user per book
- Automatic average rating calculation
- Reviews include title and detailed comments

### Search & Filter
- Full-text search across title, author, ISBN, and description
- Filter by category, availability, and minimum rating
- Sort by title, author, date added, or rating

## 🔐 User Roles

### Regular Users
- Browse and search books
- Borrow and return books
- Write reviews and ratings
- Manage wishlist and reading progress
- View borrowing history

### Admin/Staff
- All user permissions
- Add, edit, and delete books
- Manage categories
- View dashboard and analytics
- Manage user accounts
- Track overdue books and fines

## 🎨 Customization

### Theme Colors
Edit CSS variables in `books/static/books/css/style.css`:
```css
:root {
    --primary-start: #667eea;
    --primary-end: #764ba2;
    /* ... more variables */
}
```

### Borrowing Settings
Edit in `library_project/settings.py`:
```python
DEFAULT_BORROW_DAYS = 14
DAILY_FINE_RATE = 1.00
MAX_BOOKS_PER_USER = 5
```

## 📧 Email Configuration

For production, configure email settings in `settings.py`:
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-password'
```

## 🚀 Deployment

### Production Checklist
1. Set `DEBUG = False` in settings.py
2. Configure `ALLOWED_HOSTS`
3. Set up proper database (PostgreSQL recommended)
4. Configure static files serving
5. Set up media files storage
6. Configure email backend
7. Use environment variables for secrets
8. Set up HTTPS
9. Configure CSRF and security settings

## 📞 Contact Information

**LEVVIE-LIVVIE** - Modern Library Manager

- **Phone:** +265887071763
- **Email:** [levisonmsachi03@gmail.com](mailto:levisonmsachi03@gmail.com)

For inquiries, support, or feedback about the library system, feel free to reach out!

## 🤝 Contributing

This is a complete, production-ready library management system. Feel free to:
- Add new features
- Improve existing functionality
- Fix bugs
- Enhance UI/UX
- Add tests

## 📝 License

This project is open source and available for educational and commercial use.

## 🎉 Credits

Built with:
- Django 5.2.7
- Python 3.14
- Material Design Icons
- Inter Font Family
- Modern CSS with CSS Variables

**Developed by: LEVVIE-LIVVIE**

---

**Enjoy your Google-level awesome library management system! 📚✨**
