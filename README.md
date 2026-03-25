# Tuition Finder Platform

Welcome to the **Tuition Finder Platform**! This is a comprehensive Django-based web application designed to connect Students, Teachers, and Educational Institutions seamlessly. Whether you are a student looking for a private home tutor, a teacher wanting to offer classes (privately or under an institution), or an institution looking to hire teachers and offer admissions, this platform has you covered.

## 🚀 Features

### For Students:
- **Search & Browse**: Find private teachers or institutions based on your educational needs.
- **Tuition Requests**: Send requests to private teachers for "Home Tuition" or "Student Home Tuition".
- **Institution Admissions**: Apply for admissions directly to registered educational institutions.
- **Dashboard**: Track the status of your admission and tuition requests (Pending, Approved, Rejected).
- **Feedback & Reports**: Share your learning experience or report issues directly to the admin.

### For Teachers:
- **Flexible Modes**: Work independently as a "Private Teacher" or get employed under an "Institution".
- **Rate Management**: Private teachers can set and display their hourly fee (`fee_per_hour`) on their profile.
- **Request Management**: Accept or reject tuition requests from students directly from the dashboard.
- **Vacancy Application**: Browse open teaching vacancies posted by institutions and apply for them.

### For Institutions:
- **Teacher Recruitment**: Post job vacancies, review applications from registered teachers, and hire them.
- **Student Admissions**: Manage admission requests from students.
- **Institution Dashboard**: Track pending vacancy applications and student admissions centrally.

### For Administrators:
- **Approval Workflow**: Approve or reject newly registered Institutions and Teachers.
- **Platform Monitoring**: View lists of all active students, teachers, and institutions.
- **Feedback Management**: Read feedback from users and reply directly from the admin panel.
- **Content Moderation**: Review platform reports and take necessary actions.

## 🛠️ Technology Stack
- **Backend**: Python, Django
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 4
- **Database**: SQLite (Default)

## ⚙️ Installation & Setup

If you want to run this project locally, follow these steps:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/VishnuSuresh0204/Tution-Finder.git
   cd Tution-Finder
   ```

2. **Set up a Virtual Environment (Optional but recommended):**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies:**
   Make sure you have Django installed. If there's a `requirements.txt`, install it via pip. Otherwise:
   ```bash
   pip install django
   ```

4. **Apply Database Migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a Superuser (Admin):**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the Development Server:**
   ```bash
   python manage.py runserver
   ```

7. **Access the Application:**
   Open your browser and navigate to `http://127.0.0.1:8000/`.

## 🤝 Contributing
Feel free to fork this project, submit issues, and create pull requests to improve the platform!

## 📜 License
This project is open-source and available under the MIT License.
