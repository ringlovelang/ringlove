import sys
from rlove.rlove import execute

def main():
    if len(sys.argv) < 2:
        print("no file opened")
        return

    filename = sys.argv[1]
    try:
        with open(filename, 'r') as f:
            source = f.read()
            execute(source)
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")

if __name__ == "__main__":
    main()