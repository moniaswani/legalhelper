from bs4 import BeautifulSoup
from bs4 import XMLParsedAsHTMLWarning
import warnings
import re
import json
from pathlib import Path

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

REGULATION_ID = "eu-2019-2088"


# -----------------------------
# Utilities
# -----------------------------
def load_html(path: str) -> BeautifulSoup:
    with open(path, "r", encoding="utf-8") as f:
        return BeautifulSoup(f.read(), "lxml")


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def roman_to_int(s: str) -> int:
    roman = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    total = 0
    prev = 0
    for c in reversed(s):
        val = roman[c]
        total += -val if val < prev else val
        prev = val
    return total


# -----------------------------
# Tree Builder
# -----------------------------
def build_regulation_tree(soup: BeautifulSoup) -> dict:
    regulation = {
        "id": REGULATION_ID,
        "type": "regulation",
        "children": []
    }

    # -----------------------------
    # Metadata (OJ header)
    # -----------------------------
    header_ps = soup.find_all("p", class_=re.compile(r"oj-hd-"))
    if header_ps:
        regulation["children"].append({
            "id": f"{REGULATION_ID}-metadata",
            "type": "metadata",
            "text": " ".join(clean_text(p.get_text()) for p in header_ps),
            "children": []
        })

    # -----------------------------
    # Title
    # -----------------------------
    title_div = soup.find("div", class_="eli-main-title")
    if title_div:
        regulation["children"].append({
            "id": f"{REGULATION_ID}-title",
            "type": "title",
            "text": " ".join(
                clean_text(p.get_text())
                for p in title_div.find_all("p", class_="oj-doc-ti")
            ),
            "children": []
        })

    # -----------------------------
    # Preamble (before "Whereas:")
    # -----------------------------
    preamble_div = soup.find("div", id="pbl_1")
    if preamble_div:
        parts = []
        for p in preamble_div.find_all("p", class_="oj-normal"):
            txt = clean_text(p.get_text())
            if txt == "Whereas:":
                break
            parts.append(txt)

        regulation["children"].append({
            "id": f"{REGULATION_ID}-preamble",
            "type": "preamble",
            "text": " ".join(parts),
            "children": []
        })

    # -----------------------------
    # Recitals
    # -----------------------------
    recital_group = {
        "id": f"{REGULATION_ID}-recitals",
        "type": "recital-group",
        "children": []
    }

    for div in soup.find_all("div", id=re.compile(r"rct_\d+")):
        ps = div.find_all("p", class_="oj-normal")
        if len(ps) < 2:
            continue

        m = re.search(r"\((\d+)\)", ps[0].get_text())
        if not m:
            continue

        number = int(m.group(1))
        recital_group["children"].append({
            "id": f"{REGULATION_ID}-recital-{number}",
            "type": "recital",
            "number": number,
            "text": clean_text(ps[-1].get_text()),
            "children": []
        })

    regulation["children"].append(recital_group)

    # -----------------------------
    # Chapters → Articles → Paragraphs → Points
    # -----------------------------
    chapters = []

    current_chapter = {
        "id": f"{REGULATION_ID}-pre-chapter",
        "type": "chapter",
        "title": "Articles before first chapter",
        "children": []
    }
    chapters.append(current_chapter)

    chapter_headers = soup.find_all("p", class_="oj-ti-section")

    for article_div in soup.find_all("div", id=re.compile(r"art_\d+")):
        title_tag = article_div.find("p", class_="oj-ti-art")
        if not title_tag:
            continue

        article_number = int(
            re.search(r"Article\s+(\d+)", title_tag.get_text()).group(1)
        )

        # Assign chapter by document order
        for header in chapter_headers:
            if header.sourceline and article_div.sourceline:
                if header.sourceline < article_div.sourceline:
                    m = re.match(r"CHAPTER\s+([IVXLC]+)", clean_text(header.get_text()))
                    if m:
                        chap_num = roman_to_int(m.group(1))
                        if not any(c.get("number") == chap_num for c in chapters):
                            current_chapter = {
                                "id": f"{REGULATION_ID}-chapter-{chap_num}",
                                "type": "chapter",
                                "number": chap_num,
                                "title": None,
                                "children": []
                            }
                            chapters.append(current_chapter)

        # -----------------------------
        # Article node (chapeau)
        # -----------------------------
        article_text = " ".join(
            clean_text(p.get_text())
            for p in article_div.find_all("p", class_="oj-normal", recursive=False)
        ) or None

        article_node = {
            "id": f"{REGULATION_ID}-article-{article_number}",
            "type": "article",
            "number": article_number,
            "text": article_text,
            "children": []
        }

        # -----------------------------
        # Paragraphs
        # -----------------------------
        for para_div in article_div.find_all("div", id=re.compile(r"\d+\.\d+")):
            _, pnum = para_div["id"].split(".")
            pnum = int(pnum.lstrip("0"))

            para_p = para_div.find("p", class_="oj-normal")
            para_text = None

            if para_p:
                para_text = clean_text(
                    re.sub(r"^\d+\.\s*", "", para_p.get_text())
                )

            para_node = {
                "id": f"{REGULATION_ID}-article-{article_number}-paragraph-{pnum}",
                "type": "paragraph",
                "number": pnum,
                "text": para_text,
                "children": []
            }


            # -----------------------------
            # Points (a), (b), etc.
            # -----------------------------
            for table in para_div.find_all("table"):
                tds = table.find_all("td")
                if len(tds) != 2:
                    continue

                letter = clean_text(tds[0].get_text()).strip("()").lower()
                para_node["children"].append({
                    "id": (
                        f"{REGULATION_ID}-article-{article_number}"
                        f"-paragraph-{pnum}-point-{letter}"
                    ),
                    "type": "point",
                    "point": letter,
                    "text": clean_text(tds[1].get_text()),
                    "children": []
                })

            article_node["children"].append(para_node)

        current_chapter["children"].append(article_node)

    regulation["children"].extend(chapters)
    return regulation


# -----------------------------
# Save
# -----------------------------
def save_tree(tree: dict, output_path: str):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(tree, f, ensure_ascii=False, indent=2)


# -----------------------------
# Main
# -----------------------------
if __name__ == "__main__":
    soup = load_html("input/L_2019317EN.01000101.xml.html")
    regulation_tree = build_regulation_tree(soup)
    save_tree(regulation_tree, "output/eu_2019_2088_tree_1.json")
    print("Regulation tree saved successfully.")
