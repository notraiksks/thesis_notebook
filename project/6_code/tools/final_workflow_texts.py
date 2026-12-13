"""final_workflow_texts.py -- the short markdown texts of the final_workflow notebook set (Rai, 2026-12-13): one entry per markdown
cell, in order. build_process_notebooks.py replaces the generated markdown of notebooks/final_workflow/ with these and stops if the
number of cells differs. In an entry, {names} is filled with the shared code files the notebook imports. Style: writeup/WRITING_RULES.md
(short, complete sentences, American spelling, "researchers" for the people who boxed and labeled, marine biologists reviewed)."""

LIBS = "**Shared code files.** This notebook imports {names} from the notebooks folder."
IMPORTED = "**Imported files.** Every code file this notebook used should come from the notebooks folder."

TEXTS = {
    "00_index.ipynb": [
        """# Coral colony detection and health classification: the final workflow

These notebooks hold the final workflow of our study, one notebook per step. A YOLOv8m detector finds the hard coral colonies in a
quadrat image, and two ResNet50 models grade each colony. The first model is a filter that separates CORAL from OTHERS. The second
model labels each coral colony as LC (Living Coral), PB (Partially Bleached), DC (Dead Coral), or DCA (Dead Coral with Algae).

Each notebook builds or trains its step again from the original inputs and compares the result with the original files. The outputs go
to `reproduction/final_workflow/`, and the original folders are never changed.

| Notebook | Step | Runs on |
|---|---|---|
| 01 | Checking the two Roboflow downloads | CPU |
| 02 | Building the detector dataset | CPU |
| 03 | Cropping and filing the CoralNet images | CPU |
| 04 | Making the tinted copies of the training pictures | CPU |
| 05 | Preparing the boxed CoralNet images | CPU |
| 06 | Building the detector training list | CPU |
| 07 | Training the three detectors | GPU |
| 08 | Combining the three detectors and setting the threshold | CPU |
| 09 | Splitting the Stage 2 images by quadrat | CPU |
| 10 | Cutting the colony patches | CPU |
| 11 | Building the labeled training file | CPU |
| 12 | Outlining the colonies and training the six classifiers | GPU |
| 13 | Setting the filter threshold | CPU |
| 14 | Running the complete pipeline on one image | CPU |

Run the notebooks in order, since each one uses what the earlier ones made. `notebooks/ENVIRONMENT.md` explains the setup and how to
run notebooks 07 and 12 on Google Colab. With `V2_QUICK_CHECK=1`, every notebook runs on a CPU with tiny training runs. This checks the
code, but the numbers of the trained models have no meaning.""",
        """## Is the code in the notebooks the code that ran?

Most code cells show functions copied from the working files of the project. The cell below compares each of them with the file it was
copied from. It compares what the code does and ignores the comments, so any real change is caught.""",
        """**Shared code files.** The notebooks also import some `.py` files from the notebooks folder. Each one is compared with its working file
in `ops/`, when that folder is present.""",
        """## Software

These are the versions on the machine that ran this notebook. `notebooks/requirements.txt` lists the versions to install.""",
    ],
    "01_downloads.ipynb": [
        """# 01 · Checking the two Roboflow downloads

The detector learned from two public Roboflow Universe datasets, Coral Quadrat 2 and Coral Quadrat MD (CC BY 4.0), together with our own
boxed CoralNet images. Both datasets were exported in YOLOv8 format without resizing or augmentation, so that every change to the
pictures happens in our own steps.

Downloading them again needs a Roboflow access key. This notebook shows the download code and checks that the files in `data/raw` still
match the records written on the day of the download.""",
        LIBS,
        """## The download code

`download` requests the export, downloads the zip file, unpacks it safely, and writes a record with the date, the settings, and the
fingerprint of the zip file. The access key is asked for when the code runs and is never saved or printed.""",
        """## Check of the downloads

The table puts the record of each download beside the files that are on disk now. The number of pictures, the splits, and the
fingerprints should all agree.""",
        """Each Roboflow zip file lists `data.yaml` three times, so it has two more entries than the folder has files. Nothing is missing.""",
        IMPORTED,
    ],
    "02_detector_dataset.ipynb": [
        """# 02 · Building the detector dataset

The two downloads are merged into one dataset with a single class, coral, since the detector only has to find the colonies. The mushroom
class is out of scope and is dropped, together with boxes that cover almost the whole picture. Duplicate pictures are grouped, and each
group goes to one split (80% training, 10% validation, and 10% test), so that copies of one picture never appear in two splits.

Every picture is also compared with the CoralNet images, so that none of them enters the Roboflow data unnoticed. The dataset is built
again at the end and compared with `data/detector`.""",
        LIBS,
        """## 1. Reading the downloads

`read_export` reads every picture and its labels. Classes are matched by name and not by number, and labels drawn as outlines are
converted to boxes.""",
        """## 2. Cleaning the boxes

`clean_boxes` checks the boxes of each picture and drops the ones that cover almost the whole picture.""",
        """## 3. Duplicates, groups, and the split

Two pictures are treated as copies when their difference hashes are nearly identical. Flipped and rotated copies are found the same
way. Each group of copies is assigned whole to one split with a fixed seed.""",
        """## 4. The CoralNet look-alike check

Every picture is compared with reference CoralNet images using the same hash. The close matches were checked by eye and were different
scenes, so this check excluded no picture.""",
        """## 5. Putting it together

`build` runs the steps above in order. It also checks that no group or picture appears in two splits and that every box lies inside its
picture.""",
        """## 6. Writing the dataset

`write` saves each picture under a new name with its fingerprint, and its labels are saved in YOLO format.""",
        """## Building it again

The settings come from `datasets.json`, and the new dataset is written to `reproduction/`.""",
        """## Comparison with the original dataset

The pictures, the labels, `manifest.csv`, and `data.yaml` should be identical. The report files are compared separately because they
also record the time they were written.""",
        """**The dataset in numbers.** The first table follows the pictures from the downloads to the final dataset, and the second one counts the
pictures and boxes of each split.""",
        IMPORTED,
    ],
    "03_coralnet_photos.ipynb": [
        """# 03 · Cropping and filing the CoralNet images

The study uses 1,796 CoralNet quadrat images. The top 10% of each image was removed, and the rest was cropped to a centered square. This
takes away the blurriest edges and most of the measuring tape. The images were then filed by site, depth, month, and transect.

The uncropped originals are not included here. The notebook therefore checks every cropped image against the crop log and builds the
folder layout again from the survey metadata.""",
        """## 1. The crop

`crop_box` is the crop rule. `crop_bytes` crops one image and keeps its metadata.""",
        """## 2. The folder layout

`plan` works out the folder of each image. The site and depth come from the station name and the recorded depth, and the month and
transect come from the survey metadata.""",
        """## Check of every image against the crop log

The cell checks that each crop follows the rule, that each image has the recorded size, and that no file has changed since it was
cropped.""",
        """## Check of the folder layout

The layout is worked out again and compared with the present folders. The table counts the images of each site, depth, and month.""",
    ],
    "04_tinted_copies.ipynb": [
        """# 04 · Tinted copies of the training pictures

The CoralNet images have a strong blue-green tint, while the Roboflow pictures are nearly neutral in color. To prepare the detector for
this difference, each Roboflow training picture gets one extra copy with the water color of a randomly drawn CoralNet image.

Only the two color channels of the LAB color space are shifted. Brightness and shapes stay the same, so the boxes of the picture stay
valid for its copy. The copies are made again with the same seed and compared with `data/detector-tint`.""",
        LIBS,
        """## The code

`ab_stats` measures the color of an image, `tint` transfers that color to a picture, and `main` writes one tinted copy for each training
picture. Validation and test images never lend their color.""",
        """## Making the copies again

The random draw uses a fixed seed, so each picture gets the color of the same CoralNet image as before.""",
        """## Comparison with the original

The new pictures and labels are compared file by file with the original ones.""",
        """**Example.** A Roboflow training picture on the left and its tinted copy on the right.""",
        IMPORTED,
    ],
    "05_researcher_boxes.ipynb": [
        """# 05 · The boxed CoralNet images

The researchers drew a box around every hard coral colony on 210 square-cropped CoralNet images, divided into 150 training, 30
validation, and 30 test images. Each image was assigned to one researcher, except for 10 test images that both researchers boxed
independently. For 78 of the last 80 images, the researchers started from the boxes of a detector and corrected them. Marine biologists
reviewed the work.

This notebook builds the image packages and the file with the validation boxes again. No test box is scored here.""",
        LIBS,
        """## 1. The first package of 80 images

The first package holds 50 training, 10 validation, and 20 test images. `main` copies each selected image, checks it against the crop
log, and writes `selection.csv` and the boxing sheet.""",
        """The new folder path of each image (notebook 03) was added later as `v2_relpath`. The researchers also filled in some columns of the
sheet, so only the columns that the script writes are compared.""",
        """## 2. The folders for each researcher

Each researcher received folders with the assigned images, one for the validation and test images and one for the training images. Every
copy is checked by its fingerprint.""",
        """The sheets and README files in these folders were filled in by hand, so they are left out of the comparison.""",
        """## 3. The second set of 50 training images

`select` draws one image per new quadrat with a fixed seed, spread over the six site and depth groups.""",
        """## 4. The validation boxes

The researchers exported their boxes in COCO format. `build_gt` reads these exports and keeps the boxes of the validation images.
Building the same file for the test images requires a typed approval phrase.""",
        """## 5. The third package of 80 images

This package adds 50 training, 20 validation, and 10 test images. `select` again draws one image per new quadrat with a fixed seed,
spread over the site and depth groups and both survey months.""",
        """The README of the package was edited by hand, so it is left out of the comparison.""",
        """## 6. The two images boxed later

Two test images were boxed later by the other researcher, and `extra` makes their folder. Only the images are compared.""",
        """## 7. The returned boxes

`place` checks the researchers' exports and copies the boxes of each image, unchanged, into the label folder of its split. The table
counts the boxes of each folder.""",
        """## 8. The 30 validation images

`build_det_val30` joins the boxes of the 10 earlier and the 20 later validation images into one file. Notebook 08 uses this file to set
the threshold of the detector.""",
        IMPORTED,
    ],
    "06_training_set.ipynb": [
        """# 06 · The detector training list

The final training list, E3x, holds the 223 Roboflow training pictures, their 223 tinted copies, and the 150 boxed CoralNet training
images. The CoralNet images are listed three times so that the detector sees them more often, since they are the kind of image it has to
work on.

The CoralNet images were added in three sets of 50, named C, D, and E. Their boxes are converted from COCO to YOLO format, and each image
is checked against its assigned researcher and against the validation and test quadrats. The sets and the final list are built again and
compared with the original folders.""",
        LIBS,
        """## 1. Set C, the first 50 training images

`main` copies the images, converts their boxes, and writes `manifest.csv` with the fingerprint of every file, so that each set can be
recognized later.""",
        """## 2. Set D, the second 50 training images

Set D is built in the same way. The script also writes a list with only sets C and D, which the final list below replaces.""",
        """## 3. Set E, the third 50 training images, and the final list

Set E uses the boxes placed in notebook 05. The final E3x list names the training folders, with the three CoralNet sets repeated three
times, and copies no image.""",
        """## Comparison with the originals

On Windows the files should be identical. On Linux the label files end their lines differently, so `same_list` compares the lists row by
row. The last lines print the final training list.""",
        IMPORTED,
    ],
    "07_detector_training.ipynb": [
        """# 07 · Training the detector

YOLOv8m, pretrained on COCO, is trained on the E3x list at 1,280 pixels with the AdamW optimizer. Training runs for up to 100 epochs and
stops early after 20 epochs without improvement. The best epoch on the Roboflow validation split is kept. The training is done with
three seeds (0, 1, and 2), which gives the three detectors that notebook 08 combines.

This notebook needs an NVIDIA GPU (about 2 to 2.5 hours on a Colab L4). Running it again resumes an interrupted run and skips the
finished ones.""",
        """## The training code

`train_one` trains one detector. It gives each run an identity based on the recipe, the training list, the starting weights, and the seed.
With this identity it can skip a finished run or resume an interrupted one, and it writes a record of every run.""",
        """## Training the three detectors

The first cell prepares the settings and the starting weights, and the second cell trains the three seeds one after another.""",
        """**The new and the original detectors.** The table shows the scores of the best epoch on the Roboflow validation split, beside the original
detector with the same seed. Small differences are normal, since training on a GPU is not exactly repeatable.""",
        """**Training curves.** The mAP50 on the Roboflow validation split after each epoch, for the new detectors (solid) and the original ones
(dashed).""",
    ],
    "08_detector_thresholds.ipynb": [
        """# 08 · Combining the three detectors and setting the threshold

The three detectors of notebook 07 are combined into one. A colony is kept only when all three detectors found it. The threshold of the
combined detector is then set on the 30 validation images as the value with the highest recall while the precision stays at 67% or
above.

Everything runs on a CPU, and no test image is used here.""",
        LIBS,
        """## 1. The researchers' boxes

`load_gt` reads the boxes of the validation images from notebook 05. Any other split requires a typed approval phrase.""",
        """## 2. Running one detector

`predict` runs a detector on each whole image at 1,280 pixels. It keeps every box with a confidence of at least 1%, since the threshold
is applied later.""",
        """## 3. Running a detector on both image folders

The 30 validation images lie in two folders. `predict_files` runs the detector on each folder and joins the results.""",
        """## The three detectors on the 30 validation images

The new detectors are run on every image, and the saved predictions of the original detectors are loaded beside them.""",
        """## 4. Matching the boxes

A predicted box counts as correct when it overlaps a box of the researchers with an IoU of at least 0.5. On images boxed by both
researchers, each one counts for half.""",
        """## 5. The combined detector

`combine` groups the boxes of the three detectors that overlap with an IoU of at least 0.5 and keeps the groups that all three found.
The final box is the average of the group, weighted by confidence. `threshold_and_loo` sets the threshold, and it also scores each image
with a threshold set on the other 29, so that no image helps to choose its own threshold.""",
        """## The new and the original combined detector

The predictions of the original detectors should give the final threshold of 51.4% again. The table compares the recall, precision, and
F1-score of the two combined detectors.""",
        IMPORTED,
    ],
    "09_stage2_pool_split.ipynb": [
        """# 09 · Images for Stage 2 and the quadrat split

Stage 2 starts from the CoralNet images that are not on the exclusion list and not in a quadrat of the detector's first validation and
test images. The split is drawn by quadrat, so that patches of the same place stay together, and 20% of the quadrats of each site and
depth group go to validation.

The split is drawn again with the same seed and compared with the original `quadrat_splits.csv`.""",
        LIBS,
        """## The code

`pool_images` builds the pool of usable images, and `quadrat_splits` draws the split with a fixed seed.""",
        """## Drawing the split again

The quadrats of the pool should receive the same split as before. The saved file also lists some quadrats that were added later.""",
        """## The images of the final training file

Some labeled patches come from images outside the pool, which the first table counts. The second table shows how many of the detector's
validation and test images also appear in Stage 2. No Stage 2 test image is used. No image has patches in both splits, but five quadrats
do, from different images of the same quadrat.""",
        IMPORTED,
    ],
    "10_stage2_patches.ipynb": [
        """# 10 · Cutting the colony patches

Each detected box was enlarged by 10% on each side, clipped to the image, and saved at the resolution of the image as a JPEG patch. The
researchers labeled each patch from a larger view of the image with the box drawn in red, so that they could also see the surroundings.

The patches were selected in nine batches. Several of the later batches held more patches that a model had predicted as one of the rarer
classes, so that every class had enough examples. Every selected box is recorded in `crops.csv`, and this notebook cuts all the patches
and views again from these records.""",
        LIBS,
        """## 1. The crop rule

`crop_box` enlarges a box by the given share of its size and keeps it inside the image.""",
        """## 2. Saving a patch and its view

`save_crop_and_view` saves the patch for the model and the view for the researchers, both with the metadata of the image.""",
        """## Cutting every patch again

Each image is opened once, and its patches and views are saved from the recorded boxes. The first table counts the patches with the
recorded fingerprint, and the second one compares every file with the original. The 300 extra views of batch 8 belong to patches of
earlier batches that were labeled a second time.""",
        """## Images used by both stages

Some of these images were also used to train the detector, which the cell counts. No Stage 2 test image was used to train either stage.""",
        IMPORTED,
    ],
    "11_stage2_labels.ipynb": [
        """# 11 · The labeled training file

The researchers labeled each patch as LC, PB, DC, DCA, OTHERS, or UNSURE, and marine biologists reviewed the work. The UNSURE patches are
left out of the training. This notebook reads the label sheets, checks them, and joins them step by step into the final training file,
`b20`.

Every file is built again and compared with the original. No test label is read here.""",
        LIBS,
        """## 1. Reading the label sheets

`read_sheet` refuses unknown codes, empty labels, and repeated IDs. `agreement` measures how often the two researchers gave the same label
to the same patch.""",
        """## 2. Applying the second look at the labels

The researchers looked at the labels of batches 4 to 7 a second time. `review` applies the labels that were changed and keeps the earlier
label of every other patch.""",
        """## Reading the sheets again

The sheets and their keys are copied into `reproduction/`, and the code runs there, so the original files are not touched.""",
        """## 3. Joining batches 1 to 6

`check` stops the script unless every patch appears once, every split follows the quadrat split of notebook 09, and no patch comes from
a test image. The result is saved as `b16`.""",
        """## 4. Adding batch 7 and the second look

The training patches of batch 7 and the changed labels are added, and the result is saved as `b17`. The script confirms that only the
expected patches were added and that no image has patches in both splits.""",
        """## Comparison with the originals

Every file made so far is compared with its original.""",
        """**The labels in numbers.** The first table shows how many labels changed in the second look, and the second one shows the agreement between
the two researchers on the patches of batches 1 and 2 that both labeled.""",
        """## 5. The final training file

`label_chain` finishes the file in four steps. It leaves out the patches whose longer side is under 100 pixels, adds the PB, DC, and DCA
patches of batch 8, and adds the LC and OTHERS patches of batch 9. Last, it applies the reviewed validation labels and the corrected
training labels. The 474 validation patches of this review were checked with the model output shown, and 184 of their labels changed.""",
        """**The final training file in numbers.** The tables show the patches by split and class, the patches of each batch, and the changes of the
validation review.""",
        IMPORTED,
    ],
    "12_stage2_training.ipynb": [
        """# 12 · Training the two classifiers

Stage 2 uses two ResNet50 models pretrained on ImageNet, and each one is trained with three seeds. The filter separates CORAL from OTHERS
and sees each patch in its original colors. The health model labels each coral patch as LC, PB, DC, or DCA. It sees the patch with a
grayscale background, so that it looks at the colony more than its surroundings. SAM 2.1 outlines the colony for this step.

Training uses the AdamW optimizer with a learning rate of 0.0001 and batches of 32. It stops early after 8 epochs without improvement on
the 1,245 validation patches. The notebook needs an NVIDIA GPU (about 2.7 hours on a Colab T4 with High-RAM, plus about 40 minutes for
the outlines). Each finished run is saved at once, so a dropped session loses only the run in progress.""",
        LIBS,
        """## 1. Preparing the patches

`letterbox` resizes a patch to 224 pixels on its longer side and pads it to a square, so its shape is not distorted. `transforms` adds
the training augmentation. Hue and saturation are never changed, since the health of a colony is judged from its color.""",
        """## 2. Training one model

`run_one` refuses any test patch, sets every seed, and trains one model. It keeps the best epoch on the validation patches and saves a
record of the run.""",
        """## 3. The colony outline and the stored inputs

`sam_outline` draws the outline from the detected box and cleans it. When the outline covers less than 5% of the box, the whole patch
stays in color. `composite` keeps the colony in color and converts the background to grayscale, and `make_caches` stores the exact
224-pixel inputs of both models.""",
        """## Outlines, stored inputs, and the six runs

The cell first confirms that the labels are those of notebook 11 and that the patch table fits the patches. It then draws and stores the
outlines and trains the three filters and the three health models. The table compares each new run with the original one.""",
        """**Training curves.** The new runs (solid) and the original runs (dashed) after each epoch. Below them is one patch in its original colors
and with its grayscale background.""",
        IMPORTED,
    ],
    "13_stage2_final_setup.ipynb": [
        """# 13 · The final setup and the filter threshold

Each patch is shown to the three filters and the three health models in eight versions, which are the four rotations and their mirrored
copies. The class probabilities are then averaged. A patch is labeled OTHERS when its averaged OTHERS probability reaches the threshold,
and it otherwise receives the most likely health class.

The threshold is the smallest value that keeps at least 95% of the coral patches as coral on the 1,245 validation patches. The scores here
are optimistic, since the same patches stopped the training and set the threshold.""",
        LIBS,
        """## 1. The threshold rule

`filter_threshold` finds the threshold from the averaged OTHERS probabilities.""",
        """## 2. The score

Macro-F1 is the mean F1-score of LC, PB, DC, and DCA, so each class counts the same no matter how many patches it has. A coral patch
labeled OTHERS counts as an error.""",
        """## 3. The cascade

`cascade` sets the threshold, applies the filter and then the health model, and returns the scores.""",
        """## The new and the original models

The saved outputs of the original models and the outputs of the new models from notebook 12 go through the same steps. The final setup of
the new models is saved for notebook 14.""",
        """The row of the original models should show a threshold of 66.3% and a macro-F1 of 78.4%. The rows of the new models show whether the
workflow trains again to the same level.""",
        IMPORTED,
    ],
    "14_stage2_test.ipynb": [
        """# 14 · The complete pipeline on one image

This notebook runs the whole workflow on one image. The combined detector finds the colonies, and each box is cut like the training
patches. The filter separates CORAL from OTHERS, SAM 2.1 outlines each colony, and the health model labels it.

The image comes from the validation split. The last table collects the comparisons of the new models with the original ones on validation
data. No test image is used.""",
        LIBS,
        """## 1. The combined detector

`CombinedDetector` loads the three detectors, checks their fingerprints, and combines their boxes as in notebook 08.""",
        """## 2. Stage 2 on one image

`GrayStage2` loads the six classifiers and SAM 2.1. `colony_crop` cuts each patch like the training patches. In the figure, each box is
drawn in the color of its class, and the table lists the probabilities of each colony.""",
        """## 3. The new and the original models

The table collects what notebooks 07, 08, 12, and 13 measured on validation data. Small differences are expected, since the models were
trained again.""",
        """The Stage 2 rows use the same patches that stopped the training and set the threshold. They show that the workflow trains again to the
same level, not that one set of models is better.""",
        IMPORTED,
    ],
}


