
# Recursively delete all __pycache__ folders in this directory and subdirectories
find . -type d -name "__pycache__" -exec rm -rf {} +
