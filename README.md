# 🏙️ CivicEye
### Smart Public Issue Reporting & Municipal Management System

**Making cities smarter, cleaner, and more accountable.**

CivicEye is a web-based civic issue management platform designed to bridge the gap between citizens and municipal authorities. It enables citizens to report public infrastructure and sanitation issues, while providing government officials with a centralized platform to monitor, manage, and resolve complaints.

By combining location-based constituency detection, role-based access, and real-time complaint status tracking, CivicEye aims to make public issue management more transparent, organized, and efficient.

---

## 🌟 Project Overview

In many cities, citizens face difficulties reporting public issues and tracking whether their complaints have been addressed.

CivicEye addresses this problem through a centralized digital platform where:

- Citizens can report public issues with photographs and descriptions.
- The system identifies the relevant Assembly Constituency using geographical data.
- Officials can view, verify, and manage complaints.
- Complaint progress can be updated and monitored.
- Citizens can track the status of their reported issues.

**Pilot Location:** Coimbatore, Tamil Nadu, India 🇮🇳

---

## ✨ Key Features

### 👤 1. Citizen Module
- Citizen registration and secure login.
- Submit civic complaints with photographs.
- Select issue categories and provide descriptions.
- Location-based complaint reporting.
- Track complaint status.
- View previously submitted complaints.

### 🏛️ 2. Official Module
- Secure official login.
- View complaints relevant to the official's jurisdiction.
- Access complaint details and uploaded photographs.
- Verify reported complaints.
- Update complaint progress and resolution status.
- Manage assigned complaints.

### 🔐 3. Super Admin Module
- Dedicated Super Admin authentication.
- Centralized administrative dashboard.
- Monitor the overall complaint management system.
- Manage and oversee the platform's operations.

### 📍 4. Location-Based Constituency Detection
- Uses geographical boundary data in GeoJSON format.
- Uses GPS coordinates to identify the corresponding Assembly Constituency.
- Uses Python Shapely for geographical point-in-polygon operations.
- Helps route complaints to the appropriate jurisdiction.

### 📊 5. Complaint Management
- Centralized complaint tracking.
- Complaint categorization.
- Status-based complaint monitoring.
- Photograph-based issue documentation.
- Transparent complaint progress updates.

---

## 🔄 How CivicEye Works


       CITIZEN
          |
          v
    Report a Public Issue
          |
          v
   Upload Photo & Details
          |
          v
   Capture GPS Location
          |
          v
  Constituency Detection
          |
          v
   Complaint Submission
          |
          v
   OFFICIAL DASHBOARD
          |
          v
    Review & Verify
          |
          v
   Coordinate Resolution
          |
          v
   Update Complaint Status
          |
          v
    Citizen Tracks Progress


---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | MySQL |
| Database Connector | MySQL Connector |
| Geographical Processing | Shapely |
| Geographical Data | GeoJSON |
| Authentication | Flask Sessions, Werkzeug Password Hashing |
| Configuration | Python-dotenv |
| Version Control | Git, GitHub |

---

## 🏗️ Project Structure


CivicEye/
│
├── app/
│   ├── models/
│   │   └── database.py
│   │
│   ├── routes/
│   │   ├── auth.py
│   │   ├── complaints.py
│   │   └── super_admin.py
│   │
│   ├── services/
│   │   └── constituency_service.py
│   │
│   ├── static/
│   │   └── css/
│   │       └── style.css
│   │
│   ├── templates/
│   │   ├── index.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── citizen_dashboard.html
│   │   ├── report_issue.html
│   │   ├── citizen_complaint_tracking.html
│   │   ├── official_dashboard.html
│   │   ├── official_complaint_details.html
│   │   ├── admin_dashboard.html
│   │   └── super_admin_dashboard.html
│   │
│   └── __init__.py
│
├── data/
│   └── constituency_boundaries/
│       └── *.geojson
│
├── database/
│   └── schema.sql
│
├── config.py
├── run.py
├── requirements.txt
├── check_database.py
├── check_constituencies.py
└── .gitignore


---

## ⚙️ Installation & Setup

Follow these steps to run CivicEye locally.

### 1. Clone the Repository


git clone https://github.com/BERYL-SURYA/CivicEye.git


Navigate into the project:


cd CivicEye


### 2. Create a Virtual Environment


python -m venv venv


Activate it on Windows:


venv\Scripts\activate


### 3. Install Dependencies


pip install -r requirements.txt


### 4. Configure MySQL Database

1. Install and start MySQL Server.
2. Open MySQL Workbench.
3. Create the database named `civiceye`.
4. Open and execute `database/schema.sql`.
5. Confirm that the required tables have been created.

### 5. Configure Environment Variables

Create a `.env` file in the project's root directory.

Add the following configuration:


SECRET_KEY=your_secret_key

MYSQL_HOST=localhost
MYSQL_USER=your_mysql_username
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=civiceye


**Important:** Replace the example values with your own local configuration. Never upload your `.env` file to GitHub.

### 6. Run the Application


python run.py


Open your browser and visit:


http://127.0.0.1:5000/


🎉 CivicEye is now running locally!

---

## 📍 Geographical Data

CivicEye uses GeoJSON geographical boundary files to support location-based Assembly Constituency detection.

The system uses:

- GPS latitude and longitude.
- GeoJSON constituency boundary data.
- Shapely geometry processing.
- Point-in-polygon detection.

This approach helps identify the constituency associated with a reported civic issue.

---

## 🔒 Security

CivicEye incorporates security practices such as:

- Password hashing using Werkzeug.
- Role-based access control.
- Environment-based configuration.
- Database credentials stored outside source code.
- File upload size restrictions.
- Git exclusions for sensitive and temporary files.

---

## 🎯 Project Objectives

1. Simplify the process of reporting public infrastructure issues.
2. Improve communication between citizens and municipal authorities.
3. Automate geographical constituency identification.
4. Provide centralized complaint monitoring.
5. Improve transparency in complaint resolution.
6. Support more organized civic administration.

---

## 🚀 Future Enhancements

Potential improvements for future versions include:

- AI-based civic issue classification.
- Duplicate complaint detection.
- Interactive GIS-based complaint maps.
- SMS and email notifications.
- Analytics and complaint trend visualization.
- Mobile application integration.
- Automated complaint prioritization.

---

## 💡 Real-World Impact

CivicEye aims to transform traditional civic complaint handling into a more accessible and transparent digital process.

By connecting citizens with the appropriate authorities and providing visibility into complaint progress, the platform can contribute to better public infrastructure management and more responsive cities.

**Report. Track. Resolve. Build Better Cities.**

---

## 👨‍💻 Developer

**Developed by:** Beryl Surya

**Project:** CivicEye – Smart Public Issue Reporting & Municipal Management System

**GitHub Repository:** BERYL-SURYA/CivicEye

---

<p align="center">
  <b>🏙️ CivicEye — Building Better Communities Through Technology.</b>
</p>