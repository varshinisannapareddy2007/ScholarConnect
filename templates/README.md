
# 🎓 ScholarConnect – Scholarship Finder

ScholarConnect is a web-based Scholarship Finder application developed to help students discover, save, and apply for scholarship opportunities through a single platform.

The application provides separate modules for students and administrators to manage scholarship information and application details efficiently.

## 🚀 Features

### 👩‍🎓 Student Module
- Student Registration and Login
- Student Dashboard
- Search and View Scholarships
- Save Scholarships for Future Reference
- Apply for Scholarships
- Track Application Status
- View Student Profile

### 🔐 Admin Module
- Admin Login
- Admin Dashboard
- View Dashboard Statistics
- Add New Scholarships
- Edit Scholarship Details
- Delete Scholarships
- View Registered Students
- Manage Student Applications
- Update Application Status (Pending, Approved, Rejected)

## 🛠️ Technologies Used

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask

### Database
- MySQL

### Development Tools
- Visual Studio Code
- MySQL Workbench
- Git and GitHub

## 📁 Project Structure

```text
Scholarship_Finder/
│
├── database/
│   └── db.py
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── scholarships.html
│   ├── saved.html
│   ├── applications.html
│   ├── profile.html
│   ├── admin_login.html
│   ├── admin_dashboard.html
│   ├── admin_scholarships.html
│   ├── admin_students.html
│   ├── admin_applications.html
│   └── edit_scholarship.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
│
├── app.py
├── create_admin.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the Project Folder

```bash
cd Scholarship_Finder
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure MySQL Database

- Install and start MySQL Server.
- Create a database named `scholarconnect`.
- Configure your database connection in `database/db.py`.
- Run your database table creation SQL statements.

**Note:** Do not upload database passwords or other secret credentials to GitHub.

### 7. Create Admin Account

Run:

```bash
python create_admin.py
```

Follow the instructions in the script to create the administrator account.

### 8. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## 🎨 UI Design

ScholarConnect uses a modern futuristic interface with:

- Dark background
- Purple color theme
- Responsive page layouts
- User-friendly navigation
- Dashboard cards

## 🗄️ Database Tables

The application uses the following MySQL tables:

1. `students`
2. `admins`
3. `scholarships`
4. `saved_scholarships`
5. `applications`

## 🔮 Future Enhancements

- Scholarship deadline reminders
- Email notifications
- Advanced scholarship filtering
- Document upload functionality
- Downloadable application reports
- Integration with verified scholarship information sources

## 🎯 Project Objective

The main objective of ScholarConnect is to make scholarship information easier to access and simplify the scholarship application management process for students and administrators.

## 👩‍💻 Developed By

**Project Name:** ScholarConnect – Scholarship Finder

**Domain:** Web Development

**Backend:** Python Flask

**Database:** MySQL

---

⭐ If you find this project useful, consider giving it a star!
