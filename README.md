# Coral colony detection and health classification

These notebooks hold the final workflow of our study, one notebook per step. A YOLOv8m detector finds the hard coral colonies in a
quadrat image, and two ResNet50 models grade each colony as LC (Living Coral), PB (Partially Bleached), DC (Dead Coral), or DCA (Dead
Coral with Algae). The researchers drew the boxes and gave the labels, and marine biologists reviewed the work.

## Where to start

Open `final_workflow/00_index.ipynb` for the list of steps, then run the notebooks in order from 01 to 14. `ENVIRONMENT.md` explains
the setup and how to run the two training notebooks on Google Colab.

The images and the trained models are not in this repository. The notebooks need them, with the label files, in the `data/`, `runs/`, and
`models/` folders beside `notebooks/`. Copies of the label files and all other project records are in `project/`. `START_HERE.md` explains them.

## What is in this folder

| Folder or file | What it holds |
|---|---|
| `final_workflow/` | The notebooks, saved without outputs |
| `lib/`, `train_detector.py`, `train_stage2.py` | The code files that the notebooks show or import |
| `records/` | The final settings and the saved results that the notebooks compare with |
| `requirements.txt` | The package versions |
| `ENVIRONMENT.md` | The setup and the Colab steps |

## The code files

These are copies of the working code of the project. Please do not edit them here, since `00_index` checks that they are unchanged.

| File | What it does | Notebooks |
|---|---|---|
| `lib/build_arm_c.py` | Adds the first 50 boxed CoralNet training images. | 06 |
| `lib/build_arm_d.py` | Adds the second 50 boxed CoralNet training images. | 06 |
| `lib/build_arm_e.py` | Adds the third 50 boxed CoralNet training images and writes the final training list. | 06 |
| `lib/build_boxing_v2.py` | Prepares the first 80 CoralNet images for boxing. | 05 |
| `lib/build_tint_augmented.py` | Makes one tinted copy of each Roboflow training picture. | 04 |
| `lib/combined_detector.py` | Combines the three detectors into one and sets its threshold. | 08, 11, 12, 14 |
| `lib/crop_coralnet.py` | Crops the CoralNet images to a square and keeps their metadata. | 03, 09, 10, 11, 13, 14 |
| `lib/detector_a8.py` | Runs the detectors on the 30 validation images. | 08 |
| `lib/download_roboflow.py` | Downloads a dataset from Roboflow. The access key is asked for and never saved. | 01 |
| `lib/eval_coralnet.py` | Matches the predicted boxes with the researchers' boxes and computes the detection scores. | 05, 08, 09, 10, 11, 12, 13, 14 |
| `lib/exif_crop.py` | Saves a patch with the metadata of its image. | 09, 10, 11, 13, 14 |
| `lib/for_boxing_labels.py` | Files the boxes of the later 80 images by split. | 05 |
| `lib/jpeg_meta.py` | Saves an edited picture with its original metadata. | 04 |
| `lib/make_box_today.py` | Copies the validation and test images into one folder per researcher. | 05 |
| `lib/make_box_training.py` | Copies the first 50 training images into one folder per researcher. | 05 |
| `lib/make_box_training2.py` | Chooses the second 50 training images for boxing. | 05 |
| `lib/make_for_boxing.py` | Chooses the later 80 CoralNet images for boxing. | 05 |
| `lib/make_stage2_b16.py` | Joins label batches 1 to 6. | 11 |
| `lib/make_stage2_b17.py` | Adds label batch 7 and the second look at the labels. | 11 |
| `lib/make_stage2_batch.py` | Builds the first label batch and saves its patches. | 10 |
| `lib/make_stage2_crops.py` | Splits the Stage 2 images by quadrat and cuts the detected colonies. | 09, 10, 11, 13, 14 |
| `lib/organize_coralnet.py` | Files the CoralNet images by site, depth, date, and transect. | 03 |
| `lib/prepare_detector_data.py` | Cleans, merges, and splits the two Roboflow datasets. | 02 |
| `lib/run_stage2_test.py` | Holds the shared Stage 2 tools and the scoring code. | 13 |
| `lib/stage2_a12_a14.py` | Scores the two classifiers on the validation patches. | 13 |
| `lib/stage2_a20.py` | Builds the final training file, outlines the colonies, and runs the final classifiers. | 11, 12, 14 |
| `lib/stage2_labels.py` | Turns the label sheets into label files and measures the agreement. | 11 |
| `lib/stage2_select.py` | Sets the threshold of the filter. | 13 |
| `lib/stage2_val_compare.py` | Finds the training runs of a label file. | 13 |
| `lib/v2common.py` | Holds the shared functions for paths, fingerprints, and duplicate pictures. | 01, 02, 04, 05, 06, 08, 09, 10, 11, 12, 13, 14 |
| `train_detector.py` | Trains the YOLOv8 detector. | 07 |
| `train_stage2.py` | Trains the two ResNet50 classifiers. | 11, 12, 13, 14 |
