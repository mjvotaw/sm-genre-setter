from .sm_utils import *
from .genre_search import GenreSearch
from fuzzytrackmatch.base_genre_search import GenreTag
from .models import Options, SearchOptions, SimfileResult
import random

def set_genres_with_options(options: Options):

  print(f"Reading files from {options.sm_dir}...")
  sm_filepaths = get_simfile_paths(options.sm_dir)

  print(f"Found {len(sm_filepaths)} sm files")

  genre_search = GenreSearch(options.search_options)
  results:list[SimfileResult] = []

  for filepath in sm_filepaths:
    abs_path = str(filepath.absolute())
    sm = load_simfile(abs_path)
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
    canonicalized_genres = genre_search.get_genres(artist=artist, title=title, subtitle=subtitle)

    if canonicalized_genres and len(canonicalized_genres) > 0:
      genre = pick_genre(canonicalized_genres)
      print(f"Genre picked for {artist} - {title}: {genre}")

      result: SimfileResult = SimfileResult(filepath=filepath,
                                            artist=artist,
                                            title=title,
                                            subtitle=subtitle,
                                            original_genre=sm.genre,
                                            new_genre=genre)
      results.append(result)
      if options.dry_run == False:
        sm.genre = genre
        save_simfile(sm, abs_path)
    else:
      print(f"No genre found for {artist} - {title}")



def pick_genre(canonicalized_genres: list[list[str]]):
  """Do a bunch of stuff to figure out the most appropriate
  genre. This is a pretty subjective job.
  """
  # first, look through all of the canonicalized_genres
  # for some specific pop genres
  for g in canonicalized_genres:
    regional_pop = get_regional_pop(g)
    if regional_pop:
      return regional_pop
    just_pop = get_pop(g)
    if just_pop:
      return just_pop
    
  # then, look for a dance genre
  for g in canonicalized_genres:
    dance_genre = get_dance_genre(g)
    if dance_genre:
      return dance_genre
    
  # then, uh, just return whatever genre is the most specific?
  longest_genre = max(canonicalized_genres, key=len)
  return longest_genre[0]
    

def get_pop(canonicalized_genre: list[str]):
  if 'Pop' in canonicalized_genre:
    return 'Pop'

def get_regional_pop(canonicalized_genre: list[str]):
  """
  If canonicalized_genre contains a pop genre that represents
  a specific region, return it.
  """
  # list of pop sub-genres pulled from genres-tree.yaml
  regional_pop_genres = [
'Arab Pop',
'Austropop',
'Balkan Pop',
'French Pop',
'Latin Pop',
'Nederpop',
'Russian Pop',
'Iranian Pop',
'Mexican Pop',
'Turkish Pop',
'Europop',
'Vispop',
'J-Pop',
'K-Pop',
'C-Pop',]
  
  for reg in regional_pop_genres:
    if reg in canonicalized_genre:

      return reg
  
  return None

def get_dance_genre(canonicalized_genre: list[str]):
  """"
  If `canonicalized_genre` is a dance genre, return a sub-genre
  that isn't too specific, but more specific than 'dance', since
  that represents, like, a ton of music.
  """

  if 'Dance' in canonicalized_genre:
    if len(canonicalized_genre) > 1:
      # 'dubstep' is apparently a sub-genre of uk garage, but
      # nobody knows what uk garage is
      if 'Dubstep' in canonicalized_genre:
        return 'Dubstep'
      else:
        return canonicalized_genre[-2]
    else:
      return canonicalized_genre[-1]
  return None