# Project Context

## Overview
A FastAPI application that manages users, snippets, tags, and authentication. It uses async SQLAlchemy with PostgreSQL for persistent storage and Pydantic for request/response validation.

## Core Architecture

- `main.py`
  - Creates the central FastAPI app.
  - Adds CORS middleware for browser clients.
  - Uses a root endpoint at `/`.
  - Includes two routers:
    - `/snippets` for snippet-related operations
    - `/users` for user and authentication operations
  - Handles request validation errors globally.

- `app.py`
  - Imports the `app` instance from `main.py`.
  - Serves as a lightweight integration entry point.

- `auth.py`
  - Implements JWT creation and verification using `python-jose`.
  - Uses a hard-coded `SECRET_KEY` and `HS256` algorithm.
  - Provides `create_jwt(data: dict)` to issue tokens.
  - Provides `authorize_jwt(...)` to validate Bearer tokens on protected routes.

- `database.py`
  - Configures the async SQLAlchemy engine using `postgresql+asyncpg`.
  - Creates an async session factory: `sessionLocal`.
  - Exposes `get_db()` as a dependency for route handlers.

- `database_init.py`
  - Creates database tables by running `Base.metadata.create_all`.

- `database_reset.py`
  - Drops and recreates all tables from metadata.

## Data Models

- `model/database_models.py`
  - Defines SQLAlchemy ORM models and relationships.
  - Contains:
    - `User` with `address` and `snippets` relationships
    - `Address` as a one-to-one related object for `User`
    - `Snippet` with many-to-many `tags` and a `user` owner
    - `Tag` as a reusable label model
    - `snippet_tags` association table between `Snippet` and `Tag`

- `model/pydantic_models.py`
  - Defines request/input schemas using Pydantic.
  - Includes:
    - `Address`
    - `User`
    - `Snippet`
    - `LoginRequest`
  - Includes validation logic for snippet title and tag-language compatibility.

- `model/response_model.py`
  - Defines response schemas for API output.
  - Includes:
    - `AddressResponse`
    - `UserResponse`
    - `SnippetResponse`
    - `TagResponse`
  - Uses `from_attributes=True` so SQLAlchemy model instances serialize cleanly.

- `enums/enums.py`
  - Defines domain enums used by snippets:
    - `LanguageEnum`: `python`, `javascript`, `java`
    - `TagEnum`: `python`, `javascript`, `java`

## Routes and Behavior

### `routes/user_routes.py`
- Uses `APIRouter()` and is mounted at `/users`.
- Uses async DB operations with `AsyncSession`.
- Uses `passlib` to hash and verify passwords.
- Maintains a legacy in-memory `users` list alongside DB writes.
- Implements role-check helpers:
  - `required_role(roles)` for allowed roles
  - `required_user(...)` and `required_admin(...)` for simple role gating
- Endpoints:
  - `POST /users/` — register a user, hash password, create `Address` + `User` in DB, return a JWT
  - `POST /users/login` — authenticate by `user_id` and password, return a token
  - `GET /users/profile` — returns JWT subject info for authenticated users
  - `GET /users/` — list all users with addresses
  - `GET /users/{user_id}` — get a single user by ID
  - `PUT /users/{user_id}` — update user and nested address fields
  - `DELETE /users/{user_id}` — delete a user record

### `routes/snippet_routes.py`
- Uses `APIRouter()` and is mounted at `/snippets`.
- Uses async DB operations with `AsyncSession`.
- Contains a legacy in-memory `snippets` list and helper function.
- Endpoints:
  - `GET /snippets/` — list snippets, filter by optional `language` or `tag`
  - `GET /snippets/own` — list current user’s snippets
  - `POST /snippets` — create a new snippet with tag creation if needed
- Uses `authorize_jwt` to protect snippet creation and own-snippet retrieval.

## Current Database Setup

- PostgreSQL connection URL:
  `postgresql+asyncpg://brainyte:1234@localhost:5432/snipvault`
