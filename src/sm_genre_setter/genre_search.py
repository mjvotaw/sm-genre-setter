from .models import SearchOptions
from fuzzytrackmatch import LastFMSearch, DiscogsSearch, BaseGenreSearch
from .last_fm_scraper import LastFmScraper

class GenreSearch:

  def __init__(self, options: SearchOptions):
    self.options = options
    self._setup_searchers(options)
    

  def get_genres(self, artist: str, title: str, subtitle: str|None):
    for searcher in self.searchers:
      track_and_genres = searcher.fetch_track_genres(artist, title, subtitle)
      if track_and_genres:
        return track_and_genres
    
    return None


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
      
