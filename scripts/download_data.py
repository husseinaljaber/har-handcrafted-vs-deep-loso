"""Download UCI HAR (#240) and WISDM (#507) from the official UCI repository."""
import os
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
URLS = {
    "uci": "https://archive.ics.uci.edu/static/public/240/human+activity+recognition+using+smartphones.zip",
    "wisdm": "https://archive.ics.uci.edu/static/public/507/wisdm+smartphone+and+smartwatch+activity+and+biometrics+dataset.zip",
}


def unzip(path, dest):
    with zipfile.ZipFile(path) as z:
        z.extractall(dest)


def main():
    os.makedirs(RAW, exist_ok=True)
    for name, url in URLS.items():
        dest = os.path.join(RAW, name)
        zpath = os.path.join(RAW, name + ".zip")
        if not os.path.exists(zpath):
            print("downloading", url)
            urllib.request.urlretrieve(url, zpath)
        unzip(zpath, dest)
    unzip(os.path.join(RAW, "uci", "UCI HAR Dataset.zip"), os.path.join(RAW, "uci"))
    unzip(os.path.join(RAW, "wisdm", "wisdm-dataset.zip"), os.path.join(RAW, "wisdm"))
    print("done ->", RAW)


if __name__ == "__main__":
    main()
