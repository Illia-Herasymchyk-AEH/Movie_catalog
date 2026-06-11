import time
from django.core.management.base import BaseCommand
from movies.models import Movie
from movies.omdb_service import fetch_movie_from_omdb


SEED_TITLES = [
    'The Shawshank Redemption',
    'The Dark Knight',
    'Inception',
    'Pulp Fiction',
    'Forrest Gump',
    'The Matrix',
    'Interstellar',
    'The Godfather',
    'Spirited Away',
    'Parasite',
    'Gladiator',
    'Star Wars: Episode IV - A New Hope',
    'The Lord of the Rings: The Fellowship of the Ring',
    'Spider-Man: Into the Spider-Verse',
    'Fight Club',
    'Whiplash',
    'Back to the Future',
    'Django Unchained',
    'Wall-E',
    'Titanic',
]


class Command(BaseCommand):
    help = 'Pre-populate the catalog with sample movies from OMDb API.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Remove all existing movies before seeding.',
        )

    def handle(self, *args, **options):
        if options['clear']:
            count = Movie.objects.count()
            Movie.objects.all().delete()
            self.stdout.write(self.style.WARNING(f'Cleared {count} existing movies.'))

        created = 0
        skipped = 0

        for title in SEED_TITLES:
            if Movie.objects.filter(title__iexact=title).exists():
                self.stdout.write(f'  ⏭  Skipping "{title}" (already exists)')
                skipped += 1
                continue

            self.stdout.write(f'  🔍 Fetching "{title}" from OMDb...')
            data = fetch_movie_from_omdb(title)

            if data is None:
                self.stdout.write(self.style.ERROR(f'  ✗  Could not fetch "{title}"'))
                continue

            Movie.objects.create(
                title=data['title'],
                director=data['director'],
                description=data['description'],
                poster_url=data['poster_url'],
                official_rating=data['official_rating'],
            )
            self.stdout.write(self.style.SUCCESS(
                f'  ✓  Added "{data["title"]}" '
                f'(Director: {data["director"]}, Rating: {data["official_rating"]}/10)'
            ))
            created += 1

            time.sleep(0.3)

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(
            f'Done! Created {created} movies, skipped {skipped}.'
        ))
