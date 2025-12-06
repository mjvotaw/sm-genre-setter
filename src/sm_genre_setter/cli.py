import argparse
import sys
import yaml
from pathlib import Path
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
        print(e)
        return 1

def get_args():
  parser = argparse.ArgumentParser(
    formatter_class=argparse.RawDescriptionHelpFormatter,
  )

  parser.description = "A cli tool to set the #GENRE tag for your Stepmania simfiles. This tool attempts to find the song genre based on the title, subtitle, and artist, by making api calls to one of several possible sources. For a full description of how this tool works, see the README.md"

  # Positional arguments
  parser.add_argument(
    "sm_dir",
    nargs="?",
    default=None,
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

  parser.add_argument(
    "--config",
    help="Path to a YAML config file with options. Command-line arguments override config file settings.",
    type=str,
  )

  simfile_options = parser.add_argument_group("Simfile options")
  simfile_options.add_argument('--ignore-sm-genre', help="Ignore the existing #GENRE tags found in simfiles. If this flag is not set, this script will skip any simfiles that already have a genre set for the #GENRE tag", action='store_true')
  simfile_options.add_argument('--no-translit', help='Only use the actual #TITLE, #SUBTITLE, and #ARTIST tags. By default, this script will opt for using #TITLETRANSLIT, #SUBTITLETRANSLIT, and #ARTISTTRANSLIT when available.', action='store_true')

  # search_options = parser.add_argument_group("Search options")
  
  api_options = parser.add_argument_group('API options')
  api_options.add_argument('--lastfm-api-key',
                               help='API key for last.fm developer api. See https://www.last.fm/api for details on how to get one.')
  api_options.add_argument('--discogs-api-key',
                               help='API key for discogs developer api. See https://www.discogs.com/developers for details on how to get one.')
  api_options.add_argument('--api-search-order',
                               help='Comma-separated list of APIs to try in order (e.g., "lastfm,discogs"). At least one is required.',
                               type=lambda x: [api.strip() for api in x.split(',')])
  api_options.add_argument('--cache-file',
                           help='Filepath to save a file for caching song/artist searches. This could be useful for preventing unnecessary api calls, to cut down on issues with rate limiting. Example: `./genre-cache.json`')
  

  # genre_options = parser.add_argument_group("Genre options")
  # genre_options.add_argument('--keep-regional-pop',
  #                            help='Don\'t canonicalize genres')
  
  

  # Parse arguments
  args = parser.parse_args()
  
  # Load config file if provided
  if args.config:
    config_path = Path(args.config)
    if not config_path.exists():
      parser.error(f"Config file not found: {args.config}")
    
    try:
      with open(config_path) as f:
        config = yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
      parser.error(f"Failed to parse config file: {e}")
    except Exception as e:
      parser.error(f"Failed to read config file: {e}")
    
    # Merge config values with command-line arguments (CLI args take precedence)
    for key, value in config.items():
      # Convert underscores to hyphens for consistency with argparse
      arg_key = key.replace('-', '_')
      
      if not hasattr(args, arg_key):
        parser.error(f"Unknown config option: {arg_key}")
      
      # Check if the value was set via command line (compare with defaults)
      if getattr(args, arg_key) is None or (isinstance(getattr(args, arg_key), bool) and not getattr(args, arg_key)):
        if arg_key == 'api_search_order' and isinstance(value, str):
          # Parse the fallback order if it's a string
          value = [api.strip() for api in value.split(',')]
        setattr(args, arg_key, value)
  
  # Validate that sm_dir is set
  if not args.sm_dir:
    parser.error("sm_dir is required. Provide it as a positional argument or in a config file.")
  
  return args

def get_options_from_args(args: argparse.Namespace):
  # Enforce that at least one API key is provided

  if "lastfm" in args.api_search_order and args.lastfm_api_key is None:
    raise ValueError("lastfm-api-key must be provided to use lastfm search option")
  
  if "discogs" in args.api_search_order and args.discogs_api_key is None:
    raise ValueError("discogs-api-key must be provided to use discogs search option")
  
  if len(args.api_search_order) == 0:
    raise ValueError("At least one api search option must be specified")
  
  options = Options(sm_dir=args.sm_dir,
                    verbose=args.verbose,
                    dry_run=args.dry_run,
                    ignore_sm_genre=args.ignore_sm_genre,
                    no_translit=args.no_translit,
                    search_options= SearchOptions(
                       lastfm_api_key=args.lastfm_api_key,
                       discogs_api_key=args.discogs_api_key,
                       api_search_order=args.api_search_order,
                       cache_file=args.cache_file)
                    )
  return options


if __name__ == "__main__":
    sys.exit(main())