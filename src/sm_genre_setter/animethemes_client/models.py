from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Anime:
  """Represents an anime production with opening/ending sequences."""

  id: int
  name: str
  slug: str
  year: Optional[int] = None
  season: Optional[str] = None
  media_format: Optional[str] = None
  synopsis: Optional[str] = None
  created_at: Optional[str] = None
  updated_at: Optional[str] = None
  deleted_at: Optional[str] = None
  animesynonyms: Optional[list[AnimeSynonym]] = None
  animethemes: Optional[list[AnimeTheme]] = None


@dataclass
class AnimeSynonym:
  id: int
  text: str
  type: str
  

@dataclass
class AnimeTheme:
  """Represents an opening or ending theme for an anime."""

  id: int
  type: Optional[str] = None
  sequence: Optional[int] = None
  group: Optional[str] = None
  slug: Optional[str] = None
  created_at: Optional[str] = None
  updated_at: Optional[str] = None
  deleted_at: Optional[str] = None
  song: Optional[Song] = None
  anime: Optional[Anime] = None

@dataclass
class Artist:
  """Represents a musical performer of anime sequences."""

  id: int
  name: str
  slug: str
  created_at: Optional[str] = None
  updated_at: Optional[str] = None
  deleted_at: Optional[str] = None


@dataclass
class Playlist:
  """Represents an ordered list of tracks for continuous playback."""

  id: str
  name: str
  description: Optional[str] = None
  visibility: Optional[str] = None
  created_at: Optional[str] = None
  updated_at: Optional[str] = None
  deleted_at: Optional[str] = None


@dataclass
class Series:
  """Represents a collection of related anime."""

  id: int
  name: str
  slug: str
  created_at: Optional[str] = None
  updated_at: Optional[str] = None
  deleted_at: Optional[str] = None


@dataclass
class Song:
  """Represents a composition that accompanies an AnimeTheme."""

  id: int
  title: Optional[str] = None
  created_at: Optional[str] = None
  updated_at: Optional[str] = None
  deleted_at: Optional[str] = None
  artists: Optional[list[Artist]] = None


@dataclass
class Video:
  """Represents a WebM file of an anime theme."""

  id: int
  basename: str
  filename: str
  path: str
  size: int
  mimetype: str
  nc: bool
  subbed: bool
  lyrics: bool
  uncen: bool
  overlap: str
  created_at: str
  updated_at: str
  resolution: Optional[int] = None
  source: Optional[str] = None
  tags: Optional[str] = None
  link: Optional[str] = None
  deleted_at: Optional[str] = None


@dataclass
class SearchResult:
  """Represents the complete response from a search query."""

  anime: list[Anime]
  animethemes: list[AnimeTheme]
  artists: list[Artist]
  playlists: list[Playlist]
  series: list[Series]
  songs: list[Song]
  videos: list[Video]
