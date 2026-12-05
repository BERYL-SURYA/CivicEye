USE civiceye;

CREATE TABLE Users (

    user_id INT AUTO_INCREMENT PRIMARY KEY,

    full_name VARCHAR(100) NOT NULL,

    email VARCHAR(150) NOT NULL UNIQUE,

    phone VARCHAR(15) UNIQUE,

    password_hash VARCHAR(255) NOT NULL,

    role ENUM(
        'SUPER_ADMIN',
        'CITIZEN',
        'OFFICIAL',
        'WORKER'
    ) NOT NULL,

    is_active BOOLEAN DEFAULT TRUE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);


CREATE TABLE Citizens (

    citizen_id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL UNIQUE,

    address TEXT,

    FOREIGN KEY (user_id)
        REFERENCES Users(user_id)

);


CREATE TABLE Departments (

    department_id INT AUTO_INCREMENT PRIMARY KEY,

    department_name VARCHAR(100) NOT NULL,

    description TEXT,

    UNIQUE(department_name)

);


CREATE TABLE Officials (

    official_id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL UNIQUE,

    department_id INT,

    FOREIGN KEY (user_id)
        REFERENCES Users(user_id),

    FOREIGN KEY (department_id)
        REFERENCES Departments(department_id)

);


CREATE TABLE Workers (

    worker_id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL UNIQUE,

    department_id INT,

    employee_code VARCHAR(50) UNIQUE,

    FOREIGN KEY (user_id)
        REFERENCES Users(user_id),

    FOREIGN KEY (department_id)
        REFERENCES Departments(department_id)

);


CREATE TABLE Cities (

    city_id INT AUTO_INCREMENT PRIMARY KEY,

    city_name VARCHAR(100) NOT NULL,

    state VARCHAR(100) NOT NULL,

    country VARCHAR(100) DEFAULT 'India',

    UNIQUE(city_name, state)

);



CREATE TABLE Issue_Categories (

    category_id INT AUTO_INCREMENT PRIMARY KEY,

    category_name VARCHAR(100) NOT NULL UNIQUE,

    description TEXT

);


CREATE TABLE Category_Departments (

    category_id INT NOT NULL,

    department_id INT NOT NULL,

    PRIMARY KEY(category_id, department_id),

    FOREIGN KEY (category_id)
        REFERENCES Issue_Categories(category_id),

    FOREIGN KEY (department_id)
        REFERENCES Departments(department_id)

);


CREATE TABLE Complaints (

    complaint_id INT AUTO_INCREMENT PRIMARY KEY,

    complaint_number VARCHAR(50) NOT NULL UNIQUE,

    citizen_user_id INT NOT NULL,

    category_id INT NOT NULL,

    department_id INT,

    city_id INT NOT NULL,

    

    description TEXT NOT NULL,

    latitude DECIMAL(10,7),

    longitude DECIMAL(10,7),

    priority ENUM(
        'LOW',
        'MEDIUM',
        'HIGH',
        'CRITICAL'
    ) DEFAULT 'MEDIUM',

    status ENUM(
        'REPORTED',
        'VERIFIED',
        'REJECTED',
        'ASSIGNED',
        'IN_PROGRESS',
        'COMPLETED',
        'CLOSURE_VERIFIED',
        'REOPENED'
    ) DEFAULT 'REPORTED',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (citizen_user_id)
        REFERENCES Users(user_id),

    FOREIGN KEY (category_id)
        REFERENCES Issue_Categories(category_id),

    FOREIGN KEY (department_id)
        REFERENCES Departments(department_id),

    FOREIGN KEY (city_id)
        REFERENCES Cities(city_id),

    

);


CREATE TABLE Complaint_Images (

    image_id INT AUTO_INCREMENT PRIMARY KEY,

    complaint_id INT NOT NULL,

    image_path VARCHAR(255) NOT NULL,

    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (complaint_id)
        REFERENCES Complaints(complaint_id)

);


CREATE TABLE Complaint_Status_History (

    history_id INT AUTO_INCREMENT PRIMARY KEY,

    complaint_id INT NOT NULL,

    old_status VARCHAR(50),

    new_status VARCHAR(50) NOT NULL,

    changed_by INT NOT NULL,

    remarks TEXT,

    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (complaint_id)
        REFERENCES Complaints(complaint_id),

    FOREIGN KEY (changed_by)
        REFERENCES Users(user_id)

);
CREATE TABLE Assignments (

    assignment_id INT AUTO_INCREMENT PRIMARY KEY,

    complaint_id INT NOT NULL,

    worker_id INT NOT NULL,

    assigned_by INT NOT NULL,

    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    deadline DATETIME,

    assignment_status ENUM(
        'ASSIGNED',
        'ACCEPTED',
        'IN_PROGRESS',
        'COMPLETED',
        'CANCELLED'
    ) DEFAULT 'ASSIGNED',

    FOREIGN KEY (complaint_id)
        REFERENCES Complaints(complaint_id),

    FOREIGN KEY (worker_id)
        REFERENCES Workers(worker_id),

    FOREIGN KEY (assigned_by)
        REFERENCES Users(user_id)

);


CREATE TABLE Work_Updates (

    update_id INT AUTO_INCREMENT PRIMARY KEY,

    assignment_id INT NOT NULL,

    worker_id INT NOT NULL,

    description TEXT,

    work_status VARCHAR(50),

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (assignment_id)
        REFERENCES Assignments(assignment_id),

    FOREIGN KEY (worker_id)
        REFERENCES Workers(worker_id)

);


CREATE TABLE Work_Images (

    work_image_id INT AUTO_INCREMENT PRIMARY KEY,

    assignment_id INT NOT NULL,

    image_type ENUM(
        'BEFORE',
        'AFTER'
    ) NOT NULL,

    image_path VARCHAR(255) NOT NULL,

    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (assignment_id)
        REFERENCES Assignments(assignment_id)

);
CREATE TABLE AI_Analysis (

    analysis_id INT AUTO_INCREMENT PRIMARY KEY,

    complaint_id INT NOT NULL,

    detected_category VARCHAR(100),

    confidence_score DECIMAL(5,4),

    severity VARCHAR(50),

    model_version VARCHAR(50),

    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (complaint_id)
        REFERENCES Complaints(complaint_id)

);


CREATE TABLE Duplicate_Matches (

    match_id INT AUTO_INCREMENT PRIMARY KEY,

    complaint_id INT NOT NULL,

    matched_complaint_id INT NOT NULL,

    similarity_score DECIMAL(5,4),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (complaint_id)
        REFERENCES Complaints(complaint_id),

    FOREIGN KEY (matched_complaint_id)
        REFERENCES Complaints(complaint_id)

);


CREATE TABLE Notifications (

    notification_id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    message TEXT NOT NULL,

    is_read BOOLEAN DEFAULT FALSE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES Users(user_id)

);


CREATE TABLE Complaint_Feedback (

    feedback_id INT AUTO_INCREMENT PRIMARY KEY,

    complaint_id INT NOT NULL,

    citizen_user_id INT NOT NULL,

    rating INT,

    comments TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (complaint_id)
        REFERENCES Complaints(complaint_id),

    FOREIGN KEY (citizen_user_id)
        REFERENCES Users(user_id)

);