#!/usr/bin/env python3
"""Скачивание изображений товаров SSD"""

import json
import os
import requests
import time
from pathlib import Path
from urllib.parse import urlparse

EXPORT_DIR = Path("export")
IMAGES_DIR = Path("images")
IMAGES_DIR.mkdir(exist_ok=True)

def download_image(url, filename):
    """Download image to images/ directory"""
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        with open(IMAGES_DIR / filename, "wb") as f:
            f.write(r.content)
        return True
    except Exception as e:
        print(f"Failed to download {url}: {e}")
        return False

def process_products():
    """Process products.json and download images"""
    products_file = EXPORT_DIR / "products.json"
    if not products_file.exists():
        print("products.json not found, run export_for_site.py first")
        return

    with open(products_file, encoding="utf-8") as f:
        products = json.load(f)

    total_images = 0
    downloaded = 0

    for product in products:
        raw_json = product.get("raw_json", {})
        pictures = raw_json.get("pictures", [])

        for pic_url in pictures:
            if not pic_url:
                continue
            total_images += 1

            # Generate filename from URL
            parsed = urlparse(pic_url)
            filename = os.path.basename(parsed.path)
            if not filename:
                filename = f"{product['id']}_{total_images}.webp"

            filepath = IMAGES_DIR / filename
            if filepath.exists():
                print(f"Skip existing: {filename}")
                continue

            print(f"Downloading: {filename}")
            if download_image(pic_url, filename):
                downloaded += 1

            time.sleep(0.1)  # Be nice to server

    print(f"Total images found: {total_images}")
    print(f"Downloaded: {downloaded}")
    print(f"Images saved to: {IMAGES_DIR}")

if __name__ == "__main__":
    process_products()
