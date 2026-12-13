# Setup and running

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
