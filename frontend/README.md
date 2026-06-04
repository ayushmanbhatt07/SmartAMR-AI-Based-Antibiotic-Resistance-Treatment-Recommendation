# SmartAMR — Frontend

Production React + TypeScript single-page app for the SmartAMR antimicrobial-resistance
prediction platform. It is wired directly to the FastAPI backend in [`../backend`](../backend)
— every request payload, response shape, and auth mechanism mirrors the backend contract.

## Tech stack

| Concern        | Choice                          |
| -------------- | ------------------------------- |
| Framework      | React 19 + TypeScript           |
| Build tool     | Vite                            |
| Routing        | React Router                    |
| State          | Zustand (with `persist` auth)   |
| HTTP           | Axios (typed wrapper)           |
| Styling        | Tailwind CSS                    |
| Icons          | lucide-react                    |

## Requirements

- **Node.js ≥ 20.19** (Vite 8 requirement — enforced via `engines` / `.nvmrc`).
  With nvm: `nvm use`.

## Getting started

```bash
npm install
npm run dev          # http://localhost:5173
```

Point the app at your backend via `.env.development` (already set):

```
VITE_API_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
```

## Scripts

| Script               | Purpose                          |
| -------------------- | -------------------------------- |
| `npm run dev`        | Dev server with HMR              |
| `npm run build`      | Type-check + production build    |
| `npm run build:prod` | Production build (prod env)      |
| `npm run preview`    | Preview the built bundle         |
| `npm run lint`       | ESLint (flat config)             |
| `npm run type-check` | `tsc --noEmit`                   |

## Application flow

The product is built around the backend's intended pipeline:

1. **Auth** — `POST /auth/signup` then `POST /auth/login` (OAuth2 password flow,
   `x-www-form-urlencoded`). The JWT is stored and attached as `Authorization: Bearer …`
   by an Axios interceptor; a `401` clears the session and redirects to `/login`.
2. **Predict** — the patient form collects the model's 8 features (diabetes,
   hypertension, prior hospitalization, prior-infection count, age, gender, sample month)
   plus one or more bacterial species, and calls `POST /predict/batch`.
3. **Results** — per-organism resistance verdict, confidence, suggested antibiotics,
   the full antibiotic susceptibility panel, SHAP risk factors, and the LLM explanation.
4. **Co-pilot** — `POST /chat/start` is seeded with the batch result as
   `prediction_context`; follow-ups go to `POST /chat/message`. Past sessions are listed
   from `GET /chat/sessions` and can be reopened or deleted.

## Backend contract (source of truth)

These types live in [`src/types/index.ts`](src/types/index.ts) and match
`backend/schemas/*.py` exactly. Do **not** change the backend to fit the frontend — the
frontend tracks the backend.

| Endpoint                       | Request                                                            | Response                                  |
| ------------------------------ | ----------------------------------------------------------------- | ----------------------------------------- |
| `POST /auth/signup`            | `{ username, password }`                                          | `{ message }`                             |
| `POST /auth/login`             | form: `username`, `password`                                      | `{ access_token, token_type }`            |
| `POST /predict/`               | `PredictionRequest`                                               | `PredictionResult`                        |
| `POST /predict/batch`          | profile + `souches_list[]`                                        | `{ results: { organism: PredictionResult } }` |
| `POST /chat/start`             | `{ prediction_context }`                                          | `{ reply, history[], session_id }`        |
| `POST /chat/message`           | `{ session_id, message }`                                         | `{ reply, history[], session_id }`        |
| `GET /chat/sessions`           | —                                                                 | `{ sessions[] }`                          |
| `GET /chat/sessions/{id}`      | —                                                                 | `{ reply, history[], session_id }`        |
| `DELETE /chat/sessions/{id}`   | —                                                                 | `{ message }`                             |

Supported bacterial species and the antibiotic-code → name map live in
[`src/constants/index.ts`](src/constants/index.ts).

## Project structure

```
src/
├── api/         Typed Axios client + one module per backend domain
├── components/  Layout, Navbar, ProtectedRoute, common/ UI primitives
├── constants/   Clinical domain values (species, antibiotic names, options)
├── hooks/       useAuth, usePrediction, useChat
├── pages/       Home, Login, Signup, Predict, Results, Chat, NotFound
├── store/       Zustand stores (auth persisted, prediction, chat)
├── types/       Backend-mirrored TypeScript interfaces
└── utils/       auth token storage, error normalization, formatting
```
