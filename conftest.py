import sys
import os

# Make dags/ importable from tests/ without installing the package
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "dags"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "scripts"))
