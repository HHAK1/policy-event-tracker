# Master working paper — 27 December 2026

The manuscript integrates the research programme through the pinned source commit `878aa9c4401c91efadd436862f81d58936b32b51`. Preliminary, AI-assisted, not peer-reviewed. The final PDF and companion evidence package are delivered separately to the author; this directory is the editable source and figure/PDF build code.

To regenerate the manuscript figures and paper, from this directory run:

```sh
python -m pip install -r requirements.txt
mkdir -p evidence
ln -s ../../../research evidence/research
python figures.py
python build_pdf.py Armenia_Strategic_Autonomy_Master_Paper.pdf
```

The original derived inputs are under research/identification in the pinned source tree. Pandoc, Poppler, Liberation and DejaVu fonts required. Exact gap decomposition is checked by figures.py. This reproduces the manuscript from derived outputs, not full raw-data estimators. For the upstream audit see research/REPLICATION_INDEX.md. Raw restricted datasets are not included.