# notebooks/README.md and notebooks/ENVIRONMENT.md (Rai, 2026-12-13): short, final_workflow only. The section numbers of ENVIRONMENT
# are used by the setup cell (3), session_start.py (2) and pack_untrained_colab.py (5).
README = """# Coral colony detection and health classification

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
"""

LIB_SHORT = {
    "build_arm_c": "Adds the first 50 boxed CoralNet training images.",
    "build_arm_d": "Adds the second 50 boxed CoralNet training images.",
    "build_arm_e": "Adds the third 50 boxed CoralNet training images and writes the final training list.",
    "build_boxing_v2": "Prepares the first 80 CoralNet images for boxing.",
    "build_tint_augmented": "Makes one tinted copy of each Roboflow training picture.",
    "combined_detector": "Combines the three detectors into one and sets its threshold.",
    "crop_coralnet": "Crops the CoralNet images to a square and keeps their metadata.",
    "detector_a8": "Runs the detectors on the 30 validation images.",
    "download_roboflow": "Downloads a dataset from Roboflow. The access key is asked for and never saved.",
    "eval_coralnet": "Matches the predicted boxes with the researchers' boxes and computes the detection scores.",
    "exif_crop": "Saves a patch with the metadata of its image.",
    "for_boxing_labels": "Files the boxes of the later 80 images by split.",
    "jpeg_meta": "Saves an edited picture with its original metadata.",
    "make_box_today": "Copies the validation and test images into one folder per researcher.",
    "make_box_training": "Copies the first 50 training images into one folder per researcher.",
    "make_box_training2": "Chooses the second 50 training images for boxing.",
    "make_for_boxing": "Chooses the later 80 CoralNet images for boxing.",
    "make_stage2_b16": "Joins label batches 1 to 6.",
    "make_stage2_b17": "Adds label batch 7 and the second look at the labels.",
    "make_stage2_batch": "Builds the first label batch and saves its patches.",
    "make_stage2_batch2": "Holds the design of label batches 2 to 6.",
    "make_stage2_crops": "Splits the Stage 2 images by quadrat and cuts the detected colonies.",
    "organize_coralnet": "Files the CoralNet images by site, depth, date, and transect.",
    "prepare_detector_data": "Cleans, merges, and splits the two Roboflow datasets.",
    "run_stage2_test": "Holds the shared Stage 2 tools and the scoring code.",
    "stage2_a12_a14": "Scores the two classifiers on the validation patches.",
    "stage2_a20": "Builds the final training file, outlines the colonies, and runs the final classifiers.",
    "stage2_labels": "Turns the label sheets into label files and measures the agreement.",
    "stage2_select": "Sets the threshold of the filter.",
    "stage2_val_compare": "Finds the training runs of a label file.",
    "v2common": "Holds the shared functions for paths, fingerprints, and duplicate pictures.",
    "train_detector": "Trains the YOLOv8 detector.",
    "train_stage2": "Trains the two ResNet50 classifiers.",
}