- Data is persisted in these tables:
  - `User`
  - `address`
  - `Snippet`
  - `Tags`
  - `snippet_tags`

## ORM Models (`model/database_models.py`)

- `User`
  - Fields: `id`, `name`, `age`, `password`, `role`, `create_at`
  - Relationships:
    - `address`: one-to-one to `Address`
    - `snippets`: one-to-many to `Snippet`
- `Address`
  - Fields: `id`, `userId`, `city`, `country`
  - Relationship: `user` back to `User`
- `Snippet`
  - Fields: `id`, `userId`, `title`, `code`, `language`
  - Relationships:
    - `tags`: many-to-many via `snippet_tags`
    - `user`: many-to-one to `User`
- `Tag`
  - Fields: `id`, `name`
  - Relationship: `snippets` many-to-many via `snippet_tags`
- `snippet_tags`
  - Association table connecting `Snippet.id` and `Tags.id`

## Pydantic Request Models (`model/pydantic_models.py`)

- `Address`
  - `city: str`
  - `country: str`
- `User`
  - `id: int`
  - `name: str` (default: `user`)
  - `role: str` (default: `user`)
  - `password: str`
  - `age: int` (default: `18`)
  - `address: Address`
- `Snippet`
  - `title: str` (1..30 chars)
  - `code: Optional[str]`
  - `language: LanguageEnum`
  - `tags: list[TagEnum]`
  - Validation:
    - Title cannot be `test`
    - If `language == python`, tags cannot include `java`
- `LoginRequest`
  - `user_id: int`
  - `password: str`

## Response Models (`model/response_model.py`)

- `AddressResponse`
  - `city: str`
  - `country: str`
- `UserResponse`
  - `id: int`
  - `name: str`
  - `age: int`
  - `role: str`
  - `address: AddressResponse`
- `SnippetResponse`
  - `id: int`
  - `userId: int`
  - `title: str`
  - `code: str`
  - `language: str`
  - `tags: list[TagResponse]`
- `TagResponse`
  - `id: int`
  - `name: str`

## Enum Values (`enums/enums.py`)

- `LanguageEnum`
  - `python`
  - `javascript` (`js`)
  - `java`
- `TagEnum`
  - `python`
  - `javascript` (`js`)
  - `java`

## Sample request/response schema details

- Create User `POST /users/`
  - Request body: `User` Pydantic model with nested `address`
  - Response includes `message`, `name`, `is_adult`, `city`, `token`
- Login `POST /users/login`
  - Request body fields: `user_id`, `password`
  - Response includes JWT token plus user `id` and `name`
- Get Users `GET /users/`
  - Response model: `list[UserResponse]`
- Create Snippet `POST /snippets/snippets`
  - Request body: `Snippet` Pydantic model
  - Creates `Tag` rows for new tags and stores the snippet
- Get Snippets `GET /snippets/snippets/`
  - Optional query params: `language`, `tag`
- Get Own Snippets `GET /snippets/snippets/own`
  - Returns snippets for authenticated current user

## Project Notes

- The project now uses a real database backend instead of only in-memory state.
- User creation writes into both `User` and `Address` tables.
- Snippet creation writes into `Snippet` and optionally `Tag` records.
- JWT auth is used for protected routes, but some authorization helpers still use 404 semantics.
- The app is designed for async FastAPI route handling.
- `middleware/` remains empty.

## File Structure

- `main.py` — FastAPI app, CORS, router inclusion, error handling
- `app.py` — wrapper import for `main.app`
- `auth.py` — JWT auth utilities
- `constants.py` — role constants
- `database.py` — async DB engine and session dependency
- `database_init.py` — create schema
- `database_reset.py` — reset schema
- `enums/enums.py` — shared enums for snippet language/tag values
- `model/database_models.py` — SQLAlchemy ORM models and relationships
- `model/pydantic_models.py` — request validation schemas
- `model/response_model.py` — API response schemas
- `routes/user_routes.py` — user registration, login, profile, CRUD
- `routes/snippet_routes.py` — snippet listing and creation
