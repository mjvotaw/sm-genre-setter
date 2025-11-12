from dataclasses import dataclass

@dataclass
class Options:
  sm_dir: str
  verbose: bool
  dry_run: bool
  ignore_sm_genre: bool
  no_translit: bool
  search_options: SearchOptions

@dataclass
class SearchOptions:
  lastfm_api_key: str|None
  discogs_api_key: str|None
  strict_matches: bool
  api_fallback_order: list[str]|None = None