ENVIRONMENT = r"""# Setup and running

## 1. The folders

Put these four folders side by side in one folder with a short path, such as `C:\Thesis`.

| Folder | Size | What it holds |
|---|---|---|
| `notebooks/` | Small | This folder |
| `data/` | About 12.5 GB | The images, the boxes, the labels, and the prepared datasets |
| `runs/` | About 0.8 GB | The original trained models |
| `models/` | About 0.2 GB | The pretrained starting weights |

The notebooks write only to a new `reproduction/` folder beside them, which needs up to 10 GB. It can be deleted at any time.

## 2. The setup

The original files were made on Windows 11 with Python 3.12. Run these commands in PowerShell from the folder that holds
`notebooks/`.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --no-deps -r notebooks\requirements.txt
```

Keep `--no-deps`, since the list is complete and the versions should not change.

## 3. Running the notebooks

Run the notebooks in order from 01 to 14, then 00. Each notebook must run from its own folder, which VS Code does by default.
Notebooks 07 and 12 need an NVIDIA GPU (Section 5), and the others run on a CPU.

```powershell
cd notebooks\final_workflow
..\..\.venv\Scripts\jupyter-execute.exe --inplace --timeout=-1 01_downloads.ipynb
```

The quick check runs every cell on a CPU with tiny training runs. It checks the code only, and its numbers have no meaning.

```powershell
$env:V2_QUICK_CHECK = "1"
foreach ($n in '01','02','03','04','05','06','07','08','09','10','11','12','13','14','00') {
    ..\..\.venv\Scripts\jupyter-execute.exe --timeout=-1 (Get-ChildItem "${n}_*.ipynb").Name
}
Remove-Item Env:V2_QUICK_CHECK
```

## 4. Comparing the results

The notebooks compare the new files with the original ones. The data steps should give identical files on Windows. On Linux, the text
files differ only in their line endings.

The newly trained models differ a little from the original ones, since GPU training is not exactly repeatable. They are compared on
validation data only.

## 5. The GPU steps on Google Colab

Notebook 07 takes about 2 to 2.5 hours on an L4. Notebook 12 takes about 3.5 hours on a T4 with High-RAM.

1. Zip the folders that the notebook needs, keep their paths, and place the zip file on Google Drive. Leave out the test results in
   `notebooks/records/results/stage2_test/` and `notebooks/records/results/det_test/`.

   | Notebook | Folders |
   |---|---|
   | 07 | `notebooks/`, `models/`, and from `data/`: `detector`, `detector-tint`, `detector-armC`, `detector-armD`, `detector-armE`, `detector-armE3x` |
   | 12 | `notebooks/`, `models/`, `data/stage2-crops/batch1` to `batch9`, and `reproduction/final_workflow/11_stage2_labels/data/stage2-crops/b20` |

2. Open the notebook in Colab, choose a GPU, and add this cell at the top. The names on Google Drive are examples.

   ```python
   from google.colab import drive
   drive.mount("/content/drive")
   !unzip -q -n /content/drive/MyDrive/coral_07.zip -d /content/v2
   !mkdir -p /content/drive/MyDrive/coral/reproduction /content/v2/reproduction
   !cp -rn /content/v2/reproduction/. /content/drive/MyDrive/coral/reproduction/
   !rm -rf /content/v2/reproduction
   !ln -sfn /content/drive/MyDrive/coral/reproduction /content/v2/reproduction
   !pip install --no-deps ultralytics==8.4.173 ultralytics-thop==2.2.2
   %cd /content/v2/notebooks/final_workflow
   ```

3. Run all cells. The outputs are saved on Google Drive, so running the notebook again continues an interrupted session.
4. Copy the new folder, `07_detector_training` or `12_stage2_training`, into `reproduction/final_workflow/` on the computer.
"""
