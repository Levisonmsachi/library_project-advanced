from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from books.models import Book, Category, UserProfile, Review, BorrowRecord
from django.utils import timezone
from datetime import timedelta
import random


class Command(BaseCommand):
    help = 'Creates sample data for the library system'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating sample data...')
        
        # Create categories
        categories_data = [
            ('Fiction', 'Fictional stories and novels'),
            ('Non-Fiction', 'Real-life stories and facts'),
            ('Science', 'Scientific books and research'),
            ('History', 'Historical events and biographies'),
            ('Technology', 'Computer science and technology'),
            ('Philosophy', 'Philosophical thoughts and ideas'),
            ('Mystery', 'Mystery and thriller novels'),
            ('Romance', 'Romantic stories'),
            ('Fantasy', 'Fantasy and magical worlds'),
            ('Biography', 'Life stories of famous people'),
        ]
        
        categories = []
        for name, desc in categories_data:
            cat, created = Category.objects.get_or_create(
                name=name,
                defaults={'description': desc}
            )
            categories.append(cat)
            if created:
                self.stdout.write(f'Created category: {name}')
        
        # Create sample books
        books_data = [
            ('The Great Gatsby', 'F. Scott Fitzgerald', 'A classic American novel', '9780743273565', 1925, 'Fiction'),
            ('To Kill a Mockingbird', 'Harper Lee', 'A gripping tale of racial injustice', '9780061120084', 1960, 'Fiction'),
            ('1984', 'George Orwell', 'Dystopian social science fiction', '9780451524935', 1949, 'Fiction'),
            ('Pride and Prejudice', 'Jane Austen', 'A romantic novel of manners', '9780141439518', 1813, 'Romance'),
            ('The Hobbit', 'J.R.R. Tolkien', 'A fantasy adventure', '9780547928227', 1937, 'Fantasy'),
            ('Harry Potter and the Sorcerer\'s Stone', 'J.K. Rowling', 'The beginning of a magical journey', '9780590353427', 1997, 'Fantasy'),
            ('The Da Vinci Code', 'Dan Brown', 'A mystery thriller', '9780307474278', 2003, 'Mystery'),
            ('Sapiens', 'Yuval Noah Harari', 'A brief history of humankind', '9780062316097', 2011, 'History'),
            ('Educated', 'Tara Westover', 'A memoir about education', '9780399590504', 2018, 'Biography'),
            ('Becoming', 'Michelle Obama', 'Memoir of former First Lady', '9781524763138', 2018, 'Biography'),
            ('The Alchemist', 'Paulo Coelho', 'A philosophical novel', '9780062315007', 1988, 'Philosophy'),
            ('Steve Jobs', 'Walter Isaacson', 'Biography of Apple founder', '9781451648539', 2011, 'Biography'),
            ('The Lean Startup', 'Eric Ries', 'Entrepreneurship guide', '9780307887894', 2011, 'Technology'),
            ('Clean Code', 'Robert C. Martin', 'A handbook of agile software craftsmanship', '9780132350884', 2008, 'Technology'),
            ('The Pragmatic Programmer', 'Andrew Hunt', 'Your journey to mastery', '9780135957059', 1999, 'Technology'),
        ]
        
        books = []
        for title, author, desc, isbn, year, cat_name in books_data:
            book, created = Book.objects.get_or_create(
                isbn=isbn,
                defaults={
                    'title': title,
                    'author': author,
                    'description': desc,
                    'publication_year': year,
                    'total_copies': random.randint(2, 5),
                    'available_copies': random.randint(1, 3),
                    'condition': random.choice(['excellent', 'good', 'fair']),
                }
            )
            if created:
                # Add category
                category = Category.objects.get(name=cat_name)
                book.categories.add(category)
                books.append(book)
                self.stdout.write(f'Created book: {title}')
        
        # Create sample users
        users_data = [
            ('john_doe', 'john@example.com', 'John', 'Doe'),
            ('jane_smith', 'jane@example.com', 'Jane', 'Smith'),
            ('bob_wilson', 'bob@example.com', 'Bob', 'Wilson'),
            ('alice_brown', 'alice@example.com', 'Alice', 'Brown'),
            ('charlie_davis', 'charlie@example.com', 'Charlie', 'Davis'),
        ]
        
        users = []
        for username, email, first, last in users_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first,
                    'last_name': last,
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                # Create profile
                UserProfile.objects.get_or_create(user=user)
                users.append(user)
                self.stdout.write(f'Created user: {username}')
        
        # Create sample reviews
        if books and users:
            for _ in range(15):
                user = random.choice(users)
                book = random.choice(books)
                
                Review.objects.get_or_create(
                    user=user,
                    book=book,
                    defaults={
                        'rating': random.randint(3, 5),
                        'title': f'Great book!',
                        'comment': 'This is an excellent book. Highly recommended!',
                    }
                )
        
        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))