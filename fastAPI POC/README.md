# FastAPI POC

A simple FastAPI proof of concept application demonstrating basic CRUD operations.

## Features

- **CRUD Operations**: Create, Read, Update, Delete items
- **Automatic API Documentation**: Interactive Swagger UI and ReDoc
- **Data Validation**: Using Pydantic models
- **CORS Support**: Cross-origin resource sharing enabled
- **Search Functionality**: Search items by name
- **Health Check**: Basic health monitoring endpoint

## API Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check
- `GET /items` - Get all items
- `GET /items/{item_id}` - Get specific item
- `POST /items` - Create new item
- `PUT /items/{item_id}` - Update existing item
- `DELETE /items/{item_id}` - Delete item
- `GET /items/search/{query}` - Search items by name

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Access the API

- **Application**: http://localhost:8000
- **Interactive API docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API docs (ReDoc)**: http://localhost:8000/redoc

## Example Usage

### Create an Item
```bash
curl -X POST "http://localhost:8000/items" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Smartphone",
       "description": "Latest model smartphone",
       "price": 599.99,
       "in_stock": true
     }'
```

### Get All Items
```bash
curl -X GET "http://localhost:8000/items"
```

### Get Specific Item
```bash
curl -X GET "http://localhost:8000/items/1"
```

### Update an Item
```bash
curl -X PUT "http://localhost:8000/items/1" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Gaming Laptop",
       "description": "High-performance gaming laptop",
       "price": 1299.99,
       "in_stock": true
     }'
```

### Delete an Item
```bash
curl -X DELETE "http://localhost:8000/items/1"
```

### Search Items
```bash
curl -X GET "http://localhost:8000/items/search/laptop"
```

## Project Structure

```
fastAPI POC/
├── main.py              # Main FastAPI application
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Data Models

### Item
- `id`: Integer (auto-generated)
- `name`: String (required)
- `description`: String (optional)
- `price`: Float (required)
- `in_stock`: Boolean (default: true)

## Development

The application uses in-memory storage for simplicity. In a production environment, you would typically integrate with a database like PostgreSQL, MySQL, or MongoDB.

### Adding Database Integration

To add database support, consider using:
- **SQLAlchemy** with **Alembic** for SQL databases
- **Tortoise ORM** for async ORM
- **Motor** for MongoDB

## Testing

You can test the API using:
- The built-in Swagger UI at `/docs`
- Postman or similar API testing tools
- curl commands (as shown above)
- Python requests library

## License

This is a proof of concept application for demonstration purposes.
