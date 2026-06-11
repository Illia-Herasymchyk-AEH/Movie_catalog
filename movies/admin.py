from django.contrib import admin
from .models import Movie, Review


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'director', 'official_rating', 'average_user_rating', 'review_count', 'created_at')
    search_fields = ('title', 'director')
    list_filter = ('official_rating', 'created_at')
    inlines = [ReviewInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('reviewer_name', 'movie', 'star_rating', 'created_at')
    search_fields = ('reviewer_name', 'comment')
    list_filter = ('star_rating', 'created_at')
