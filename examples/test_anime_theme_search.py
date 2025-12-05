from sm_genre_setter.anime_themes_search import AnimeThemesSearch

search = AnimeThemesSearch()

result = search.fetch_track("Linked Horizon", "Guren no Yumiya", None)
print(result)