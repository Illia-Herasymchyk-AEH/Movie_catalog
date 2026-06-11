from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch
from django.core.management import call_command
from movies.models import Movie, Review
from movies.omdb_service import fetch_movie_from_omdb, _parse_imdb_rating, search_movies_on_omdb

class OMDbServiceTests(TestCase):

    @patch('requests.get')
    def test_fetch_movie_success(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "Response": "True",
            "Title": "Interstellar",
            "Director": "Christopher Nolan",
            "Plot": "A team of explorers travel through a wormhole in space...",
            "Poster": "https://example.com/poster.jpg",
            "imdbRating": "8.6"
        }

        result = fetch_movie_from_omdb("Interstellar")
        self.assertIsNotNone(result)
        self.assertEqual(result['title'], "Interstellar")
        self.assertEqual(result['director'], "Christopher Nolan")
        self.assertEqual(result['description'], "A team of explorers travel through a wormhole in space...")
        self.assertEqual(result['poster_url'], "https://example.com/poster.jpg")
        self.assertEqual(result['official_rating'], 9)

    @patch('requests.get')
    def test_fetch_movie_not_found(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "Response": "False",
            "Error": "Movie not found!"
        }

        result = fetch_movie_from_omdb("NonExistentMovie12345")
        self.assertIsNone(result)

    def test_parse_imdb_rating(self):
        self.assertEqual(_parse_imdb_rating("8.6"), 9)
        self.assertEqual(_parse_imdb_rating("8.4"), 8)
        self.assertEqual(_parse_imdb_rating("10.0"), 10)
        self.assertEqual(_parse_imdb_rating("N/A"), 5)
        self.assertEqual(_parse_imdb_rating(None), 5)

    @patch('requests.get')
    def test_search_movies_success(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "Response": "True",
            "Search": [
                {"Title": "Star Wars: Episode IV"},
                {"Title": "Star Wars: Episode V"},
                {"Title": "Star Wars: Episode VI"},
                {"Title": "Star Trek"},
                {"Title": "Star Wars: Episode I"}
            ]
        }
        result = search_movies_on_omdb("Star")
        self.assertEqual(len(result), 4)
        self.assertEqual(result[0], "Star Wars: Episode IV")
        self.assertEqual(result[1], "Star Wars: Episode V")
        self.assertEqual(result[2], "Star Wars: Episode VI")
        self.assertEqual(result[3], "Star Trek")

    @patch('requests.get')
    def test_search_movies_failure(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "Response": "False",
            "Error": "Movie not found!"
        }
        result = search_movies_on_omdb("NonExistent")
        self.assertEqual(result, [])



class MovieSortingAndListTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.movie1 = Movie.objects.create(
            title="Inception",
            director="Christopher Nolan",
            description="Dream architecture",
            poster_url="http://example.com/inception.jpg",
            official_rating=9
        )
        self.movie2 = Movie.objects.create(
            title="Avatar",
            director="James Cameron",
            description="Pandora",
            poster_url="http://example.com/avatar.jpg",
            official_rating=8
        )
        self.movie3 = Movie.objects.create(
            title="Zootopia",
            director="Byron Howard",
            description="Mammal metropolis",
            poster_url="http://example.com/zootopia.jpg",
            official_rating=10
        )

    def test_movie_list_default_sorting(self):
        response = self.client.get(reverse('movie_list'))
        self.assertEqual(response.status_code, 200)
        
        movies = [item['movie'] for item in response.context['movie_data']]
        self.assertEqual(movies[0], self.movie3)
        self.assertEqual(movies[1], self.movie1)
        self.assertEqual(movies[2], self.movie2)

    def test_movie_list_title_asc_sorting(self):
        response = self.client.get(reverse('movie_list'), {'sort': 'title_asc'})
        self.assertEqual(response.status_code, 200)
        
        movies = [item['movie'] for item in response.context['movie_data']]
        self.assertEqual(movies[0], self.movie2)
        self.assertEqual(movies[1], self.movie1)
        self.assertEqual(movies[2], self.movie3)


class MovieCreateViewTests(TestCase):

    def setUp(self):
        self.client = Client()

    @patch('movies.views.fetch_movie_from_omdb')
    def test_movie_create_success(self, mock_fetch):
        mock_fetch.return_value = {
            'title': 'Gladiator',
            'director': 'Ridley Scott',
            'description': 'A former Roman General sets out to exact vengeance...',
            'poster_url': 'http://example.com/gladiator.jpg',
            'official_rating': 9,
        }

        response = self.client.post(reverse('movie_create'), {'title': 'Gladiator'})
        
        new_movie = Movie.objects.get(title='Gladiator')
        self.assertRedirects(response, reverse('movie_detail', kwargs={'pk': new_movie.pk}))
        
        self.assertEqual(new_movie.director, 'Ridley Scott')
        self.assertEqual(new_movie.official_rating, 9)

    @patch('movies.views.fetch_movie_from_omdb')
    def test_movie_create_not_found(self, mock_fetch):
        mock_fetch.return_value = None

        response = self.client.post(reverse('movie_create'), {'title': 'Fake Movie'})
        self.assertEqual(response.status_code, 200)
        
        self.assertFalse(Movie.objects.filter(title='Fake Movie').exists())
        messages = list(response.context['messages'])
        self.assertTrue(any("Could not find" in str(m) for m in messages))


class SeedMoviesCommandTests(TestCase):

    @patch('movies.management.commands.seed_movies.fetch_movie_from_omdb')
    def test_seed_movies_success(self, mock_fetch):
        mock_fetch.return_value = {
            'title': 'Mock Movie',
            'director': 'Mock Director',
            'description': 'Mock Description',
            'poster_url': 'http://example.com/mock.jpg',
            'official_rating': 8,
        }

        Movie.objects.all().delete()
        
        call_command('seed_movies')
        
        self.assertTrue(Movie.objects.filter(title='Mock Movie').exists())

    @patch('movies.management.commands.seed_movies.fetch_movie_from_omdb')
    def test_seed_movies_clear_flag(self, mock_fetch):
        mock_fetch.return_value = {
            'title': 'Mock Movie',
            'director': 'Mock Director',
            'description': 'Mock Description',
            'poster_url': 'http://example.com/mock.jpg',
            'official_rating': 8,
        }

        Movie.objects.create(
            title="Some Movie",
            director="Some Director",
            official_rating=5
        )

        self.assertEqual(Movie.objects.count(), 1)
        
        call_command('seed_movies', '--clear')
        
        self.assertFalse(Movie.objects.filter(title="Some Movie").exists())


class MovieAutocompleteTests(TestCase):

    def setUp(self):
        self.client = Client()

    def test_autocomplete_empty_query(self):
        response = self.client.get(reverse('movie_autocomplete'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    @patch('movies.views.search_movies_on_omdb')
    def test_autocomplete_success(self, mock_search):
        mock_search.return_value = ["Star Wars: Episode IV", "Star Wars: Episode V", "Star Wars: Episode VI", "Star Trek"]
        
        response = self.client.get(reverse('movie_autocomplete'), {'q': 'Star'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), ["Star Wars: Episode IV", "Star Wars: Episode V", "Star Wars: Episode VI", "Star Trek"])
        mock_search.assert_called_once_with("Star")
