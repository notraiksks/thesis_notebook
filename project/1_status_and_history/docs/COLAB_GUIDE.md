# Google Colab guide: from setup to the first results (Pipeline-V2 detector)

Written 2026-10-17 (log V2-0018). Follow the parts in order. Each step says what you should see. If you see something else, stop
and tell Claude what the screen says (copy the red error text).

## What is already done (by Claude, on the laptop)
- The rules are locked: `ops/configs/preregistration_v2.json` is FROZEN with your adviser's values (target recall 0.60, 3 seeds).
- The 10 validation images' boxes were turned into a scoring file. The 20 test images stay locked until the very end.
- Code, training data and the 10 validation images were packed into **`G:\My Drive\Thesis\V2-Colab\`**:

| Item | What it is |
|---|---|
| `V2_Colab.ipynb` | the notebook you will run in Colab |
| `bundle\v2_code.zip` (23 MB) | the programs and settings |
| `bundle\v2_data.zip` (675 MB) | Roboflow training data (both colour arms) + the 10 validation images |
| `bundle\MANIFEST.json` | checksums; the notebook refuses a zip that is incomplete |
| `out\` | where Colab saves checkpoints and results (on your Drive, so nothing is lost if Colab disconnects) |

Not uploaded: the `.env` key file, the test images and their boxes, the raw downloads, the CoralNet library, your signatures.

---

## Part 1. Before the first session (once)
1. **Wait for Drive to finish uploading.** Click the Google Drive icon in the Windows taskbar (bottom right). Wait until it no
   longer shows "Uploading" / "Syncing" for `v2_data.zip` (675 MB; it can take 10-60 minutes depending on your internet).
2. **Check in the browser:** open drive.google.com > My Drive > Thesis > V2-Colab. You should see `V2_Colab.ipynb`,
   `bundle` (3 files) and `out`.
3. **Subscribe to Colab Pro** with the **same Google account** as this Drive: colab.research.google.com > *Colab Pro* (top right
   or colab.research.google.com/signup). Then turn off auto-renew if you only want one month (Google account > Payments &
   subscriptions > Colab Pro > Cancel subscription: it stays active until the month ends).
4. **Laptop power settings:** Windows Settings > System > Power > *Screen and sleep*: set "When plugged in, put my device to sleep
   after" to **Never** while training. Keep the laptop plugged in.

## Part 2. Open the notebook on an L4 GPU
1. drive.google.com > My Drive > Thesis > V2-Colab > right-click `V2_Colab.ipynb` > **Open with > Google Colaboratory**.
   (If Colaboratory is not in the list: *Connect more apps* > search "Colaboratory" > Install, then try again.)
2. In Colab: menu **Runtime > Change runtime type** > Hardware accelerator: **L4 GPU** > **Save**.
3. Click **Connect** (top right). The RAM/Disk bars appear when it is connected.
4. **Do not edit the cells.** Run them one at a time with the ▶ button on the left of each cell (or click inside the cell and press
   Shift+Enter). Wait until a cell has finished (its ▶ stops spinning and a number appears) before running the next.

## Part 3. Setup cells 1-5 (about 5 minutes; every session)
| Cell | What it does | Success looks like |
|---|---|---|
| 1 | checks the GPU | `GPU: NVIDIA L4` |
| 2 | connects your Drive: a window asks for permission; choose your account and click **Allow / Continue** | a list with `V2_Colab.ipynb`, `bundle`, `out` |
| 3 | copies and checks the zips, unpacks them | `ready: /content/V2` |
| 4 | installs the detector library | `ultralytics 8.4.173 ...` |
| 5 | records the machine | `machine colab_l4 ...` |

- Cell 1 says "not L4": Part 2 step 2 again. Colab sometimes has no L4 free; then wait and try later (do not use T4/A100:
  every compared run must be on the same GPU).
- Cell 3 says "checksum does not match": Drive is still uploading. Wait, then run cell 3 again.

## Part 4. Check cells 6-8 (about 5 minutes)
| Cell | What it does | Success looks like |
|---|---|---|
| 6 | tests the scoring program | `11 tests passed` |
| 7 | measures the GPU speed (first session only) | a short text with `"train_img_per_s": ...` |
| 8 | prints the plan and time estimate (trains nothing) | two lines `estimate: X GPU-h` |

**Send Claude the two estimate lines from cell 8** if either is above 3 GPU-h; otherwise go on.

## Part 5. Training cells 9 and 10 (the long part)
- **Cell 9 = arm A** (original Roboflow pictures), **cell 10 = arm B** (plus CoralNet-tinted copies). Each trains 3 seeds, one
  after the other, and prints `[done] <run id>: val recall ...` after each.
- Expected time: roughly 10-40 minutes per seed at 640 px [ASSUMPTION: cell 8 gives the real estimate], so about 1-4 hours for
  both cells. Compute units: Colab shows them under the "RAM/Disk" menu > *View resources* (an L4 uses roughly 1.5-2 units per hour
  [ASSUMPTION: check the rate Colab shows]). The monthly limit agreed is **50 units**.
- **Keep the Colab tab open** and the laptop awake. You may use other tabs and programs.
- You can close the laptop session between cells 9 and 10 (Part 8 first), and do cell 10 another day.
- If a cell stops with `estimate ... > --budget-hours`: do **not** change the number; send the message to Claude.

## Part 6. Scoring cells 11 and 12 (about 5-10 minutes)
- **Cell 11** scores every finished seed on the 10 validation CoralNet images, two ways: whole image, and tiled (cut into
  overlapping 640 px pieces). Success: a small table at the end.
- **Cell 12** shows two tables: `runs.csv` (one row per trained seed) and `det_val_summary.csv` (averages per option). Take a
  screenshot or just tell Claude it finished; the files are on Drive.
- Claude then applies the locked rule (higher average recall on the validation images wins; a difference under 0.02 is a tie
  broken by the Roboflow validation score) and tells you the winning colour arm.

## Part 7. If Colab disconnects (it will happen sometimes)
1. Click **Reconnect** (or Connect). Make sure it is still **L4** (Runtime > Change runtime type).
2. Run cells **1 to 5** again.
3. Run the cell that was interrupted again (9, 10 or 13). Finished seeds are skipped (`[skip]`); the interrupted seed continues
   from its last finished epoch (`[resume]`). Nothing is lost except the epoch that was in progress.

## Part 8. When you stop for the day (important: this stops the units)
1. Colab menu **Runtime > Disconnect and delete runtime**. (Closing the tab is not enough right away; a connected runtime keeps
   using units until Colab times it out.)
2. On the laptop, wait until the Google Drive icon shows it is up to date.
3. Tell Claude: **"Colab results are on Drive"**. Claude runs
   `& $env:THESIS_PY ops/tools/colab_sync.py pull --drive "G:\My Drive\Thesis"`, which copies the results and model weights into
   `Pipeline-V2/ops/results` and `Pipeline-V2/runs/detector`, then checks and logs them.

## Part 9. What comes after (Claude will tell you when)
1. **1,280 px (cell 13):** after Claude names the winning colour arm, set `ARM = 'A'` or `'B'` in cell 13 (the only edit you ever
   make), run cells 1-5, 13, 11, 12. This is the most expensive step (several times the 640 px time).
2. **Freeze the final configuration (G7):** Claude shows you the validation table and the rule that picked the winner, and writes
   `ops/configs/final_detector.json`. Its short code (config hash) is printed.
3. **The single test run:** only when you type `APPROVE V2 TEST <config hash>` to Claude are the 20 test images' boxes used,
   once. The result is reported whatever it is.
4. **Cancel Colab Pro** if you have not already turned off auto-renew.

## Quick troubleshooting
| You see | Do this |
|---|---|
| `No GPU` / `not L4` (cell 1) | Runtime > Change runtime type > L4 GPU > Save; run cell 1 again |
| `... not found` (cell 2) | Drive not synced yet, or a different Google account in Colab (top right avatar): use the Drive account |
| `checksum does not match` (cell 3) | wait for Drive to finish uploading; run cell 3 again |
| `NameError: name 'V2' is not defined` (or `DRIVE_DIR`, `GPU`) | the runtime restarted: run cells 1-5 again |
| `CUDA out of memory` | do not change any number; tell Claude |
| `estimate ... > --budget-hours` | tell Claude (needs approval) |
| "You have no compute units" / usage limit | stop; tell Claude (the 50-unit limit is the agreed budget) |
| Cell runs but prints nothing for a long time | normal during training; the epoch progress lines appear as it goes |
