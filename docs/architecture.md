# YouExpress Architecture

## Overview

YouExpress is structured as a **modular monolith** using a lightweight Clean Architecture approach. The codebase is organized by business feature under `app/modules/`, while shared infrastructure lives under `app/core/` and `app/shared/`.

## Request Flow

Each feature module follows a strict four-layer flow:

```text
Router → Service → Repository → Database
```

1. **Router (`router.py`)**: Defines HTTP endpoints, request/response schemas, status codes, and dependency injection. Delegates business operations to the service layer.
2. **Service (`service.py`)**: Contains business logic, validations, status transition rules, and orchestration across repositories or external APIs. Uses mappers (`mapper.py`) to translate between models and schemas.
3. **Repository (`repository.py`)**: Encapsulates SQLAlchemy queries and database persistence using the shared database session.
4. **Database (`models.py`)**: Defines SQLAlchemy 2 ORM entities inheriting from the shared `Base` in `app/core/database.py`.

## Feature-Based Organization

| Module | Responsibility |
|---|---|
| `clients` | Sender (`ClientExpediteur`) management |
| `recipients` | Recipient (`Destinataire`) management |
| `couriers` | Courier (`Livreur`) management |
| `zones` | Delivery zone (`Zone`) management |
| `parcels` | Parcel (`Colis`) creation, updates, filtering, and courier assignment |
| `tracking` | Shipment tracking and status history (`HistoriqueStatut`) |
| `chatbot` | Customer support chatbot (communicates with an external LLM REST API via HTTPX; no database model or repository) |
