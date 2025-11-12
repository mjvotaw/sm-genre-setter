import os
from pathlib import Path
import simfile
from simfile.types import Simfile
import re

def get_simfile_paths(root_dir, exts:list[str]=[".sm", ".ssc"]):
    """Finds all simfiles files in the given root_dir. By default, searches
    for all .sm and .ssc files.
    """
    simfile_paths:list[Path] = []
    for ext in exts:
      simfile_paths += get_all_filepaths(root_dir, ext)
    return simfile_paths

def get_all_filepaths(root_dir: str, ext: str):
    allfiles: list[Path] = []
    for subdir, dirs, files in os.walk(root_dir, topdown=True):
        smfiles = [file for file in files if file.endswith(ext)]
        for smfile in smfiles:
            filepath = Path(subdir, smfile)
            allfiles.append(filepath)
        
    return allfiles

def load_simfile(filepath:str):
    return simfile.open(filepath)

def save_simfile(sm: Simfile, filepath: str):
    with open(filepath, 'w', encoding='utf-8') as fp:
        sm.serialize(fp)

def display_title(sm: Simfile, no_translit=False):
    """Convenience function that returns titletranslit if set,
    otherwise returns title
    """
    if no_translit == False and sm.titletranslit is not None and sm.titletranslit != "":
        return sm.titletranslit
    return sm.title

def display_subtitle(sm: Simfile, no_translit=False):
    """Convenience function that returns subtitletranslit if set,
    otherwise returns subtitle
    """
    if no_translit == False and sm.subtitletranslit is not None and sm.subtitletranslit != "":
        return sm.subtitletranslit
    return sm.subtitle

def display_artist(sm: Simfile, no_translit=False):
    """Convenience function the returns artisttranslit if set,
    otherwise returns artist
    """
    if no_translit == False and sm.artisttranslit is not None and sm.artisttranslit != "":
        return sm.artisttranslit
    return sm.artist


itl_brackets = re.compile(r"\[[\w\d]+?\]", re.IGNORECASE)

strip_regexes = [
    itl_brackets
]

strip_strings = [
    "(No CMOD)",
    "(Hard)",
    "(Medium)",
    "(Beginner)",
]
    
def strip_common_sm_words(some_string: str) -> str:
  if not some_string:
    return some_string

  result = some_string
  # remove literal strings (case-insensitive)
  for s in strip_strings:
    if not s:
      continue
    result = re.sub(re.escape(s), "", result, flags=re.IGNORECASE)

  # remove regex patterns
  for pattern in strip_regexes:
    result = pattern.sub("", result)

  # normalize whitespace and trim
  result = re.sub(r"\s+", " ", result).strip()
  return result
