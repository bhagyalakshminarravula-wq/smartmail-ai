# AgroSmart AI

**Your Intelligent Farming Companion** — a responsive English/Telugu home page and farming dashboard with Flask REST APIs, MongoDB persistence, live weather, AI agents, and optional locally trained crop ranking.

## What works in this project

- Farmer registration, login, signed sessions, and a private farmer profile.
- Crop suitability, fertilizer guidance, disease image review, weather, and irrigation tools.
- Decision Agent that combines available crop, weather, and irrigation results.
- Farming Q&A chatbot, searchable history, and feedback submission.
- Public home page, signed-in dashboard, About and Contact pages, and English/Telugu toggle.
- 7-day weather forecast saved to per-farmer weather history.
- Private chat history, disease report PDF downloads, and browser-side crop image preview.
- Agent coordinator routes farming requests to the right specialist tool.
- Optional local scikit-learn crop recommendation model; no generated sample model data.
- MongoDB collections are created automatically when the first database connection succeeds.
- AI features return a clear unavailable error until a Gemini API key is configured. Disease results are never fabricated.

AI-generated crop, fertilizer, decision, and chat guidance is informational, not a substitute for local agricultural expertise. The irrigation agent is a transparent rule-based helper, not an automated irrigation controller.

## Project layout

| Path | Purpose |
| --- | --- |
| `frontend/index.html` | Signed-in dashboard and SPA views: tools, sign-in/register, history, About, Contact. |
| `frontend/style.css` | Responsive agriculture-themed application and public-home page styles. |
| `frontend/script.js` | Navigation, English/Telugu labels, forms, image preview, downloads, API client. |
| `templates/home.html` | Public landing page, tool descriptions, and registration/login links. |
| `static/farm-field.svg` | Original vector artwork used on the landing page. |
| `backend/app.py` | Flask app, public routes, static assets, API registration, and error handlers. |
| `backend/config.py` | Environment-based configuration and upload/model paths. |
| `backend/database.py` | MongoDB connection, indexes, and collection initialization. |
| `backend/common.py` | JWT authentication decorator and shared API helpers. |
| `backend/agents/coordinator.py` | Intent routing to the specialist farming tools. |
| `backend/agents/gemini.py` | Server-only Gemini client and explicit unavailable/error handling. |
| `backend/agents/crop_agent.py` | Local model or Gemini crop recommendation, with output validation. |
| `backend/agents/disease_agent.py` | Validated crop-leaf image review with Gemini vision. |
| `backend/agents/weather_agent.py` | Open-Meteo geocoding, current conditions, 7-day forecast and alerts. |
| `backend/agents/fertilizer_agent.py` | Cautious Gemini nutrient guidance. |
| `backend/agents/irrigation_agent.py` | Rule-based advice from soil moisture and expected rain. |
| `backend/agents/decision_agent.py` | Combines agent outputs into a farm action plan. |
| `backend/routes/auth.py` | Registration, login, and farmer profiles. |
| `backend/routes/crop.py` | Crop and fertilizer APIs, input checks, and saved results. |
| `backend/routes/disease.py` | Secure image review, owner-only image access, and PDF reports. |
| `backend/routes/weather.py` | Authenticated live weather and saved weather history. |
| `backend/routes/recommendations.py` | Agent routing, irrigation, history, chat, contact, and feedback APIs. |
| `backend/tests/test_api.py` | Focused route, safety, weather, routing and PDF tests. |
| `models/train_crop_model.py` | Train a crop ranking model using reviewed CSV data. |
| `models/README.md` | Training format, setup, artifact safety and validation notes. |
| `sample_requests.json` | Example API input payloads; not model predictions or seeded farmer records. |
| `uploads/` | Private uploaded crop images; not publicly served. |
| `requirements.txt` | Root install entry point; includes backend dependencies. |
| `backend/requirements.txt` | Flask, MongoDB, Gemini HTTP, report, ML, and WSGI dependencies. |
| `.env.example` | Configuration template. Copy to `.env`; do not commit secrets. |
| `.gitignore` | Excludes credentials, model artifacts, virtual environments, and uploads. |

