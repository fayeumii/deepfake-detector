<<<<<<< HEAD
# deepfake-detector
=======
# Deepfake Face Detector

Web app for the BINUS Deep Learning project *Enhancing Deepfake Detection with Hybrid CNN-Frequency Features*.
Upload a face photo and get a Real/Fake label with a fake probability.

## Quick start in VS Code (recommended)

You need **Python 3.10 to 3.13** (3.11 recommended). On Windows, install it from python.org and tick **Add Python to PATH**.

**One-time setup**

1. Open VS Code, choose **File > Open Folder** and pick the `deepfake-detector` folder. Accept the prompt to install the recommended extensions (Python, Jupyter).
2. Open the terminal with **Ctrl+`** and run the setup for your system:
   - Windows: `.\setup.bat`
   - macOS / Linux: `./setup.sh`

   It creates the `.venv` environment and installs everything the app needs. It ends with `Environment OK`.
3. Press **Ctrl+Shift+P**, choose **Python: Select Interpreter**, and pick the one inside `.venv`.
4. Close the terminal and open a new one. The prompt should now start with `(.venv)`.

**Every time after that**, open the folder in VS Code, open a terminal, and run:

```
uvicorn app:app --reload --port 8000
```

Then open http://localhost:8000. Stop it with `Ctrl+C`. You can also press **F5** to start the app, or use **Terminal > Run Task > Run app**.

**Windows PowerShell:** if you see "running scripts is disabled" when the terminal tries to activate `.venv`, run this once and open a new terminal: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## Add the deep learning packages (optional)

Adds PyTorch, timm, scikit-learn, pandas, matplotlib and JupyterLab to the same `.venv`. Run it once in the VS Code terminal (several GB, 5 to 10 minutes):

- Windows: `.\setup-dl.bat`
- macOS / Linux: `./setup-dl.sh`

Then open `notebooks/01_test_onnx_model.ipynb` in VS Code and choose the `.venv` kernel (top right). It runs the deployed ONNX model on a photo you pick. `python check_dl.py` confirms PyTorch works and shows whether a GPU is found. JupyterLab is also available with `lab.bat` / `./lab.sh` (kernel name: Deepfake DL (Python)).

For an NVIDIA GPU, install the CUDA build of PyTorch from https://pytorch.org/get-started/locally/ inside the activated `.venv` (for example `pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124`). Apple Silicon is detected automatically.

## If something goes wrong

| Problem | Fix |
|---|---|
| `Python 3.10 to 3.13 is required` | Install Python 3.11 and run setup again. Delete the `.venv` folder first if it was created with another version. |
| `python is not recognized` (Windows) | Reinstall Python and tick **Add Python to PATH**, then open a new Command Prompt. |
| `Address already in use` | Another program uses port 8000. Run `uvicorn app:app --port 8001` inside the activated environment and open port 8001. |
| Setup fails while downloading | Check your internet connection and run the setup script again. It's safe to repeat. |
| Page loads but fonts look plain | The fonts come from Google Fonts and need internet. The app works without them. |

## Light and dark mode

The app follows your system setting. Use the sun/moon button in the header to switch; the choice is remembered in your browser. Theme colors are the variables at the top of `static/style.css`.

## How it works

| Step | What happens | Report reference |
|---|---|---|
| 1. Face detection | OpenCV Haar cascade finds the largest face and crops a square with 30% margin. If none is found, the whole image is used and the UI shows a warning. | Dataset limitations: "real uploads will need a face detector first" |
| 2. Spatial input | BGR→RGB, resize 224×224, scale to [0,1], ImageNet mean/std | Data Preprocessing |
| 3. Frequency input | Grayscale → 2D DFT → shift → log-power → min-max to [0,1], stacked as the 4th channel | Experimental Procedure, step 2 |
| 4. Inference | `backbone_efficientnet_b0.onnx` (4×224×224 in). The `e2e_prob` output is P(fake). Fake when p ≥ 0.5 | Selected Architecture |

API: `POST /predict` (multipart field `file`) returns label, probability, face box, the crop and the frequency map as PNG data URLs, and latency. `GET /health` for liveness.

## Things to know

- **The ONNX file is the backbone with its own end-to-end head.** It outputs `cnn_features` (1280-d) and `e2e_prob`. The app uses `e2e_prob`. The report's final MLP head (CNN + AZ + NR features, 1536-d) is a separate model that was not provided, so the app does not use it. If you export that head to ONNX, you can swap it in `app.py`.
- **"Most similar source" (k-NN, k = 15)** is implemented but needs a reference set from your dataset. Until you build it, the app works and simply hides that card. See the section below. It uses the model's 1280-d CNN embedding; if your report's k-NN used the fused CNN+AZ+NR vector, the matches can differ.
- **DFT channel formula:** the report doesn't give the exact log-power formula. The app uses `log(1 + |F|²)`. On test images, alternatives (`log(1+|F|)`, dB) changed the probability by under 0.01, but confirm against your training notebook (`preprocess.py`, `dft_channel`).
- **Check parity with your notebook:** run the same few images through your PyTorch model and this app. They should agree closely.
- Pages: `static/index.html` (Authenticity check, address `/`), `saved.html` (`/saved`), `how-it-works.html`, `about.html`, with shared `style.css`, `app.js`, `saved.js` and `store.js`. Saved results stay in the browser tab only.
- Privacy: the server logs label, probability and latency only. Images are never written to disk.

## Turn on "Most similar source" (k-NN)

1. Arrange your training images in one folder per source. Folders whose name starts with `real` count as real; all others count as fake sources:
   ```
   reference_images/
     real/  stylegan/  pggan/  stargan/  celeb_df/  faceapp/
   ```
   Use face crops, like your training data. 300 to 500 images per folder is enough.
2. In the activated environment, run: `python build_knn_bank.py --root reference_images`
3. Optional: create `models/source_names.json` to change display names, e.g. `{"stylegan": "StyleGAN family"}`.
4. Restart the app. For images judged fake, the report now shows the closest source and a match percentage (the similarity-weighted share of the 15 nearest neighbours that agree).

## Add sample images (optional)

Put images in `static/samples/` and list them in `static/samples/samples.json`:
```json
[{"file": "real.jpg", "title": "Real portrait", "subtitle": "Camera photo"},
 {"file": "gan.jpg",  "title": "GAN face",      "subtitle": "Synthetic"}]
```
The "Or try a sample" row appears on the check page when this file lists at least one image. Only use images you have the right to share.

## Deploy on Hugging Face Spaces

Create a Docker Space and push this folder. The `Dockerfile` serves on port 7860.
>>>>>>> adc175c (Initial commit)
