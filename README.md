# Document Verifier Project

This project is a Django application designed to convert images of documents, such as Aadhar cards and PAN cards, into text. It verifies the extracted information against a MySQL database and automates the process of verification and data correction. Alerts are sent for admin approval upon detecting errors.

## Features

- Image upload and processing using Tesseract for Optical Character Recognition (OCR).
- Data verification against a MySQL database.
- Automated error detection and correction suggestions.
- Admin alerts for manual approval of corrections.

## Technologies Used

- Django: Web framework for building the application.
- Tesseract: OCR engine for text extraction from images.
- OpenCV: Library for image processing.
- NumPy: Library for numerical operations on images.
- spaCy: NLP library for text validation and correction.
- MySQL: Database for storing user and document information.
## Tesseract Accuracy
The accuracy range for Tesseract OCR is typically 60% to 98%:

98%: Clean, high-resolution, printed text (ideal conditions)
85–95%: Standard scanned documents (good quality)
60–80%: Noisy, low-resolution, or handwritten images
Most practical use cases (printed documents, good scans) fall in the 85–98% range.

## Setup Instructionspip install pymupdf
### 0. Prerequisites
1. **Install Python (version 3.10 or higher recommended):**
   - Download from the official site: https://www.python.org/downloads/
   - During installation, check "Add Python to PATH".
2. **Check Python and pip installation:**
   - Open a command prompt and run:
     ```powershell
     python --version
     pip --version
     ```
   - If these commands show a version number, Python and pip are installed correctly.


These steps are for Windows users. Follow each step carefully and refer to the troubleshooting notes if you get stuck.

### 1. Install MySQL (if not already installed)
1. Go to [MySQL Downloads](https://dev.mysql.com/downloads/installer/) and download the MySQL Installer (choose the "Windows (x86, 32 & 64-bit)" version).
2. Run the installer and select "MySQL Server" and "MySQL Workbench" during setup.
3. When prompted, set a root password. Write this down—you will need it for Django.
4. After installation, open MySQL Workbench or the command prompt and log in:
   **`mysql -u root -p`**
 5. **Add MySQL to your system PATH (if needed):**
      - Find the MySQL `bin` folder (e.g., `C:\Program Files\MySQL\MySQL Server <version>\bin`).
      - Copy the path, then:
         1. Open Windows search, type "Environment Variables", and select "Edit the system environment variables".
         2. Click "Environment Variables".
         3. Under "System variables", find and select "Path", then click "Edit".
         4. Click "New" and paste the MySQL `bin` path. Click OK to save.
      - Open a new command prompt and run:
         ```powershell
         mysql --version
         ```
      - If you see the MySQL version, PATH is set correctly.
5. After logging in to MySQL, run these commands (replace values in <>):
   ```sql
   CREATE DATABASE <your_db_name>;
   CREATE USER '<your_db_user>'@'localhost' IDENTIFIED BY '<your_db_password>';
   GRANT ALL PRIVILEGES ON <your_db_name>.* TO '<your_db_user>'@'localhost';
   FLUSH PRIVILEGES;
   ```
6. Write down the database name, username, and password—you will use them in Django settings.

---

### 2. Clone the repository (GIT-HUB SPECIFIC STEP NOT NEEDED FOR ZIP FILE)
1. Open a command prompt.
2. Run:
   ```sh
   git clone <repository-url>
   cd doc-verifier
   ```
   Replace `<repository-url>` with the actual URL of the project.

---

### 3. Create a virtual environment
Open a command prompt and navigate to your project folder (where manage.py is located):
**`cd path\to\doc-verifier`**
**`python -m venv venv`**
**`venv\Scripts\activate`**
Replace `path\to\doc-verifier` with the actual path to your project folder. This isolates your Python packages for the project.

---

### 4. Upgrade pip (recommended)
Run this command in the same project folder (with the virtual environment activated):
**`python -m pip install --upgrade pip`**
This ensures you have the latest package manager.

---

### 5. Install dependencies
Run this command in the project folder (with the virtual environment activated):
**`pip install -r requirements.txt`**
If you get a MySQL error, also run:
**`pip install mysqlclient`**
If you see `ModuleNotFoundError` for any package, install it with **`pip install <package-name>`**.

---

### 6. Install Tesseract OCR
Tesseract is required for image processing. Install it as follows:
1. Download the installer from [Tesseract at UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki).
2. Run the installer and follow the prompts.
3. **Add Tesseract to your system PATH:**
    - Find the Tesseract installation folder (e.g., `C:\Program Files\Tesseract-OCR`).
    - Copy the path, then:
       1. Open Windows search, type "Environment Variables", and select "Edit the system environment variables".
       2. Click "Environment Variables".
       3. Under "System variables", find and select "Path", then click "Edit".
       4. Click "New" and paste the Tesseract path. Click OK to save.
    - Open a new command prompt and run:
       **`tesseract --version`**
    - If you see the Tesseract version, PATH is set correctly.

---

### 7. Configure the database in Django
1. Open `doc_verifier/settings.py` in a text editor.
2. Find the `DATABASES` section and update it:
   ```python
   DATABASES = {
      'default': {
         'ENGINE': 'django.db.backends.mysql',
         'NAME': '<your_db_name>',
         'USER': '<your_db_user>',
         'PASSWORD': '<your_db_password>',
         'HOST': 'localhost',
         'PORT': '3306',
      }
   }
   ```
3. Save the file.

---

### 8. Run migrations
1. In your command prompt, run:
   **`python manage.py makemigrations`**
   **`python manage.py migrate`**
This sets up the database tables for Django.

---

### 9. Create a superuser for admin access
1. Run:
   **`python manage.py createsuperuser`**
2. Enter a username, email, and password when prompted. Write these down—you will use them to log in at `/admin/`.

---

### 10. Start the development server
**`python manage.py runserver`**
This starts the Django web server.

---

### 11. Access the application
Open your browser and go to:
- Main app: [http://127.0.0.1:8000/verification/](http://127.0.0.1:8000/verification/)
- Admin: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

### Troubleshooting

---

### How to deactivate the virtual environment
To deactivate your virtual environment, make sure you are in the command prompt where your virtual environment is currently activated (you should see `(venv)` at the start of the prompt). You can run this command from any path, as long as the environment is active:
**`deactivate`**
This will return you to your normal command prompt.

---

### How to update requirements.txt
If you install new Python packages while your virtual environment is activated, you should update `requirements.txt` so others can install the same dependencies. In the command prompt (with the virtual environment activated), navigate to your project folder (where `requirements.txt` is located) and run:
**`cd path\to\doc-verifier`**
**`pip freeze > requirements.txt`**
This will overwrite `requirements.txt` with a list of all packages currently installed in your environment.

---

### Contact / Support
If you need help or have questions about this project, feel free to contact:
- Email: your-email@example.com
- GitHub Issues: [Open an issue](https://github.com/your-repo/issues)

When reporting issues, please include:
- Your operating system and Python version
- The exact command you ran and the error message (if any)
- Any steps you already tried to fix the problem

## Usage

- Upload images of Aadhar cards or PAN cards through the web interface.
- The application will process the images, extract text, and verify the information.
- Admins will receive alerts for any discrepancies that require approval.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for details.