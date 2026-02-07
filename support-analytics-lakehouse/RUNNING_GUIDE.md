# Running the Support Analytics Lakehouse Project

This guide provides step-by-step instructions to set up and run the Support Analytics Lakehouse project.

---

## Prerequisites

Before running the project, ensure you have the following installed:

1. **Python 3.11**
2. **Docker** and **Docker Compose**
3. **Make** (optional, for convenience)
4. **Virtual Environment** (if not using Docker)

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd support-analytics-lakehouse
```

### 2. Create and Activate a Virtual Environment (Optional)

If you are not using Docker, create and activate a Python virtual environment:

```bash
python -m venv create
source create/Scripts/activate  # On Windows
# OR
source create/bin/activate      # On macOS/Linux
```

### 3. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

---

## Running the Project

### 1. Using Docker Compose

To run the project with Docker Compose:

```bash
docker-compose up
```

This will start all the necessary services defined in the `docker-compose.yml` file.

### 2. Running Locally

If you prefer to run the project locally without Docker:

1. Ensure the virtual environment is activated.
2. Run the main application:

```bash
python app/main.py
```

---

## Project Structure

- **app/**: Contains the main application code.
- **data/**: Stores the data files (bronze, silver, and samples).
- **sql/**: Contains SQL scripts for analytics.
- **create/**: Virtual environment folder.

---

## Additional Notes

- Update the `.env` file with the required environment variables before running the project.
- Refer to the `README.md` for more details about the project.

---

## Troubleshooting

- If you encounter issues with Docker, ensure Docker is running and you have sufficient permissions.
- For Python-related issues, ensure the correct virtual environment is activated and dependencies are installed.

---

For further assistance, contact the project maintainer.