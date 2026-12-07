# Data Licenses for `bench/prose/`

These files are benchmark data. They are not part of the skills and are not shipped in the `.skill` or `.zip` bundles.

- `human_en_arxiv.jsonl`: abstracts from arXiv. arXiv releases descriptive metadata, abstracts included, under CC0 1.0 (https://info.arxiv.org/help/api/tou.html). Each row keeps its arXiv identifier so the source paper stays findable.
- `human_id_wiki.jsonl`: paragraphs from Indonesian Wikipedia (https://id.wikipedia.org), licensed CC BY-SA 3.0/4.0 by their contributors. Each row's `id` names the article and revision (`idwiki:<title>@<revid>`), and the page history at that revision lists the authors. The file is redistributed unchanged except for HTML stripping, under the same CC BY-SA license; this license applies to that file only, not to the rest of the repository.
- `slop_known.jsonl`, `slop_heldout.jsonl`: written for this benchmark and released with the repository under Apache-2.0.
