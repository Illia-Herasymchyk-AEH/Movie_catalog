from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Movie(models.Model):
    title = models.CharField(max_length=200, help_text="Movie title")
    
    director = models.CharField(max_length=200, help_text="Director name")
    
    description = models.TextField(
        blank=True,
        default='',
        help_text="Synopsis or 'About the movie'"
    )
    
    poster_url = models.URLField(
        max_length=500,
        blank=True,
        default='',
        help_text="URL to the movie poster image"
    )
    
    official_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text="Official director/critic rating from 1 to 10"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.director})"

    def average_user_rating(self):
        reviews = self.reviews.all()
        if not reviews.exists():
            return 0
        total = sum(r.star_rating for r in reviews)
        return round(total / reviews.count(), 1)

    def review_count(self):
        return self.reviews.count()


class Review(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='reviews',
        help_text="The movie being reviewed"
    )
    
    reviewer_name = models.CharField(
        max_length=100,
        help_text="Name of the reviewer (public)"
    )
    
    comment = models.TextField(help_text="Review text")
    
    star_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="User star rating from 1 to 5"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.reviewer_name} for {self.movie.title} ({self.star_rating}★)"
