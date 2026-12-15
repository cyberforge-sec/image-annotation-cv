# Dataset Source

- **Dataset:** Microsoft COCO, val2017 split (official download page: https://cocodataset.org/#download)
- **Subset used:** I curated 400 images from the 5,000-image val2017 split, stratified so each target class has at least 80 instances. `subset_manifest.csv` lists the selection.
- **Target classes:** person, bicycle, car, motorcycle, bus, truck
- **I do not redistribute raw data in this repository.** Download val2017.zip (1 GB) and annotations_trainval2017.zip (241 MB) from the official source. Extract only the files the manifest lists.
- **License note:** COCO images come from Flickr under per-image licenses. The COCO consortium distributes the annotations. Attribute the source; do not redistribute the image set.
