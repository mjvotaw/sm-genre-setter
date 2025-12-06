from .sm_utils import *
from .genre_search import GenreSearch
from fuzzytrackmatch.base_genre_search import GenreTag
from .models import Options, SearchOptions, SimfileResult
from tabulate import tabulate
from tqdm import tqdm

def set_genres_with_options(options: Options):

  print(f"Reading files from {options.sm_dir}...")
  sm_filepaths = get_simfile_paths(options.sm_dir)

  print(f"Found {len(sm_filepaths)} sm files")

  genre_search = GenreSearch(options.search_options)
  results:list[SimfileResult] = []
  error_count = 0
  skipped_count = 0
  for filepath in tqdm(sm_filepaths, desc="Searching"):
    abs_path = str(filepath.absolute())
    sm = load_simfile(abs_path)
    artist =display_artist(sm, options.no_translit)
    title = display_title(sm, options.no_translit)
    subtitle = display_subtitle(sm, options.no_translit)

    if not title:
      print(f"Warning: No #TITLE found for {filepath}")
      error_count += 1
      continue

    if not artist:
      print(f"Warning: No #ARTIST found for {filepath}")
      error_count += 1
      continue

    title = strip_common_sm_words(title)

    if subtitle:
      subtitle = strip_common_sm_words(subtitle)

    if options.ignore_sm_genre == False and sm.genre is not None and sm.genre != "":
      if options.verbose:
        print(f"Genre already set for {artist} - {title} {subtitle}: {sm.genre}")
      skipped_count += 1
      continue
    
    if options.verbose:
      print(f"Searching for {artist} - {title} {subtitle}")

    result: SimfileResult = SimfileResult(filepath=filepath,
                                            artist=artist,
                                            title=title,
                                            subtitle=subtitle,
                                            original_genre=sm.genre,
                                            new_genre=None)
    canonicalized_genres = genre_search.get_genres(artist=artist, title=title, subtitle=subtitle)

    if canonicalized_genres and len(canonicalized_genres) > 0:
      genre = pick_genre(canonicalized_genres)
      if options.verbose:
        print(f"Genre picked for {artist} - {title}: {genre}")

      result.new_genre = genre
    else:
      if options.verbose:
        print(f"No genre found for {artist} - {title}")
    results.append(result)
  
  

  change_file_count = len([r for r in results if r.new_genre is not None])
  total_file_count = len(results)

  print(f"Results: {total_file_count} searched, {change_file_count} genres found, {skipped_count} skipped, {error_count} errors")
  print_results_table(results)

  if change_file_count == 0:
    print("No changes to apply")
    return
  
  if options.dry_run == False:
    if  confirm_changes(change_file_count):
      print(f"Applying new genres...")

      for result in results:
        if result.new_genre is None:
          continue

        if options.verbose:
          print(f"Setting new genre for {result.artist} - {result.title} to {result.new_genre}")
        abs_path = str(result.filepath.absolute())
        sm = load_simfile(abs_path)
        sm.genre = result.new_genre
        save_simfile(sm, abs_path)
      print(f"Done!")
    else:
      print(f"Cancelled, no changed applied")
  else:
    print(f"Dry run, no changes applied")
  
  

def print_results_table(results: list[SimfileResult]) -> None:
  """Print a formatted table of simfile results."""
  if not results:
    print("No results to display.")
    return
  
  rows = []
  for result in results:
    new_genre = result.new_genre
    if new_genre is None and result.original_genre:
      new_genre = "(no change)"
    
    rows.append([
      result.title or "",
      result.subtitle or "",
      result.original_genre or "(No Genre)",
      new_genre or "(No Genre)"
    ])
  
  headers = ["Title", "Subtitle", "Original Genre", "New Genre"]
  print(tabulate(rows, headers=headers, tablefmt="simple"))
    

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
      # nobody knows what "uk garage" is, so remove it
      if "Uk Garage" in canonicalized_genre:
        canonicalized_genre = canonicalized_genre.copy()
        canonicalized_genre.remove("Uk Garage")

      return canonicalized_genre[-2]
    else:
      return canonicalized_genre[-1]
  return None

def confirm_changes(num_files: int) -> bool:
  response = input(f"Apply changes to {num_files} files? (y/N): ").strip().lower()
  return response == 'y' or response == 'yes'