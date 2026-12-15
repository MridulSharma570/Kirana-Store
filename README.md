# SMART INVENTORY HUB

A local business management and POS application for Kirana stores. It includes inventory, billing, sales history, customer credit (Udhaar), suppliers, purchases, employees, expenses, reports, and Python-based forecasting.

## Technology

- Frontend: HTML, CSS, and JavaScript
- Backend: Python standard-library HTTP server
- Database: SQLite
- AI-style reports: Python sales and inventory calculations
- External Python dependencies: None

## Features

- Fast POS billing with GST, discount, and payment modes
- Product inventory with SKU, barcode, category, stock, and reorder levels
- Automatic stock deduction and invoice receipt printing
- Sales history, invoice search, CSV export, and invoice deletion
- Customer credit ledger and supplier payable management
- Purchases, damaged/expired stock, customer returns, and employee attendance
- Expenses, profit reports, top-selling products, and store health score
- 7-day sales chart and Python forecast endpoint
- JSON backup/restore and bulk product CSV import
- Store profile, theme, receipt footer, and billing settings
- Local SQLite persistence with browser storage fallback

## Project Structure

```text
.
|-- backend_python/
|   |-- app.py                 # Python API and HTTP server
|   `-- smart_inventory.db     # SQLite database
|-- frontend/
|   |-- login.html
|   |-- index.html
|   |-- auth.js
|   |-- app.js
|   `-- styles.css
|-- python_ai/
|   `-- forecast.py
|-- database/
|   `-- schema.sql
|-- index.html                 # Redirect to the frontend
|-- run_python_backend.bat     # Windows launcher
`-- run_python_backend.sh      # Linux/macOS launcher
```

## Requirements

- Python 3.9 or newer
- A modern web browser

No third-party Python packages are required.

## Run on Windows

From the project directory, double-click `run_python_backend.bat`, or run:

```powershell
python backend_python\app.py
```

Open <http://localhost:5000>.

## Run on Linux or macOS

```bash
chmod +x run_python_backend.sh
./run_python_backend.sh
```

Then open <http://localhost:5000>.

You can also run the server directly:

```bash
python3 backend_python/app.py
```

## Demo Accounts

| Role | Username | Password |
|---|---|---|
| Owner | `owner` | `1234` |
| Manager | `manager` | `1234` |
| Employee | `employee` | `1234` |

## Data Storage

The application stores backend data in:

```text
backend_python/smart_inventory.db
```

Use **Tools > Backup / Restore** to export or restore application data. Do not delete the SQLite database unless you intend to reset the backend data.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/ping` | Backend and database health |
| POST | `/api/login` | Authenticate a user |
| POST | `/api/register` | Register a user |
| GET | `/api/store` | Load saved application state |
| POST | `/api/store` | Save application state |
| GET | `/api/forecast` | Generate a forecast from saved state |
| POST | `/api/forecast` | Generate a forecast from provided state |

## Development

Run the server and open the app through `localhost:5000`. Opening `frontend/index.html` directly only provides browser-local fallback behavior and will not use the SQLite backend.

## License

No license has been specified for this project.
