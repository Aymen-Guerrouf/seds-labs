# Deploying the labs live

**Short answer:** yes, you can push everything to GitHub, but GitHub Pages cannot
run Python. Use GitHub as the source repository and connect it to a Python hosting
service:

| Lab | Recommended free host | Why |
|---|---|---|
| Streamlit dashboard | **Streamlit Community Cloud** | Native Streamlit hosting, connects directly to GitHub |
| Gradio challenges | **Hugging Face Spaces** | Native Gradio hosting, free CPU tier |
| Both, one provider | **Render** or **Railway** | Monorepo support, one service per folder |

The repository already contains deployment-ready files:

* `requirements.txt` at the root — used by Streamlit Community Cloud;
* `Gradio/SEDS_Lab_Gradio/app.py` — all Gradio challenges combined into one app;
* `Gradio/SEDS_Lab_Gradio/requirements.txt`;
* `Gradio/SEDS_Lab_Gradio/README.md` — contains the Hugging Face Spaces YAML header;
* `.gitignore` — keeps virtualenvs, caches and secrets out of Git.

---

## 1. Push the code to GitHub

```bash
cd /home/guerrouf-aymen/Documents/SEDS_LAB7

git init
git add .
git commit -m "SEDS Lab 7: Streamlit and Gradio solutions"

git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

If the repository already exists, replace the `git init`/`git remote add` steps
with `git clone`, copy the files in, then commit and push.

Check what will be committed before pushing:

```bash
git status
git ls-files | head -50
```

`.venv/`, `__pycache__/`, `.ipynb_checkpoints/` and `.streamlit/secrets.toml`
are ignored.

---

## 2. Deploy the Streamlit dashboard

1. Go to <https://share.streamlit.io> and sign in with GitHub.
2. Click **Create app** → **Deploy a public app from GitHub**.
3. Fill in:
   * **Repository:** `<your-username>/<your-repo>`
   * **Branch:** `main`
   * **Main file path:** `StreamLit/SEDS_Lab_StreamLit/app.py`
4. In **Advanced settings**, choose Python 3.12 if asked. No secrets are needed.
5. Click **Deploy**.

Streamlit Cloud installs the root `requirements.txt`, runs `app.py`, and gives you
a URL like:

```
https://<your-app-name>.streamlit.app
```

### Notes

* The app downloads BTC-USD data from Yahoo Finance. If the cloud IP is blocked or
  rate-limited, it automatically falls back to
  `StreamLit/SEDS_Lab_StreamLit/data/cleaned_bitcoin_price.csv`.
  Commit that CSV (it is already in the repo).
* The bundled snapshot ends on **2020-11-28**. If live data is unavailable in the
  cloud, the dashboard will show that historical period. Test the live path after
  deployment; if Yahoo is unreliable, update the snapshot or use another data API.
* Streamlit Community Cloud apps sleep after a period of inactivity and wake on
  the next visit (cold start).
* The first model run happens when the ML tab is opened; no pre-trained model is
  committed.

---

## 3. Deploy the Gradio app

The notebook is for the lab report. The deployable entrypoint is:

```
Gradio/SEDS_Lab_Gradio/app.py
```

It combines all challenges in tabs: Iris lookup, column mean, shopping cart,
chatbot, live Iris plot and image filters.

### ZeroGPU (free Hugging Face accounts)

Free personal accounts can only host Gradio Spaces on **ZeroGPU**; `cpu-basic`
requires a paid plan. ZeroGPU requires at least one function decorated with
`@spaces.GPU`, otherwise the Space fails with:

```text
No @spaces.GPU function detected during startup
```

`app.py` includes a no-op placeholder for exactly this reason:

```python
try:
    import spaces

    @spaces.GPU
    def _zerogpu_startup_placeholder():
        return None

except ImportError:
    pass
