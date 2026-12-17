# Forma — Online Learning & Course Recommendation Platform

A responsive LMS discovery demo with course search, skill and level filters, wishlists, enrollment, lesson progress interactions, and personalized recommendations. The visual experience is intentionally runnable as a static site, while the recommendation service is a dependency-free Python JSON API.

## Run locally

```bash
python apps/reco/app.py
```

Open `apps/web/index.html` in a browser. The course catalog, course detail modal, wishlist, enrollment, and lesson interactions work locally and persist in browser storage. The recommendation API runs at `http://localhost:8000` and serves `/health`, `/recommend/user`, `/recommend/similar`, and `/recommend/skillgap`; post catalog and interaction records to `POST /_load` to refresh its in-memory model. The demo UI includes curated recommendations and does not require the API to render.

Or run the web and reco services with `docker compose up --build` (web at port 3000, reco at port 8000).

## Tests

```bash
python -m unittest discover -s apps/reco -p 'test_*.py' -v
```

## Architecture

- `apps/web`: lightweight responsive learner experience, local demo data, event tracking, and discovery controls.
- `apps/reco`: HTTP recommendation API with content similarity, peer co-occurrence, popularity fallback, and skill-gap ranking.
- `docker-compose.yml`: local web and recommendation service containers.

The supplied brief describes a future production shape using Next.js, NestJS/Prisma, PostgreSQL, Redis, and Meilisearch. This first runnable build keeps the demo self-contained; auth, durable LMS persistence, quiz authoring, and infrastructure-backed search remain natural next milestones.
