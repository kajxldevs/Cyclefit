# CycleFit

A cycle-aware fitness app: workouts are built from your cycle phase, daily mood/energy, fitness level, equipment, time available, and a goal-based progression (e.g. learning a push-up).

- **Backend:** Python, FastAPI, SQLite (no ORM, raw SQL)
- **Frontend:** plain HTML/CSS/JavaScript (no framework)

## Project structure

```
cyclefit/
  backend/     FastAPI app, SQLite database and its schema, business logic
  frontend/    Static site (served separately from the backend)
render.yaml    Render deployment config for the backend
netlify.toml   Netlify deployment config for the frontend
```

## Running it locally

**Backend**

```
cd cyclefit/backend
python -m venv venv
venv\Scripts\Activate.ps1        # Windows PowerShell
# source venv/bin/activate       # macOS/Linux
pip install -r requirements.txt
uvicorn api:app --reload
```

Leave that running. It serves the API at `http://127.0.0.1:8000`.

**Frontend**

Open `cyclefit/frontend/index.html` with Live Server (or any static server) —
**launch it from the `frontend` folder itself**, not the repo root, so it
only watches frontend files and doesn't refresh the page every time the
backend writes to its database.

With `frontend/js/config.js` left as-is, the frontend automatically talks to
`http://127.0.0.1:8000`.

## Putting it online (so you have a link to share)

You need two things live: the backend (an API URL) and the frontend (the
link you'll actually share). Do them in this order.

### 1. Push the code to GitHub

```
cd cyclefit          # the folder containing backend/, frontend/, render.yaml, netlify.toml
git init
git add .
git commit -m "Initial commit"
```

Then on github.com: **New repository** → give it a name (e.g. `cyclefit`) →
create it **without** a README/gitignore (you already have one) → copy the
commands GitHub shows you under "…or push an existing repository", which
will look like:

```
git remote add origin https://github.com/<your-username>/cyclefit.git
git branch -M main
git push -u origin main
```

### 2. Deploy the backend (Render)

1. Go to [render.com](https://render.com) → sign up/log in with GitHub.
2. **New** → **Web Service** → connect your `cyclefit` repo.
3. Render should detect `render.yaml` automatically and pre-fill everything
   (root directory `backend`, build command, start command). If it doesn't
   auto-detect, set them manually:
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn api:app --host 0.0.0.0 --port $PORT`
4. Choose the **Free** plan and click **Create Web Service**.
5. Wait for the build to finish. Render gives you a URL like
   `https://cyclefit-api.onrender.com` — that's your live backend.

**Know before you demo:** on Render's free tier, the service spins down
after 15 minutes of no traffic and takes a few seconds to wake back up on
the next request — the first request after idling will be slow. Open the
app yourself a minute before your interview to "warm it up." Also, the
free tier's disk isn't guaranteed to persist forever across redeploys, so
don't rely on demo data surviving indefinitely — have a throwaway account
ready to sign up fresh if needed.

### 3. Point the frontend at the live backend

Edit `frontend/js/config.js`:

```js
window.CYCLEFIT_API_BASE = "https://cyclefit-api.onrender.com";
```

(use your actual Render URL). Commit and push this change.

### 4. Deploy the frontend (Netlify) — this is your shareable link

1. Go to [netlify.com](https://netlify.com) → sign up/log in with GitHub.
2. **Add new site** → **Import an existing project** → pick your `cyclefit`
   repo.
3. Netlify should read `netlify.toml` and set the publish directory to
   `frontend` automatically. If asked: Base directory can be left blank,
   Publish directory is `frontend`, no build command needed (it's a static
   site).
4. Click **Deploy**. Netlify gives you a link like
   `https://cyclefit-yourname.netlify.app` — **that's the link to share for
   your interview.**

You can rename the site (Site settings → Change site name) to get a nicer
URL, e.g. `cyclefit-kajal.netlify.app`.

### 5. After every future code change

```
git add .
git commit -m "describe the change"
git push
```

Both Render and Netlify auto-redeploy on every push to `main` once connected
— you won't need to repeat the setup steps above.
