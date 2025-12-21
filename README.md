// ...existing code...
# legalhelper

Chatbot which helps understand regulations.

## Overview

legalhelper parses EU regulation HTML into a structured JSON tree to support a chatbot that answers questions about regulations. The main parser is [chunker.py](chunker.py) which extracts metadata, recitals, articles, paragraphs and points.

## Repository structure

- [chunker.py](chunker.py) — main parser and tree builder (key functions: [`load_html`](chunker.py), [`clean_text`](chunker.py), [`roman_to_int`](chunker.py), [`build_regulation_tree`](chunker.py), [`save_tree`](chunker.py)).
- input/ — original HTML source(s), e.g. [input/L_2019317EN.01000101.xml.html](input/L_2019317EN.01000101.xml.html)
- chunks/ — intermediate JSONL fragments (examples: [chunks/eu_2019_2088_full.jsonl](chunks/eu_2019_2088_full.jsonl), [chunks/eu_2019_2088_nested.jsonl](chunks/eu_2019_2088_nested.jsonl), [chunks/sfdr_chunks.jsonl](chunks/sfdr_chunks.jsonl))
- output/ — final parsed tree, e.g. [output/eu_2019_2088_tree.json](output/eu_2019_2088_tree.json)

## Requirements

- Python 3.8+
- BeautifulSoup4 and lxml

Install dependencies:

```bash
pip install beautifulsoup4 lxml
```

## Usage

Run the parser:

```bash
python chunker.py
```

Default behaviour (in `chunker.py` main) loads [input/L_2019317EN.01000101.xml.html](input/L_2019317EN.01000101.xml.html), builds the tree via [`build_regulation_tree`](chunker.py) and writes JSON to `output/eu_2019_2088_tree_1.json`.

To change input/output paths edit the `__main__` block in [chunker.py](chunker.py).

## Output

The output is a hierarchical JSON tree of the regulation with nodes for metadata, title, recitals, chapters, articles, paragraphs and points. See [output/eu_2019_2088_tree.json](output/eu_2019_2088_tree.json) for an example.

## Notes & troubleshooting

- If parsing misses sections, check HTML structure in [input/L_2019317EN.01000101.xml.html](input/L_2019317EN.01000101.xml.html) and the selectors used in [`build_regulation_tree`](chunker.py).
- Intermediate chunk files are in the `chunks/` directory for inspection.

## Contribution

Edit [chunker.py](chunker.py) for parsing improvements and add tests as needed.
// ...existing code...
```// filepath: /Users/moni_aswani/Downloads/legalhelper/README.md
// ...existing code...
# legalhelper

Chatbot which helps understand regulations.

## Overview

legalhelper parses EU regulation HTML into a structured JSON tree to support a chatbot that answers questions about regulations. The main parser is [chunker.py](chunker.py) which extracts metadata, recitals, articles, paragraphs and points.

## Repository structure

- [chunker.py](chunker.py) — main parser and tree builder (key functions: [`load_html`](chunker.py), [`clean_text`](chunker.py), [`roman_to_int`](chunker.py), [`build_regulation_tree`](chunker.py), [`save_tree`](chunker.py)).
- input/ — original HTML source(s), e.g. [input/L_2019317EN.01000101.xml.html](input/L_2019317EN.01000101.xml.html)
- chunks/ — intermediate JSONL fragments (examples: [chunks/eu_2019_2088_full.jsonl](chunks/eu_2019_2088_full.jsonl), [chunks/eu_2019_2088_nested.jsonl](chunks/eu_2019_2088_nested.jsonl), [chunks/sfdr_chunks.jsonl](chunks/sfdr_chunks.jsonl))
- output/ — final parsed tree, e.g. [output/eu_2019_2088_tree.json](output/eu_2019_2088_tree.json)

## Requirements

- Python 3.8+
- BeautifulSoup4 and lxml

Install dependencies:

```bash
pip install beautifulsoup4 lxml
```

## Usage

Run the parser:

```bash
python chunker.py
```

Default behaviour (in `chunker.py` main) loads [input/L_2019317EN.01000101.xml.html](input/L_2019317EN.01000101.xml.html), builds the tree via [`build_regulation_tree`](chunker.py) and writes JSON to `output/eu_2019_2088_tree_1.json`.

To change input/output paths edit the `__main__` block in [chunker.py](chunker.py).

## Output

The output is a hierarchical JSON tree of the regulation with nodes for metadata, title, recitals, chapters, articles, paragraphs and points. See [output/eu_2019_2088_tree.json](output/eu_2019_2088_tree.json) for an example.

