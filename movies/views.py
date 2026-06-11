from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models.functions import Lower
from django.http import JsonResponse

from .models import Movie, Review
from .forms import MovieForm, MovieSearchForm, ReviewForm
from .omdb_service import fetch_movie_from_omdb, search_movies_on_omdb


def movie_list(request):
    sort = request.GET.get('sort', 'rating_desc')

    if sort == 'title_asc':
        movies = Movie.objects.order_by(Lower('title'))
    else:
        sort = 'rating_desc'
        movies = Movie.objects.order_by('-official_rating', Lower('title'))

    movie_data = []
    for movie in movies:
        movie_data.append({
            'movie': movie,
            'avg_rating': movie.average_user_rating(),
            'review_count': movie.review_count(),
        })

    context = {
        'movie_data': movie_data,
        'total_movies': movies.count(),
        'current_sort': sort,
    }
    return render(request, 'movies/movie_list.html', context)


def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    reviews = movie.reviews.all()
    avg_rating = movie.average_user_rating()
    review_count = movie.review_count()

    if request.method == 'POST':
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.movie = movie
            review.save()
            messages.success(request, 'Your review has been submitted successfully!')
            return redirect('movie_detail', pk=movie.pk)
    else:
        review_form = ReviewForm()

    context = {
        'movie': movie,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'review_count': review_count,
        'review_form': review_form,
    }
    return render(request, 'movies/movie_detail.html', context)


def movie_create(request):
    if request.method == 'POST':
        form = MovieSearchForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data['title']

            if Movie.objects.filter(title__iexact=title.strip()).exists():
                messages.warning(
                    request,
                    f'"{title}" is already in the catalog.'
                )
                return render(request, 'movies/movie_form.html', {
                    'form': form,
                    'form_title': 'Add New Movie',
                    'submit_label': 'Search & Add',
                    'is_search_mode': True,
                })

            movie_data = fetch_movie_from_omdb(title)

            if movie_data is None:
                messages.error(
                    request,
                    f'Could not find "{title}" in the movie database. '
                    f'Please check the spelling and try again.'
                )
                return render(request, 'movies/movie_form.html', {
                    'form': form,
                    'form_title': 'Add New Movie',
                    'submit_label': 'Search & Add',
                    'is_search_mode': True,
                })

            movie = Movie.objects.create(
                title=movie_data['title'],
                director=movie_data['director'],
                description=movie_data['description'],
                poster_url=movie_data['poster_url'],
                official_rating=movie_data['official_rating'],
            )
            messages.success(
                request,
                f'"{movie.title}" has been added to the catalog!'
            )
            return redirect('movie_detail', pk=movie.pk)
    else:
        form = MovieSearchForm()

    context = {
        'form': form,
        'form_title': 'Add New Movie',
        'submit_label': 'Search & Add',
        'is_search_mode': True,
    }
    return render(request, 'movies/movie_form.html', context)


def movie_edit(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    if request.method == 'POST':
        form = MovieForm(request.POST, instance=movie)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{movie.title}" has been updated!')
            return redirect('movie_detail', pk=movie.pk)
    else:
        form = MovieForm(instance=movie)

    context = {
        'form': form,
        'movie': movie,
        'form_title': f'Edit: {movie.title}',
        'submit_label': 'Save Changes',
        'is_search_mode': False,
    }
    return render(request, 'movies/movie_form.html', context)


def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    if request.method == 'POST':
        title = movie.title
        movie.delete()
        messages.success(request, f'"{title}" has been removed from the catalog.')
        return redirect('movie_list')

    context = {
        'movie': movie,
    }
    return render(request, 'movies/movie_confirm_delete.html', context)


def movie_autocomplete(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return JsonResponse([], safe=False)

    titles = search_movies_on_omdb(query)
    return JsonResponse(titles, safe=False)
