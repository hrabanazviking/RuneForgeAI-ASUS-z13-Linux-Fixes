import sys
from . import discover, analyze
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "discover":
        sys.exit(discover.main(sys.argv[2:]))
    if len(sys.argv) > 1 and sys.argv[1] == "analyze":
        sys.exit(analyze.main(sys.argv[2:]))
    print("usage: python3 -m evidence_adapter {discover|analyze} ...")
    sys.exit(2)
