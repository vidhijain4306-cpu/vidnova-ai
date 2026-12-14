import os

import httpx
from dotenv import load_dotenv
from huggingface_hub import HfApi

load_dotenv()


def huggingface(q):
    api = HfApi(token=os.getenv("HF_TOKEN") or None)
    found = api.list_datasets(search=q, filter="task_categories:object-detection", limit=10)
    return [{"name": d.id, "url": f"https://huggingface.co/datasets/{d.id}",
             "license": next((t[8:] for t in d.tags or [] if t.startswith("license:")), "unknown")}
            for d in found]


def roboflow(q):
    r = httpx.get("https://api.roboflow.com/universe/search", params={"q": q},
                  headers={"Authorization": f"Bearer {os.environ['ROBOFLOW_API_KEY']}"}, timeout=20)
    r.raise_for_status()
    return [{"name": d.get("name"), "url": d.get("url"), "license": "check page"}
            for d in r.json().get("results", [])]


def kaggle(q):
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi()
    api.authenticate()
    return [{"name": d.ref, "url": f"https://www.kaggle.com/datasets/{d.ref}", "license": "check page"}
            for d in api.dataset_list(search=q) or []][:10]


PROVIDERS = {"huggingface": huggingface, "roboflow": roboflow, "kaggle": kaggle}
