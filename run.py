import sys
from main import run_all

if __name__ == "__main__":
    verbose = "--verbose" in sys.argv
    run_all(verbose=verbose)
