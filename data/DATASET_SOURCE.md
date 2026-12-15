# Dataset Source

- **Dataset:** Microsoft COCO, val2017 split (official download page: https://cocodataset.org/#download)
- **Subset used:** 300–500 images curated from the 5,000-image val2017 split (stratified so every target class has at least 80 instances). The exact selection is recorded in `subset_manifest.csv` once curation is complete.
- **Target classes:** person, bicycle, car, motorcycle, bus, truck
- **Raw data is not redistributed in this repository.** Download val2017.zip (1 GB) and annotations_trainval2017.zip (241 MB) from the official source, then extract only the files listed in the manifest.
- **License note:** COCO images originate from Flickr and carry per-image licenses; annotations are distributed by the COCO consortium. Always attribute the source and do not redistribute the image set.
