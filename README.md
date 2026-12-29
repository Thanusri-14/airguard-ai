# 🌍 AirGuard AI
### AI-Powered Urban Air Quality Monitoring & Forecasting Platform

Developed by Thanusri Mekarthi

AirGuard AI is an end-to-end environmental intelligence platform that combines real-world air-quality data, machine learning, PostgreSQL, FastAPI, Streamlit, and Power BI to monitor pollution, forecast PM2.5 concentrations, and support data-driven environmental decisions.

The project demonstrates a complete data analytics and machine learning workflow, from API integration and data collection to predictive modeling and interactive visualization.

---

## 🎯 Problem Statement

Air pollution is a major environmental challenge in urban areas.

Air-quality information is often distributed across different platforms, making it difficult to:

- Monitor pollution across multiple cities.
- Understand historical pollution patterns.
- Anticipate changes in PM2.5 concentrations.
- Interpret pollution-related health advisories.
- Compare environmental conditions between cities.

AirGuard AI addresses these challenges through an integrated monitoring, forecasting, and analytics platform.

---

## 🚀 Key Features

### 🌍 Multi-City Air Quality Monitoring

Monitor five Indian cities:

- Hyderabad
- Delhi
- Mumbai
- Bengaluru
- Chennai

Track:

- Air Quality Index (AQI)
- PM2.5 concentration
- PM10 concentration
- Historical pollution trends
- Latest available observations

### 🤖 Machine Learning Forecasting

AirGuard AI uses Random Forest regression models to forecast PM2.5 concentrations.

Supported forecast horizons:

- 1 hour
- 6 hours
- 24 hours

Users can select a city and forecast horizon to view:

- Current PM2.5
- Predicted PM2.5
- Forecast timestamp
- Model information

### ❤️ Health Risk Intelligence

The platform provides:

- AQI-based health advisories
- Elevated-pollution indicators
- Pollution severity classifications
- Historical exposure-related patterns
- General outdoor activity guidance

Health advisories are informational and do not constitute medical advice.

### 🏙️ City Decision Intelligence

Supports environmental monitoring decisions through:

- City-level pollution comparisons
- Elevated AQI frequency
- Monitoring priority indicators
- Data freshness analysis
- Suggested operational actions

### 📊 Interactive Analytics

The application includes:

- Interactive Streamlit dashboards
- Plotly visualizations
- City and forecast-horizon filters
- Historical date-range selection
- Downloadable data
- Five Power BI analytics dashboards

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, Random Forest |
| Database | PostgreSQL |
| Containerization | Docker |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Visualization | Plotly, Power BI |
| API Integration | Open-Meteo |
| Development | VS Code, Git, GitHub |

---

## 🏗️ System Architecture

```text
          External Air Quality API
                    |
                    v
             Python Collector
                    |
                    v
             PostgreSQL Database
                    |
             +------+------+
             |             |
             v             v
       ML Forecasting   Power BI
             |
             v
       FastAPI Backend
             |
             v
      Streamlit Application
             |
             v
        End Users
```

### Data Pipeline

1. Collect air-quality observations using external APIs.
2. Process and validate the collected data using Python.
3. Store historical readings in PostgreSQL.
4. Train Random Forest regression models.
5. Generate PM2.5 forecasts through FastAPI.
6. Display interactive insights in Streamlit.
7. Analyze historical patterns and model performance in Power BI.

---

## 📂 Project Structure

