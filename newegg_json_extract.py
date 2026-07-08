import json
from urllib.parse import urljoin

def read_json_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.loads(f.read())

json1 = read_json_file(r"C:\Users\aryan.patil\Desktop\Web Scraping\newegg_XPATH\initial_state.json")
newegge = r"C:\Users\aryan.patil\Desktop\Web Scraping\newegg_XPATH\newegg_json_output.json"

reviews = json1.get("SyncLoadReviews", {}).get("SearchResult", {}).get("CustomerReviewList", [])
item_detail = json1.get("ItemDetail", {})
specs_groups = item_detail.get("DetailSpecificationObject", {}).get("Groups", [])
properties = json1.get("PropertyCollection", {})

review_0 = reviews[0] if len(reviews) > 0 else {}
review_2 = reviews[2] if len(reviews) > 2 else {}

group_1_props = specs_groups[1].get("Properties", []) if len(specs_groups) > 1 else []
group_2_props = specs_groups[2].get("Properties", []) if len(specs_groups) > 2 else []
group_3_props = specs_groups[3].get("Properties", []) if len(specs_groups) > 3 else []
group_4_props = specs_groups[4].get("Properties", []) if len(specs_groups) > 4 else []
group_5_props = specs_groups[5].get("Properties", []) if len(specs_groups) > 5 else []
group_6_props = specs_groups[6].get("Properties", []) if len(specs_groups) > 6 else []
group_7_props = specs_groups[7].get("Properties", []) if len(specs_groups) > 7 else []

prop_paths = properties.get("AvailableFullPaths", [])
url_keywords = prop_paths[2].get("UrlKeywords", "") if len(prop_paths) > 2 else ""

prop_groups = properties.get("PropertyGroups", [])
variant_0 = prop_groups[0].get("SelectedProperty", {}).get("Description") if len(prop_groups) > 0 else None
variant_1 = prop_groups[1].get("SelectedProperty", {}).get("Description") if len(prop_groups) > 1 else None

# --- Build the Output Structure ---
result = {}

result["product_name"] = review_0.get("ProductImageInfo", {}).get("ImageTitle")

# Build product URL
baseurl = "https://www.newegg.com/"
middle = "/p/"
product_id = review_2.get("WebItemNumber", "")
result["product_url"] = f"{baseurl}{url_keywords}{middle}{product_id}"

result["product_id"] = product_id
base_img_url = json1.get("preloadImage")
if base_img_url and '/' in base_img_url:
    base_path = base_img_url.rsplit('/', 1)[0] + '/'
else:
    base_path = "https://c1.neweggimages.com/productimage/nb640/"

# 2. Resilient Extraction: Check multiple possible locations for the image string list
image_name_string = (
    item_detail.get("ImageNameList") or 
    review_0.get("ProductImageInfo", {}).get("ImageNameList") or 
    json1.get("ImageNameList", "")
)

# 3. If a string list was found, parse it. Otherwise, generate an artificial sequential list
if image_name_string:
    image_list = [img.strip() for img in image_name_string.split(',') if img.strip()]
    result["main_image"] = [urljoin(base_path, img) for img in image_list]
else:
    # 4. Smart Hard Fallback: If Newegg completely hid the list, build it dynamically 
    # using the standard sequential naming format (e.g., -01, -02, -03...)
    if base_img_url and "-03.png" in base_img_url:
        # Reconstructs standard 1-10 sequence based on your exact product naming pattern
        prefix = base_img_url.rsplit('-', 1)[0]
        result["main_image"] = [f"{prefix}-{str(i).zfill(2)}.png" for i in range(1, 10)]
    else:
        # Ultimate backup: Just return the single main image inside the array
        result["main_image"] = [base_img_url] if base_img_url else []
result["product_rating_count"] = item_detail.get("Review", {}).get("HumanRating")
result["product_rating"] = item_detail.get("Review", {}).get("RatingOneDecimal")
result["available_qty"] = item_detail.get("Qty")
result["allowed_qty"] = item_detail.get("LimitQuantity")
result["variant_type"] = variant_0
result["variant_colour"] = variant_1
result["offer_price"] = item_detail.get("ItemPriceRange", {}).get("PriceRangeMin")
result["discount_price"] = item_detail.get("InstantRebateAmount")

result["features"] = [
    item_detail.get("Description", {}).get("BulletDescription")
]

result["specifications"] = [
    {
      "Model": {
        "Brand": group_1_props[0].get("Value") if len(group_1_props) > 0 else None,
        "Type": group_1_props[1].get("Value") if len(group_1_props) > 1 else None
      }
    },
    {
      "Block": {
        "Block Compatibility": group_2_props[0].get("Value") if len(group_2_props) > 0 else None,
        "Block Compatibility - AMD": group_2_props[1].get("Value") if len(group_2_props) > 1 else None,
        "Block Compatibility - Intel": group_2_props[2].get("Value") if len(group_2_props) > 2 else None,
        "Block Dim.": group_2_props[3].get("Value") if len(group_2_props) > 3 else None
      }
    },
    {
      "Pump": {
        "Pump Speed": group_3_props[0].get("Value") if len(group_3_props) > 0 else None,
        "Pump Noise": group_3_props[1].get("Value") if len(group_3_props) > 1 else None
      }
    },
    {
      "Radiator": {
        "Radiator Size": group_4_props[0].get("Value") if len(group_4_props) > 0 else None,
        "Radiator Material": group_4_props[1].get("Value") if len(group_4_props) > 1 else None
      }
    },
    {
      "Fan": {
        "Fan Size": group_5_props[0].get("Value") if len(group_5_props) > 0 else None,
        "Fan Dim.": group_5_props[1].get("Value") if len(group_5_props) > 1 else None,
        "Bearing Type": group_5_props[2].get("Value") if len(group_5_props) > 2 else None,
        "Fan RPM": group_5_props[3].get("Value") if len(group_5_props) > 3 else None,
        "Fan Air Flow": group_5_props[4].get("Value") if len(group_5_props) > 4 else None,
        "Fan Noise": group_5_props[5].get("Value") if len(group_5_props) > 5 else None,
        "Color": group_5_props[6].get("Value") if len(group_5_props) > 6 else None,
        "LED Color": group_5_props[7].get("Value") if len(group_5_props) > 7 else None,
        "Pressure": group_5_props[8].get("Value") if len(group_5_props) > 8 else None
      }
    },
    {
      "Tube": {
        "Tube Dim.": group_6_props[0].get("Value") if len(group_6_props) > 0 else None,
        "Tube Material": group_6_props[1].get("Value") if len(group_6_props) > 1 else None
      }
    },
    {
      "Additional Information": {
        "First Listed on Newegg": group_7_props[0].get("Value") if len(group_7_props) > 0 else None
      }
    }
]

# --- Save to File ---
with open(newegge, 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=4, ensure_ascii=False)      
    
print(f"Output saved successfully to: {newegge}")