## Run locally in VS Code

Prerequisites: Python 3.10+, MongoDB Community Server or a MongoDB Atlas database, and (optionally) a Gemini API key.

1. Open the `AgroSmart-AI` folder in VS Code.
2. In the integrated PowerShell terminal, create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install backend dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

4. Create your local settings file:

   ```powershell
   Copy-Item .env.example .env
   ```

5. Edit `.env`:

   ```dotenv
   FLASK_DEBUG=true
   FLASK_SECRET_KEY=<a-long-random-secret>
   JWT_SECRET_KEY=<a-different-long-random-secret>
   MONGODB_URI=mongodb://localhost:27017/
   MONGODB_DATABASE=agrosmart
   GEMINI_API_KEY=
   GEMINI_MODEL=gemini-2.0-flash
   MAX_UPLOAD_MB=8
   PORT=5000
   ```

   Generate strong secrets rather than using the example values. PowerShell can generate one with:

   ```powershell
   py -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

   Run it separately for each secret. For MongoDB Atlas, use the connection URI from your cluster and restrict its network access to the application host.

6. Start MongoDB locally, then launch Flask from the project root:

   ```powershell
   py -m backend.app
   ```

7. Open `http://127.0.0.1:5000` for the public home page. Select **Join AgroSmart** to register, or open `http://127.0.0.1:5000/app` for the farmer workspace.

The first successful MongoDB connection initializes `users`, `farmer_profiles`, `crop_records`, `disease_reports`, `weather_history`, `recommendations`, `chat_history`, and `feedback` collections and indexes. Check connectivity at `http://127.0.0.1:5000/api/health`.

### Enable AI and live weather

- **Gemini AI:** Create an API key in Google AI Studio and set `GEMINI_API_KEY` in `.env`. The key stays on the server and is not included in frontend JavaScript. Disease-image analysis, fertilizer guidance, the Decision Agent, and chat require this key. Crop guidance can use Gemini or the optional local model.
- **Disease image analysis:** Uses Gemini vision with the submitted image. It is not a locally trained plant-disease classifier; results may be uncertain and always require expert verification. Without Gemini configuration, the API explicitly reports that analysis is unavailable.
- **Weather:** Uses Open-Meteo geocoding and forecast APIs. No API key is required for this demo. Internet access is required; check Open-Meteo's current terms and usage limits before production use.
- **Local crop ML:** The repository contains training code, not an unverified pre-trained model. See [models/README.md](./models/README.md) to train from reviewed local data and set `CROP_MODEL_PATH`. If neither the model nor Gemini is configured, the crop API returns an explicit setup error.
- **Irrigation:** Uses the submitted soil-moisture and optional rainfall values with simple transparent thresholds; it does not read hardware sensors or control pumps.

## API overview

