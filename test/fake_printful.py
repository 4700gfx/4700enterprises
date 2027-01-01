"""Build the site with a fake Printful store, to check the merch sync. Run: python3 test/fake_printful.py (it writes dist/, so run the normal build after)
The fake store has the crew shirt (matched to content/merch by name), a new hoodie and a new hat."""
import os, pathlib, runpy, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import printful_sync  # noqa: E402

def v(i, name, color, size, price, pf_product=71):
    return {"id": i, "name": name, "color": color, "size": size, "retail_price": price, "is_ignored": False,
            "product": {"product_id": pf_product}, "files": [{"type": "preview", "preview_url": f"https://files.cdn.printful.com/fake/{i}.png"}]}

STORE = {
    "/store/products?limit=100&offset=0": [
        {"id": 11, "name": "4700 Enterprises Crew Shirt", "thumbnail_url": ""},
        {"id": 12, "name": "4700 Chrome Hoodie", "thumbnail_url": ""},
        {"id": 13, "name": "4700 Dad Hat", "thumbnail_url": ""},
        {"id": 14, "name": "Old test product", "is_ignored": True},
    ],
    "/store/products/11": {"sync_variants": [v(111, "4700 Enterprises Crew Shirt / Black / M", "Black", "M", "27.50"), v(112, "4700 Enterprises Crew Shirt / Black / 2XL", "Black", "2XL", "30.00")]},
    "/store/products/12": {"sync_variants": [v(121, "4700 Chrome Hoodie / Black / L", "Black", "L", "49.95", 146), v(122, "4700 Chrome Hoodie / Forest / L", "Forest", "L", "49.95", 146),
                                             v(123, "4700 Chrome Hoodie / Black / S", "Black", "S", "49.95", 146)]},
    "/store/products/13": {"sync_variants": [{"id": 131, "name": "4700 Dad Hat / Khaki", "retail_price": "24.00", "product": {"product_id": 206}, "files": []}]},
    "/products/71": {"variants": [{"color": "Black", "color_code": "#0c0c0c"}]},
    "/products/146": {"variants": [{"color": "Forest", "color_code": "#22402a"}]},
    "/products/206": {"variants": [{"color": "Khaki", "color_code": "#b8a47a"}]},
}
printful_sync._get = lambda path, token: STORE[path]
os.environ["PRINTFUL_API_TOKEN"] = "fake"
sys.argv = ["build.py", "--site-only"]
runpy.run_path(str(ROOT / "src" / "build.py"), run_name="__main__")
