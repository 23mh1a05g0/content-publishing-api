# Content Publishing API

A robust CMS backend API built with FastAPI, PostgreSQL, Redis, and Celery.

## Features

- **JWT Authentication**: Secure endpoints with role-based access control (Author, Public).
- **Content Lifecycle**: Manage posts through Draft, Scheduled, and Published statuses.
- **Content Versioning**: Automatic revision snapshots on every update.
- **Scheduled Publishing**: Background worker (Celery) for automated publishing.
- **Full-Text Search**: Efficient search using PostgreSQL GIN indexes.
- **Caching**: Performance optimization with Redis (Cache-aside strategy).
- **Media Upload**: Support for image uploads.
- **Dockerized**: Fully containerized setup with Docker Compose.

## Prerequisites

- Docker and Docker Compose

## Quick Start

1.  **Clone the repository**.
2.  **Run the application**:
    ```bash
    docker-compose up --build
    ```
3.  **Access the API Documentation**:
    - Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
    - ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## Default Credentials (Seeded)

- **Author 1**: `author1@example.com` / `password123`
- **Author 2**: `author2@example.com` / `password123`

## Architecture

- **Backend**: FastAPI
- **Database**: PostgreSQL
- **Cache/Broker**: Redis
- **Background Worker**: Celery + Celery Beat
- **Search**: PostgreSQL Full-Text Search (tsvector)

## API Endpoints

### Auth
- `POST /auth/register`: Create a new user.
- `POST /auth/login`: Authenticate and get JWT.

### Posts (Author Only)
- `POST /posts/`: Create a draft post.
- `GET /posts/`: List authenticated author's posts (paginated).
- `GET /posts/{id}`: Retrieve a specific post.
- `PUT /posts/{id}`: Update a post (triggers version snapshot).
- `DELETE /posts/{id}`: Delete a post.
- `POST /posts/{id}/publish`: Publish a draft immediately.
- `POST /posts/{id}/schedule`: Schedule a draft for a future time.

### Revisions (Author Only)
- `GET /posts/{id}/revisions`: Get version history for a post.

### Public
- `GET /public/posts`: List all published posts (paginated & cached).
- `GET /public/posts/{id}`: Retrieve a published post (cached).
- `GET /public/search`: Full-text search on published content.

### Media (Author Only)
- `POST /media/upload`: Upload image files.
