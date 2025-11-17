import argparse
import sys
from .core import set_genres_with_options
from .models import Options, SearchOptions
def main():
    args = get_args()
    
    try:
        options = get_options_from_args(args)
        set_genres_with_options(options)
        return 0
    except KeyboardInterrupt:
       print("\nInterrupted! quitting.")
       return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

def get_args():
  parser = argparse.ArgumentParser(
    formatter_class=argparse.RawDescriptionHelpFormatter,
  )

  parser.description = "A cli tool to set the #GENRE tag for your Stepmania simfiles. This tool attempts to find the song genre based on the title, subtitle, and artist, by utilizing a pre-built cache and making api calls to one of several possible sources. For a full description of how this tool works, see the README.md"

  # Positional arguments
  parser.add_argument(
    "sm_dir",
    help="Directory to search for simfiles. This directory will be searched recursively for all .sm and .ssc files.",
  )

  # Optional arguments
  parser.add_argument(
    "-n", "--dry-run",
    action="store_true",
    help="Only prints out results, does not make any changes to simfiles.",
  )

  parser.add_argument(
    "-v", "--verbose",
    action="store_true",
    help="Enable verbose output",
  )

  simfile_options = parser.add_argument_group("Simfile options")
  simfile_options.add_argument('--ignore-sm-genre', help="Ignore the existing #GENRE tags found in simfiles. If this flag is not set, this script will skip any simfiles that already have a genre set for the #GENRE tag", action='store_true')
  simfile_options.add_argument('--no-translit', help='Only use the actual #TITLE, #SUBTITLE, and #ARTIST tags. By default, this script will opt for using #TITLETRANSLIT, #SUBTITLETRANSLIT, and #ARTISTTRANSLIT when available.', action='store_true')

  # search_options = parser.add_argument_group("Search options")
  
  api_options = parser.add_argument_group('API options', description="At least one API key must be provided")
  api_options.add_argument('--lastfm-api-key',
                               help='API key for last.fm developer api. See https://www.last.fm/api for details on how to get one.')
  api_options.add_argument('--discogs-user-token',
                               help='User token for discogs developer api. See https://www.discogs.com/developers for details on how to get one.')
  api_options.add_argument('--api-fallback-order',
                               help='Comma-separated list of APIs to try in order (e.g., "lastfm,discogs"). If not specified, all provided APIs will be used in a default order.',
                               type=lambda x: [api.strip() for api in x.split(',')])
  
  # genre_options = parser.add_argument_group("Genre options")
  # genre_options.add_argument('--keep-regional-pop',
  #                            help='Don\'t canonicalize genres')
  
  

  # Parse arguments
  args = parser.parse_args()
  return args

def get_options_from_args(args: argparse.Namespace):
  # Enforce that at least one API key is provided
  if not args.lastfm_api_key and not args.discogs_user_token:
    raise ValueError("At least one of --lastfm-api-key or --discogs-user-token must be provided")
  
  options = Options(sm_dir=args.sm_dir,
                    verbose=args.verbose,
                    dry_run=args.dry_run,
                    ignore_sm_genre=args.ignore_sm_genre,
                    no_translit=args.no_translit,
                    search_options= SearchOptions(
                       lastfm_api_key=args.lastfm_api_key,
                       discogs_api_key=args.discogs_user_token,
                       api_fallback_order=args.api_fallback_order)
                    )
  return options


if __name__ == "__main__":
    sys.exit(main())