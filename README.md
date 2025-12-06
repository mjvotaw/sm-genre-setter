# SM Genre Setter Thing

> **NOTE:** This is very much a work in progress, so using it isn't exactly super straightforward right now. This isn't available on pypi or anything like that yet.

## what is this

It's a tool for automating setting the `#GENRE` tags for stepmania simfiles, based on artist/track data available from various APIs like last.fm and discogs.

## ok cool, but why

tl;dr: All I wanted to do was to be able to make some courses for myself that would do things like play a handful of house or K-pop tracks.

Most step artists don't bother setting the `#GENRE` tag for songs. If they do, there's a good chance it's the absurly hyper-specific "genre" from a Pop'n Music or IIDX song, which are effectively useless as categorazation labels. I have some theories for why using the `#GENRE` tag never took off (self-fullfilling prophecy, wanting to avoid endless arguments about what genre a song "really" is, etc), but for whatever the reasons, I think it's very unfortunate. So I ~~needed~~ wanted to build a tool to try to fix this a little bit.

## Basic Setup

### Download repo and install
Clone the repo, and install it by running `pip3 install .`

Confirm that it's available as a cli by running `sm_genre_setter -h`

### Get API keys

You'll need to provide your own api keys for whatever services you'd like to use to source the genre data. Currently, this supports:
- [last.fm](https://last.fm/api)
- [discogs](https://www.discogs.com/developers)

Also supported, with no api key needed:
- [animethemes.moe](https://api-docs.animethemes.moe/intro/)

### Setup config.yaml

While you can provide all of the configuration via command line options, it's a little more convenient to provide them by a yaml file.

```yaml
sm_dir: "path/to/simfiles"
lastfm-api-key: "YOUR-API-KEY"
discogs-api-key: "YOUR-API-KEY"
api-search-order:"lastfm,discogs,animethemes"
cache-file: "./genere-cache.json"

```

### Running

Then you can run `sm_genre_setter --config path/to/config.yaml` and it'll start processing all of the `.sm` and `.ssc` files that it finds in the given `sm_dir`.



## Supported Search Clients

Currently supported options:
- `lastfm`
- `discogs`
- `animethemes`



## Deciding on What Genre to Use

Most of the work of matching a given artist/title to a known song, and matching that song's `genre` or `tags` to a list of genres, is handled by a separate library, [fuzzytrackmatch](https://github.com/mjvotaw/fuzzytrackmatch), so if you want to understand how that work is being handled, check the readme there.

Assuming that a good match for the simfile's title and artist are found, and assuming that at least one genre is returned, this app will pick an appropriate value for the `#GENRE` tag based on the following priorities:
- Regional pop (k-pop, europop, etc)
- "just" Pop (which I suspect is mostly US pop)
- broad Dance subgenres (house, drum and bass, disco, etc)
- Anime themes

If the returned genres don't fit any of those categories, then the most specific genre is chosen.



## Known Issues

- Rate-limiting issues with last.fm and discogs will prevent you from handling more than a few hundred songs on each run. So your whole 10,000 song library is going to take a while
- last.fm's api has issues with returning tags for songs, so it might not always return useful information




