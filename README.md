# Big Data Relationship Compatibility Analyzer 💘

A premium, full-stack application that uses **Apache Spark** and **MongoDB** to analyze user compatibility through modern vector similarity algorithms (LSH).

## 🚀 Quick Start (Windows)

1. **Install Dependencies**:
   - Ensure you have [Python 3.10+](https://www.python.org/) installed.
   - (Optional) Install [MongoDB Community Server](https://www.mongodb.com/try/download/community).
   - (Optional) Install [Java 11/17](https://www.oracle.com/java/technologies/downloads/) for Apache Spark features.

2. **Run the App**:
   - Double-click `run.bat` in the root directory.
   - This will:
     - Install Python libraries (`fastapi`, `pyspark`, `pymongo`, etc.).
     - Generate a synthetic dataset of 5,000+ profiles.
     - Start the Backend API (Port 8000).
     - Start the Frontend Web Server (Port 3000).

3. **Access the UI**:
   - Open [http://localhost:3000](http://localhost:3000) in your browser.

## 🏗️ Architecture

- **Frontend**: Vanilla HTML5/CSS3 with Glassmorphism UI and Canvas Confetti effects.
- **Backend**: FastAPI (Python) for real-time compatibility calculation and MongoDB integration.
- **Data Pipeline**: 
  - `data_generator.py`: Creates JSON-based synthetic profile data.
  - `spark_processor.py`: Uses **Apache Spark** and **Locality Sensitive Hashing (LSH)** to find approximate nearest neighbors in high-dimensional trait space.
- **Database**: MongoDB stores the pre-calculated similarity matches for rapid lookup.

## 🛠️ Features

- **Neon UI/UX**: Aesthetic dark mode with glowing accents and smooth transitions.
- **Vector Math**: Uses Euclidean Distance to calculate real-time compatibility between any two users.
- **Big Data Scalability**: Designed to handle millions of profiles using Spark's distributed processing.

---
*Developed with ❤️ using Apache Spark, MongoDB, and FastAPI.*
