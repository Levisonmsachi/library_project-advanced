from django import forms
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Book, Review, UserProfile, BorrowRecord, Category, ReadingProgress

class ContactForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    message = forms.CharField(widget=forms.Textarea)


class BookSearchForm(forms.Form):
    search = forms.CharField(
        max_length=100,
        required=False,
        label="Search Books",
        widget=forms.TextInput(attrs={
            'placeholder': 'Search by title, author, ISBN...',
            'class': 'search-input'
        })
    )
    
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="All Categories",
        label="Category"
    )
    
    status = forms.ChoiceField(
        choices=[
            ('', 'All Books'),
            ('available', 'Available Only'),
            ('checked_out', 'Checked Out')
        ],
        required=False,
        label="Availability"
    )
    
    min_rating = forms.ChoiceField(
        choices=[
            ('', 'Any Rating'),
            ('4', '4+ Stars'),
            ('3', '3+ Stars'),
            ('2', '2+ Stars'),
        ],
        required=False,
        label="Minimum Rating"
    )
    
    sort_by = forms.ChoiceField(
        choices=[
            ('title', 'Title A-Z'),
            ('-title', 'Title Z-A'),
            ('author', 'Author A-Z'),
            ('-created_at', 'Newest First'),
            ('oldest', 'Oldest First'),
            ('rating', 'Highest Rated'),
        ],
        required=False,
        label="Sort By",
        initial='title'
    )


class BookRegistrationForm(forms.Form):
    title = forms.CharField(max_length=200, label="Book Title")
    author = forms.CharField(max_length=100, label="Author Name")
    isbn = forms.CharField(max_length=13, label="ISBN (13 digits)")
    description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        label="Book Description",
        required=False
    )
    
    publication_year = forms.IntegerField(
        label="Publication Year",
        validators=[
            MinValueValidator(1000),
            MaxValueValidator(2025)
        ]
    )

    def clean_title(self):
        title = self.cleaned_data.get('title')
        
        if len(title.strip()) < 3:
            raise forms.ValidationError("Title must be at least 3 characters.")
        
        offensive_words = ['badword1', 'badword2', 'hate']
        for word in offensive_words:
            if word in title.lower():
                raise forms.ValidationError("Title contains inappropriate language.")
        
        if not title[0].isupper():
            raise forms.ValidationError("Title must start with a capital letter.")
        
        return title

    def clean_isbn(self):
        isbn = self.cleaned_data.get('isbn')
        
        if len(isbn) != 13:
            raise forms.ValidationError("ISBN must be exactly 13 digits.")
        
        if not isbn.isdigit():
            raise forms.ValidationError("ISBN must contain only numbers.")
        
        from .models import Book
        if Book.objects.filter(isbn=isbn).exists():
            raise forms.ValidationError("A book with this ISBN already exists.")
        
        return isbn
    
    def clean(self):
        cleaned_data = super().clean()
        
        title = cleaned_data.get('title')
        year = cleaned_data.get('publication_year')
        
        if title and year:
            classic_books = ['Romeo and Juliet', 'Hamlet', 'Macbeth']
            if any(book.lower() in title.lower() for book in classic_books):
                if year > 1900:
                    raise forms.ValidationError(
                        f"'{title}' is a classic work. Publication year seems incorrect."
                    )
            
            future_words = ['future', 'tomorrow', 'next', 'AI', 'robot']
            if any(word in title.lower() for word in future_words):
                if year < 2000:
                    raise forms.ValidationError(
                        "This title suggests a modern/future theme, but publication year is old."
                    )
        
        return cleaned_data


class BookModelForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'description', 'isbn', 'publication_year', 
                  'publisher', 'pages', 'language', 'categories', 'cover_image',
                  'condition', 'total_copies', 'available_copies']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'categories': forms.CheckboxSelectMultiple(),
        }
        
    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title.strip()) < 3:
            raise forms.ValidationError("Title must be at least 3 characters.")
        return title
    
    def clean_isbn(self):
        isbn = self.cleaned_data.get('isbn')
        if Book.objects.filter(isbn=isbn).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("A book with this ISBN already exists.")
        return isbn
    
    def clean(self):
        cleaned_data = super().clean()
        total = cleaned_data.get('total_copies')
        available = cleaned_data.get('available_copies')
        
        if total and available and available > total:
            raise forms.ValidationError("Available copies cannot exceed total copies.")
        
        return cleaned_data


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone', 'address', 'date_of_birth', 'profile_picture', 'bio', 'favorite_genres']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'bio': forms.Textarea(attrs={'rows': 3}),
            'favorite_genres': forms.CheckboxSelectMultiple(),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'title', 'comment']
        widgets = {
            'rating': forms.RadioSelect(choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)]),
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Share your thoughts about this book...'}),
        }


class BorrowBookForm(forms.ModelForm):
    class Meta:
        model = BorrowRecord
        fields = ['due_date', 'notes']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Any special notes...'}),
        }


class ReadingProgressForm(forms.ModelForm):
    class Meta:
        model = ReadingProgress
        fields = ['status', 'progress_percentage', 'started_date', 'finished_date', 'notes']
        widgets = {
            'started_date': forms.DateInput(attrs={'type': 'date'}),
            'finished_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
            'progress_percentage': forms.NumberInput(attrs={'min': 0, 'max': 100}),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }