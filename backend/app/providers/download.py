import io
import os
import sys
import zipfile
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv()
source, ref = sys.argv[1], sys.argv[2].strip("/")
dest = Path("datasets") / source / ref.replace("/", "_")
dest.mkdir(parents=True, exist_ok=True)

if source == "huggingface":
    from huggingface_hub import snapshot_download
    snapshot_download(ref, repo_type="dataset", local_dir=dest, token=os.getenv("HF_TOKEN") or None)
elif source == "kaggle":
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi()
    api.authenticate()
    api.dataset_download_files(ref, path=str(dest), unzip=True)
elif source == "roboflow":
    r = httpx.get(f"https://api.roboflow.com/{ref}/yolov8",
                  headers={"Authorization": f"Bearer {os.environ['ROBOFLOW_API_KEY']}"}, timeout=60)
    r.raise_for_status()
    link = r.json().get("export", {}).get("link")
    if not link:
        sys.exit("Export is still being prepared. Run again in a minute.")
    z = httpx.get(link, follow_redirects=True, timeout=600)
    z.raise_for_status()
    zipfile.ZipFile(io.BytesIO(z.content)).extractall(dest)
else:
    sys.exit("Source must be huggingface, kaggle or roboflow")

print("Saved to", dest.resolve())
