# Anti Credit Card Fraud Detection Backend

This project is a backend service for detecting credit card fraud using a machine learning model. It is built with FastAPI and provides various API endpoints for predicting fraud, retrieving random transactions, and a WebSocket endpoint for live data feed.

## Project Structure

```
anti-credit-card-fraud-backend
├── src
│   └── main.py          # FastAPI application for fraud detection
├── requirements.txt     # Python dependencies
├── Dockerfile           # Docker image configuration
├── .dockerignore        # Files to ignore when building Docker image
├── .gcloudignore        # Files to ignore when deploying to Google Cloud
├── cloudbuild.yaml      # Google Cloud Build configuration
└── deploy.sh            # Deployment script for Google Cloud Run
```

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd anti-credit-card-fraud-backend
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application locally:**
   ```bash
   uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
   ```

5. **Access the API:**
   Open your browser and navigate to `http://localhost:8000/docs` to view the API documentation.

## Deployment Instructions

To deploy the application to Google Cloud Run, you can use the provided `deploy.sh` script:

1. **Make the script executable:**
   ```bash
   chmod +x deploy.sh
   ```

2. **Run the deployment script:**
   ```bash
   ./deploy.sh
   ```

## Usage

- **Get a random transaction:**
  - Endpoint: `GET /random_transaction`
  - Query parameter: `transaction_type` (optional, values: `legitimate`, `fraud`, `any`)

- **Predict fraud for a transaction:**
  - Endpoint: `POST /predict_original`
  - Request body: JSON object containing transaction features.

- **WebSocket for live feed:**
  - Endpoint: `ws://<your-cloud-run-url>/ws/live_feed`

## License

This project is licensed under the MIT License. See the LICENSE file for more details.