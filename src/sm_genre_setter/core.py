from .sm_utils import *
from .genre_search import GenreSearch
from .models import Options, SearchOptions

def set_genres_with_options(options: Options):

  print(f"Reading files from {options.sm_dir}...")
  sm_filepaths = get_simfile_paths(options.sm_dir)

  print(f"Found {len(sm_filepaths)} sm files")

  genre_search = GenreSearch(options.search_options)

  for filepath in sm_filepaths:
    sm = load_simfile(str(filepath.absolute()))
    artist =display_artist(sm, options.no_translit)
    title = display_title(sm, options.no_translit)
    subtitle = display_subtitle(sm, options.no_translit)

    if not title:
      print(f"No #TITLE found for {filepath}")
      continue

    if not artist:
      print(f"No #ARTIST found for {filepath}")
      continue

    title = strip_common_sm_words(title)

    if subtitle:
      subtitle = strip_common_sm_words(subtitle)

    if options.ignore_sm_genre == False and sm.genre is not None and sm.genre != "":
      print(f"Genre already set for {artist} - {title} {subtitle}: {sm.genre}")
      continue

    print(f"Searching for {artist} - {title} {subtitle}")
    genre_search.get_genre(artist=artist, title=title, subtitle=subtitle)
