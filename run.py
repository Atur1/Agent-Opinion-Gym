import sys
from main import run_all
from setup import MODEL

if __name__ == "__main__":
    verbose = "--verbose" in sys.argv
    run_all(verbose=verbose, model=MODEL)
