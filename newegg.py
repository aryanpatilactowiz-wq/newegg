import os
import re
import json
import email
import html as htmlmod
from parsel import Selector

html_file_path = r"C:\Users\aryan.patil\Desktop\Web Scraping\newegg_XPATH\newegg.html"
output_folder = r"C:\Users\aryan.patil\Desktop\Web Scraping\newegg_XPATH\output"

os.makedirs(output_folder, exist_ok=True)

def load_real_html(path: str) -> str:
    with open(path, "rb") as f:
        raw = f.read()

    msg = email.message_from_bytes(raw)
    html_text = None
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                payload = part.get_payload(decode=True)
                if payload:
                    html_text = payload.decode("utf-8", errors="replace")
                    break
    if html_text is None:
        html_text = raw.decode("utf-8", errors="replace")

    if 'class="line-content"' in html_text or 'class="line-gutter-backdrop"' in html_text:
        sel = Selector(text=html_text)
        lines = sel.css("td.line-content")
        reconstructed = "\n".join("".join(l.css("*::text").getall()) for l in lines)

        prev = None
        while prev != reconstructed:
            prev = reconstructed
            reconstructed = htmlmod.unescape(reconstructed)

        return reconstructed

    return html_text


def repair_embedded_tag_quotes(raw_json: str) -> str:

    def fix_tag(m):
        tag = m.group(0)
        return re.sub(r'(?<!\\)"', r'\\"', tag)

    return re.sub(r"<[^<>]{1,300}>", fix_tag, raw_json)


def try_parse_json(raw_json: str):
    try:
        return json.loads(raw_json)
    except json.JSONDecodeError:
        repaired = repair_embedded_tag_quotes(raw_json)
        return json.loads(repaired)  # let this raise if still broken

html_text = load_real_html(html_file_path)
data = Selector(text=html_text)

script_text = data.xpath(
    '//script[contains(text(), "window.__initialState__")]/text()'
).get()

if script_text:
    match = re.search(
        r"(window\.__initialState__\s*=\s*)([\{\[\s].*[\}\]])",
        script_text,
        re.DOTALL,
    )
    if match:
        raw_json = match.group(2).strip()
        try:
            clean_data = try_parse_json(raw_json)
            out_path = os.path.join(output_folder, "initial_state.json")
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(clean_data, f, indent=4, ensure_ascii=False)
            print(f"Success! __initialState__ saved to: {out_path}")
        except json.JSONDecodeError as e:
            print(f"Failed to parse __initialState__. Error: {e}")
            debug_path = os.path.join(output_folder, "failed_initial_state_raw.txt")
            with open(debug_path, "w", encoding="utf-8") as f:
                f.write(raw_json)
            print(f"Saved raw block for debugging to: {debug_path}")
else:
    print("No window.__initialState__ script found.")

ld_json_blocks = data.xpath('//script[@type="application/ld+json"]/text()').getall()
parsed_ld_json = []
for i, block in enumerate(ld_json_blocks):
    try:
        parsed_ld_json.append(json.loads(block.strip()))
    except json.JSONDecodeError as e:
        print(f"ld+json block #{i} failed to parse: {e}")

if parsed_ld_json:
    out_path = os.path.join(output_folder, "ld_json_blocks.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(parsed_ld_json, f, indent=4, ensure_ascii=False)
    print(f"Success! {len(parsed_ld_json)} ld+json block(s) saved to: {out_path}")
else:
    print("No application/ld+json scripts found.")