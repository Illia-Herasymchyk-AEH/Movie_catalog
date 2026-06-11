from django import forms
from .models import Movie, Review


class MovieSearchForm(forms.Form):
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-input form-input--search',
            'placeholder': 'e.g. The Dark Knight, Inception, Pulp Fiction...',
            'id': 'movie-search-input',
            'autocomplete': 'off',
            'autofocus': True,
        }),
        label='Movie Title',
    )


class MovieForm(forms.ModelForm):

    class Meta:
        model = Movie
        fields = ['title', 'director', 'description', 'poster_url', 'official_rating']
        
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter movie title',
                'id': 'movie-title-input',
            }),
            'director': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter director name',
                'id': 'movie-director-input',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Write a brief synopsis or description of the movie...',
                'rows': 5,
                'id': 'movie-description-input',
            }),
            'poster_url': forms.URLInput(attrs={
                'class': 'form-input',
                'placeholder': 'https://example.com/poster.jpg',
                'id': 'movie-poster-url-input',
            }),
            'official_rating': forms.NumberInput(attrs={
                'class': 'form-input form-input--rating',
                'min': 1,
                'max': 10,
                'step': 1,
                'id': 'movie-official-rating-input',
            }),
        }
        labels = {
            'title': 'Movie Title',
            'director': 'Director',
            'description': 'About the Movie',
            'poster_url': 'Poster Image URL',
            'official_rating': 'Official Rating (1–10)',
        }


class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ['reviewer_name', 'comment', 'star_rating']
        widgets = {
            'reviewer_name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Your name',
                'id': 'review-name-input',
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Share your thoughts about this movie...',
                'rows': 4,
                'id': 'review-comment-input',
            }),
            'star_rating': forms.HiddenInput(attrs={
                'id': 'review-star-rating-input',
            }),
        }
        labels = {
            'reviewer_name': 'Your Name',
            'comment': 'Your Review',
            'star_rating': 'Rating',
        }
