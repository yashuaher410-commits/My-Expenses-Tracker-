# My-Expenses-Tracker-
A Personal Expense Tracker using Python Flask and MySQL.


My Expense Tracker 💰

Project Overview

My Expense Tracker is a web-based application developed using Python, Flask, and MySQL. It helps users manage their daily income and expenses in an organized way.

Features

- User Registration and Login
- Secure Password Hashing
- Add Income and Expenses
- Edit and Delete Transactions
- View Total Income, Expenses, and Balance
- Monthly Expense Reports
- Expense Analytics with Pie Chart and Bar Graph
- Download Monthly PDF Reports
- User-specific Transaction History

Technologies Used

- Frontend: HTML, CSS, JavaScript
- Backend: Python, Flask
- Database: MySQL
- Tools: VS Code, XAMPP, phpMyAdmin
- Charts: Chart.js
- PDF Generation: ReportLab

Project Structure

My-Expenses-Tracker/
│
├── app.py
├── db.py
├── pdf_report.py
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── edit.html
│   ├── analytics.html
│   └── monthly_report.html
│
└── README.md

How to Run the Project

1. Install Python and XAMPP.
2. Start MySQL from XAMPP.
3. Create the "expense_tracker" database in phpMyAdmin.
4. Create the required database tables.
5. Configure your local MySQL connection in "db.py".
6. Install the required Python packages:

pip install flask mysql-connector-python reportlab

7. Run the application:

python app.py

8. Open your browser and visit:

http://127.0.0.1:5000/

Project Purpose

This project was developed as a practical learning project to understand Python web development, database connectivity, user authentication, and expense management.

Developer

Yashwanti Aher

Future Enhancements

- Advanced Expense Reports
- Improved Dashboard Design
- Additional Financial Insights