```

The function is never called, so no GPU quota is used and the app runs on CPU.
`spaces` is installed in the Spaces runtime, so it is deliberately **not** listed
in `requirements.txt`. If you later move to a paid CPU plan, the placeholder is
harmless and can stay.

### Hugging Face Spaces (recommended)

1. Create an account at <https://huggingface.co>.
2. Click **New Space**.
3. Choose:
   * **Space name:** e.g. `seds-lab7-gradio`
   * **License:** e.g. MIT
   * **SDK:** **Gradio**
   * **Hardware:** CPU basic (free)
   * **Visibility:** Public
4. Create the Space, then copy the Gradio folder into the Space repository:

```bash
git clone https://huggingface.co/spaces/<your-username>/seds-lab7-gradio
cp -r Gradio/SEDS_Lab_Gradio/* seds-lab7-gradio/
cd seds-lab7-gradio
git add .
git commit -m "Deploy SEDS Lab 7 Gradio challenges"
git push
```

The Space reads `README.md` (which has the required YAML header), installs
`requirements.txt`, and runs `app.py`.

Your app will be at:

```
https://huggingface.co/spaces/<your-username>/seds-lab7-gradio
```

> **Important:** keep the YAML block at the top of `README.md`. Hugging Face uses
> it to know that the Space uses the Gradio SDK and that `app.py` is the entrypoint.

### Alternative: Render / Railway (monorepo)

Create two services from the same GitHub repository.

**Streamlit service**

* Root directory: `StreamLit/SEDS_Lab_StreamLit`
* Build command: `pip install -r requirements.txt`
* Start command:
  ```bash
  streamlit run app.py --server.port $PORT --server.address 0.0.0.0
  ```

**Gradio service**

* Root directory: `Gradio/SEDS_Lab_Gradio`
* Build command: `pip install -r requirements.txt`
* Start command:
  ```bash
  python app.py
  ```

`Gradio/SEDS_Lab_Gradio/app.py` already reads the `PORT` environment variable and
binds to `0.0.0.0`, so it works on Render/Railway and on Hugging Face Spaces.

---

## 4. GitHub Pages?

GitHub Pages only serves static files (HTML/CSS/JS). It **cannot** execute
Streamlit or Gradio Python servers. Do not use GitHub Pages for these apps.

If you specifically need a static demo, you would have to rewrite the apps in
JavaScript or use a Pyodide-based tool such as Stlite. That is a different project;
the deployment options above are simpler.

---

## 5. Checklist before publishing

- [ ] `.venv/`, `__pycache__/` and `.ipynb_checkpoints/` are not committed.
- [ ] `StreamLit/SEDS_Lab_StreamLit/data/cleaned_bitcoin_price.csv` is committed.
- [ ] `requirements.txt` exists at the repo root (Streamlit Cloud).
- [ ] `Gradio/SEDS_Lab_Gradio/app.py` exists and is the Gradio entrypoint.
- [ ] `Gradio/SEDS_Lab_Gradio/README.md` keeps its YAML header.
- [ ] No API keys or secrets are in the repository.
- [ ] The live Streamlit app can reach Yahoo Finance; otherwise the fallback works.
- [ ] The Gradio Space starts without errors in the build logs.

## 6. Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| Streamlit Cloud says “missing dependencies” | `requirements.txt` is not at the repo root or the main file path is wrong |
| Streamlit app shows 2013–2020 data | Yahoo Finance was unreachable; the fallback CSV is being used |
| Gradio Space build fails | `README.md` YAML is missing/invalid, or `app.py` is not at the Space root |
| Gradio Space starts but shows an error | Check the Space **Logs** tab; usually a missing package in `requirements.txt` |
| Render service times out | The app must bind to `0.0.0.0` and `$PORT` (both are handled in the Gradio app and the Streamlit start command) |
| `git push` rejected | Pull/rebase first, or check the remote URL and authentication |

---

## 7. What gets deployed

| URL | App |
|---|---|
| `https://<app>.streamlit.app` | Bitcoin dashboard (`StreamLit/SEDS_Lab_StreamLit/app.py`) |
| `https://huggingface.co/spaces/<user>/<space>` | Gradio challenges (`Gradio/SEDS_Lab_Gradio/app.py`) |

The notebooks and PDFs remain in the repository as documentation; they are not
executed by the hosting services.