All endpoints except registration and login require `Authorization: Bearer <token>`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/auth/register` | Register a farmer. JSON: `name`, `email`, `password`, optional `location`. |
| `POST` | `/api/auth/login` | Sign in with `email` and `password`. |
| `GET` | `/api/auth/me` | Return the signed-in account and profile. |
| `PUT` | `/api/auth/profile` | Update `location` and `language` (`en` or `te`). |
| `GET` | `/api/dashboard` | Dashboard metrics and recent recommendations. |
| `POST` | `/api/crop/recommend` | Crop guide from soil type, pH, temperature, humidity, rainfall, and location. |
| `POST` | `/api/disease/analyze` | Multipart image upload (`image`; optional `crop`) and vision analysis. |
| `GET` | `/api/disease/images/<filename>` | Authenticated access to the farmer's own stored image. |
| `GET` | `/api/weather?location=<town>` | Geocoded live weather and agricultural alerts. |
| `POST` | `/api/agent/route` | Route a farming request to its specialist tool. |
| `POST` | `/api/fertilizer/recommend` | AI nutrient guidance from crop and soil details. |
| `POST` | `/api/irrigation/recommend` | Basic watering guidance from soil moisture and optional rain. |
| `POST` | `/api/decision` | Combine previously obtained crop, weather, and irrigation results. |
| `GET` | `/api/history?type=crop&q=rice` | Search/filter the signed-in farmer's saved analyses. |
| `POST` | `/api/chat` | Ask a farming question. |
| `GET` | `/api/chat/history` | Retrieve the farmer's saved Q&A. |
| `GET` | `/api/disease/reports/<report_id>/download` | Download a private crop-health PDF report. |
| `POST` | `/api/contact` | Send a message to the application team inbox collection. |
| `POST` | `/api/feedback` | Save a 1–5 rating and optional feedback message. |
| `GET` | `/api/health` | Check Flask and MongoDB connectivity. |

## Validation and tests

Install requirements, compile the Python modules, check frontend JavaScript syntax, and run API tests:

```powershell
py -m compileall backend models
node --check frontend\script.js
py -m unittest discover -s backend\tests -v
```

Manual integration checks:

1. Start MongoDB and the app; verify `/api/health` reports `"database": "connected"`.
2. Register and sign in; refresh the page and verify the session and profile load.
3. With Gemini unset, try crop, fertilizer, chat, decision, and disease tools; each should show a clear unavailable message rather than invented output.
4. With Gemini configured, try a crop recommendation and a clear leaf photo; check result history and expert-verification warnings.
5. Try a valid and invalid weather location; verify current conditions and errors are displayed.
6. Submit a feedback rating, search/filter history, download an owned disease report, and switch between English and Telugu.
7. Ask the coordinator about weather or leaf disease and verify it routes to the matching specialist tool; ask an unrelated farming question and verify it uses the chatbot.

## Render deployment

The repository includes [`render.yaml`](./render.yaml) for a Render Python Web Service.

1. Push this project to GitHub.
2. In Render, select **New > Blueprint** and connect the repository.
3. Set `MONGODB_URI` to a MongoDB Atlas connection string. Render will also prompt for `GEMINI_API_KEY`, which can be left blank until AI features are enabled.
4. Deploy the blueprint. Render installs the dependencies and starts Gunicorn on the required `$PORT`.
5. Open the service URL and verify `/api/health`. MongoDB Atlas network access must allow Render to connect.

Uploaded images use the service filesystem and are not persistent across redeploys or restarts. Use Render disks or object storage before production use.

## Vercel deployment

The repository includes [`api/index.py`](./api/index.py) and [`vercel.json`](./vercel.json) for a Vercel Python serverless deployment.

1. Push this project to GitHub.
2. In Vercel, select **Add New > Project** and import the repository.
3. Keep the framework preset on **Other**. Vercel will use `vercel.json` and install `requirements.txt`.
4. Add these environment variables:
   - `MONGODB_URI`
   - `MONGODB_DATABASE=agrosmart`
   - `FLASK_SECRET_KEY`
   - `JWT_SECRET_KEY`
   - `GEMINI_API_KEY` (optional)
   - `GEMINI_MODEL=gemini-2.0-flash`
   - `MAX_UPLOAD_MB=8`
5. Deploy and open `/api/health`.

Vercel serverless functions use read-only application files and ephemeral `/tmp` storage. Upload history and disease reports are not durable across invocations or deployments. Use MongoDB for records and object storage for uploaded images in production.

## AWS deployment notes

- Deploy behind HTTPS using an AWS application host (for example, Elastic Beanstalk or ECS) and a managed MongoDB Atlas cluster.
- Set secrets and service configuration in AWS Secrets Manager/Parameter Store; do not upload `.env`.
- Use a Linux production WSGI server such as `gunicorn --bind 0.0.0.0:5000 backend.app:app`; disable Flask debug mode.
- Configure health checks against `/api/health`, a restrictive MongoDB network allowlist, TLS, log collection, and appropriate request/instance limits.
- Uploaded images are stored on the app's local filesystem in this version. Use persistent encrypted storage or add a private S3 storage adapter before deploying on ephemeral/multi-instance infrastructure.
- Review Gemini and Open-Meteo terms, privacy obligations for farmer data/images, retention, and applicable agricultural-advice requirements before public launch.
