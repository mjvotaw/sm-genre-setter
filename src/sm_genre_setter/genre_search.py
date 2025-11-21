from .models import SearchOptions
from fuzzytrackmatch import LastFMSearch, DiscogsSearch, BaseGenreSearch
from .last_fm_scraper import LastFmScraper
import json
from pathlib import Path
from dataclasses import asdict

class GenreSearch:

  def __init__(self, options: SearchOptions):
    self.options = options
    self.cache:dict[str, list[list[str]]] = {}
    self.cache_file = options.cache_file
    
    # Load cache from file if it exists
    if self.cache_file:
      cache_path = Path(self.cache_file)
      if cache_path.exists():
        try:
          with open(cache_path) as f:
            self.cache = json.load(f)
        except Exception as e:
          print(f"Warning: Failed to load cache file {self.cache_file}: {e}")
    
    self._setup_searchers(options)
    

  def get_genres(self, artist: str, title: str, subtitle: str|None):
    # Create a cache key from the search parameters
    cache_key = f"{artist}|{title}|{subtitle or ''}"
    
    # Check cache first
    if cache_key in self.cache:
      print(f"found cached values for {cache_key}")
      return self.cache[cache_key]
    
    # Search through available searchers
    for searcher in self.searchers:
      track_and_genres = searcher.fetch_track_genres(artist, title, subtitle)
      if track_and_genres:
        print(f"results for {artist}-{title}-{subtitle}: {track_and_genres}")
        # Cache the result
        self.cache[cache_key] = track_and_genres.canonicalized_genres
        self._save_cache()
        return track_and_genres.canonicalized_genres
    self.cache[cache_key] = []
    self._save_cache()
    return []


  def _setup_searchers(self, options: SearchOptions):
    search_order = options.api_fallback_order or ["lastfm", "discogs"]
    self.searchers: list[BaseGenreSearch] = []
    for search in search_order:
      if search == "lastfm":
        if options.lastfm_api_key:
          self.searchers.append(LastFmScraper(api_key=options.lastfm_api_key))
      elif search == "discogs":
        if options.discogs_api_key:
          self.searchers.append(DiscogsSearch(api_key=options.discogs_api_key))

  def _save_cache(self):
    """Save the cache to disk if a cache file is configured."""
    if self.cache_file:
      try:
        cache_path = Path(self.cache_file)
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(cache_path, 'w') as f:
          json.dump(self.cache, f, indent=2)
      except Exception as e:
        print(f"Warning: Failed to save cache file {self.cache_file}: {e}")
      