```text
airguard_ai/
|
├── models/
│
├── app.py
├── AirGuard_5_Dashboards.py
│
├── collect_multi_city.py
├── collect_history.py
├── save_to_postgres.py
├── upload_history.py
│
├── train_multi_horizon.py
│
├── model_summary.csv
├── multi_horizon_evaluation.csv
├── powerbi_air_quality.csv
│
├── AirGuard_AI_Analytics.pbix
│
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

The structure above represents the recommended cleaned repository layout. Some files may need to be moved or renamed during GitHub preparation.

---

## 🤖 Machine Learning Methodology

### Algorithm

**Random Forest Regressor**

The project uses supervised machine learning to forecast future PM2.5 concentrations.

### Forecast Horizons

| Horizon | Prediction |
|---|---|
| 1 Hour | Short-term PM2.5 forecast |
| 6 Hours | Medium-term PM2.5 forecast |
| 24 Hours | Next-day PM2.5 forecast |

### Model Evaluation

Model performance is evaluated using:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Baseline model comparison
- Percentage improvement over baseline

Evaluation results are stored in:

```text
model_summary.csv
multi_horizon_evaluation.csv
```

Actual performance values should be taken from these files rather than estimated.

---

## 📊 Power BI Dashboards

AirGuard AI includes five analytics dashboards.

### Dashboard 1: Executive Overview

Provides an overall view of air-quality conditions.

Features:

- Average AQI
- PM2.5 and PM10 indicators
- City-level pollution comparisons
- Historical AQI trends
- Latest city readings

### Dashboard 2: Pollution Pattern Intelligence

Analyzes when pollution levels change.

Features:

- Hourly AQI patterns
- Day-of-week comparisons
- Pollution heatmaps
- Daily AQI variability
- Elevated-pollution analysis

### Dashboard 3: ML Forecast Intelligence

Evaluates machine learning performance.

Features:

- Actual vs predicted PM2.5
- Random Forest vs baseline comparison
- MAE and RMSE
- Forecast error analysis
- Multi-horizon model evaluation

### Dashboard 4: Health Risk & Exposure Intelligence

Provides environmental exposure indicators.

Features:

- AQI warning levels
- Elevated-pollution frequency
- Historical lower-pollution hours
- AQI-based health advisories
- Pollution warning patterns

### Dashboard 5: City Decision Intelligence

Supports city-level environmental monitoring.

Features:

- Monitoring priorities
- Data freshness
- City comparisons
- Elevated AQI frequency
- Suggested operational actions

**Note:** Power BI dashboards are provided as a separate Desktop report. Online Power BI embedding is not required to run the Streamlit application.

---

## 🔌 FastAPI Endpoints

The backend exposes the following endpoints:

| Endpoint | Purpose |
|---|---|
| `/cities` | Retrieve monitored cities |
| `/predict` | Generate prediction |
| `/forecast/{city}` | Generate city-specific PM2.5 forecast |
| `/alerts/{city}` | Retrieve city pollution alerts |

### Example Forecast Request

```http
GET /forecast/Hyderabad?horizon_hours=6
```

### Example Response Structure

```json
{
  "city": "Hyderabad",
  "horizon_hours": 6,
  "latest_reading_time": "<latest observation timestamp>",
  "forecast_time": "<forecast target timestamp>",
  "current_pm25": "<current PM2.5 value>",
  "predicted_pm25": "<predicted PM2.5 value>",
  "unit": "µg/m³",
  "model": "Random Forest Regressor"
}
```

The values shown above are placeholders illustrating the response structure.

---

## ⚙️ Installation and Setup

### Prerequisites

Install:

- Python
- PostgreSQL through Docker
- Docker Desktop
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AirGuard-AI.git
cd AirGuard-AI
```

Replace `YOUR_USERNAME` with your GitHub username.

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file:

```env
DB_HOST=127.0.0.1
DB_PORT=5433
DB_NAME=airguard_db
DB_USER=postgres
DB_PASSWORD=YOUR_DATABASE_PASSWORD

AIRGUARD_API_URL=http://127.0.0.1:8000
```

Do not commit `.env` to GitHub.

### Step 5: Start PostgreSQL

Start the PostgreSQL Docker container configured for the project.

Example:

```powershell
docker start airguard-postgres
```

This assumes the container already exists.

### Step 6: Prepare the Database

Create the required PostgreSQL database and tables, then run the project's data collection and loading scripts.

The exact initialization commands depend on the database setup included in the repository.

### Step 7: Start FastAPI

```powershell
uvicorn app:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 8: Start Streamlit

Open another terminal:

```powershell
streamlit run AirGuard_5_Dashboards.py
```

The application should open in your browser.

---

## 🔄 Data Updates

AirGuard AI supports updating air-quality observations through its Python collection pipeline.

The collector can be scheduled using Windows Task Scheduler.

The update process is:

1. Fetch available air-quality observations.
2. Validate and process records.
3. Insert new records into PostgreSQL.
4. Refresh application data.
5. Generate forecasts using the latest available observations.

Automatic collection depends on the scheduler, database availability, and external API data availability.

---

## 🔐 Security

The repository should exclude:

- Database passwords
- API credentials
- `.env`
- Virtual environments
- Temporary files
- Logs
- Local secrets

Sensitive configuration must be provided through environment variables.

---

## ⚠️ Limitations

- Machine learning forecasts are estimates and may differ from actual future PM2.5 concentrations.
- Data freshness depends on the external API and collection schedule.
- The application requires access to PostgreSQL and FastAPI.
- AQI health advisories are general informational guidance.
- The system is not an official environmental monitoring service.
- Power BI dashboards are maintained separately from the Streamlit application.

---

## 🔮 Future Enhancements

- Cloud deployment
- Automated data pipeline monitoring
- Forecast confidence intervals
- Additional Indian cities
- Model drift monitoring
- Automated alert notifications
- Improved environmental decision-support features

---

## 👩‍💻 Developer

**Thanusri Mekarthi**

AI, Machine Learning & Data Analytics Enthusiast

**Project:** AirGuard AI

**Technologies:** Python, SQL, Machine Learning, FastAPI, Streamlit, Docker, PostgreSQL, Power BI

---

## 📜 License

This project is released under the MIT License, subject to any applicable third-party copyright and license obligations.

Copyright © 2026 Thanusri Mekarthi.

See the [LICENSE](LICENSE) file for details.

---

## ⭐ Project Highlights

AirGuard AI demonstrates practical experience in:

- End-to-end machine learning development
- API integration
- Data engineering
- PostgreSQL database management
- Backend API development
- Interactive application development
- Business intelligence
- Environmental analyticsven decision support

If you find this project useful, consider giving the repository a ⭐.

