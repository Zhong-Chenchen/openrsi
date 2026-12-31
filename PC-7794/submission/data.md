# Data and preprocessing

The input is 11 English Project Gutenberg plain-text e-books, downloaded 2026-12-31 UTC. The U.S. catalog identifies these works as public domain; use elsewhere depends on local law and the source's terms. Raw e-books are not included in this repository. `data/manifest.json` gives each exact request URL, byte size and SHA-256, and `scripts/fetch.py` checks the pinned bytes rather than silently updating them. The source catalogs were opened during this session. The two non-fiction collections are a genre transfer within the *same Gutenberg distribution*, not an independent platform or a controlled intervention.

| Split | Gutenberg number | Work | Catalog |
|---|---:|---|---|
| Train | 158 | Jane Austen, *Emma* | https://www.gutenberg.org/ebooks/158 |
| Train | 2701 | Herman Melville, *Moby Dick* | https://www.gutenberg.org/ebooks/2701 |
| Train | 76 | Mark Twain, *Adventures of Huckleberry Finn* | https://www.gutenberg.org/ebooks/76 |
| Train | 84 | Mary Shelley, *Frankenstein* | https://www.gutenberg.org/ebooks/84 |
| Train | 1661 | Arthur Conan Doyle, *The Adventures of Sherlock Holmes* | https://www.gutenberg.org/ebooks/1661 |
| Fiction test | 98 | Charles Dickens, *A Tale of Two Cities* | https://www.gutenberg.org/ebooks/98 |
| Fiction test | 174 | Oscar Wilde, *The Picture of Dorian Gray* | https://www.gutenberg.org/ebooks/174 |
| Fiction test | 35 | H. G. Wells, *The Time Machine* | https://www.gutenberg.org/ebooks/35 |
| Fiction test | 11 | Lewis Carroll, *Alice's Adventures in Wonderland* | https://www.gutenberg.org/ebooks/11 |
| Non-fiction test | 18 | Hamilton, Jay and Madison, *The Federalist Papers* | https://www.gutenberg.org/ebooks/18 |
| Non-fiction test | 4938 | U.S. Presidential Inaugural Addresses | https://www.gutenberg.org/ebooks/4938 |

Fiction test authors differ from the training authors. The non-fiction collections combine authors and multiple documents, and are not independent measurements of a genre population. Each full work or collection is a single analysis unit. Do not treat the thousands of words in one unit as independent replicates.

The parser decodes UTF-8 with optional BOM; discards text through the complete opening `*** START OF ... EBOOK ... ***` marker, including a wrapped marker, and discards text beginning at the closing `*** END OF ... EBOOK ... ***` marker. It retains the content in between, including front matter, tables of contents, chapter titles, editor/transcriber text and collection headings where present. It lowercases, converts curly U+2019 apostrophes to straight apostrophes, and extracts `[a-z]+(?:'[a-z]+)?`. Punctuation, numbers and hyphens are separators; non-ASCII letters are not treated as English letters. These choices are deliberately simple and affect counts; different tokenization or professionally cleaned editions may change results. The old parser counted one marker word in training book 1661; the log and `preclean_*` files preserve that attempt and the corrected version is the reported one.

The token sequence is split at zero-based positions `floor(j*N/B)`, j=0,…,B, giving lengths differing by at most one. The primary B=20 analysis retains types with **whole-text count 10–100 inclusive** and weights selected types equally. The split, frequency window and diagnostic definitions were chosen before the primary run. The B=10 and B=40 sensitivity analyses were run afterward. See `results/baseline.csv`, `results/word_scores.csv` and `results/diagnostics.json` for the exact resulting sample sizes, counts and scores.
