# Waddle Django Project

Your All-Access Pass to Campus Life

Visit our '1.0' Release to find out more

## Test Note

We have at multiple unit tests and behavioral tests in this repository, located in files named `test_*.py` in dedicated `test` folders under '/mapapp.

---

## Running Specific Tests

### 1. Unit Tests

```bash
cd midjourney
python manage.py test mapapp.test.unit_tests
```
---

### 2. Behavioral Tests

• Behavioral tests require Selenium, make sure to install it first:

```bash
pip install selenium
```

```bash
cd midjourney
python manage.py test mapapp.test.behavior_tests
```

---

## The Heroku app has already been created and deployed.

Login information and other details can be found in the `v1.0` tagged release on GitHub.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Database Setup](#database-setup)
- [Creating a Superuser](#creating-a-superuser)
- [Running the Development Server](#running-the-development-server)

## Prerequisites

Before you begin, ensure you have the following installed on your machine:

- [Python 3.8+](https://www.python.org/downloads/)
- [pip](https://pip.pypa.io/en/stable/)
- [Git](https://git-scm.com/downloads)
- [Virtualenv](https://virtualenv.pypa.io/en/latest/) (optional but recommended)

## Installation

### 1. Clone the Repository

Open your terminal and clone the repository:

```bash
git clone <YOUR_GITHUB_REPO_URL>
cd midjourney
```

*Replace `<YOUR_GITHUB_REPO_URL>` with the URL of your Git repository.*

### 2. Create and Activate a Virtual Environment

It's recommended to use a virtual environment to manage project dependencies.

```bash
python3 -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

### 3. Install Dependencies

Install the required Python packages using `pip`:

```bash
pip install -r requirements.txt
```

## Configuration

### 1. Set Up Environment Variables

The project uses environment variables to manage sensitive information like the Django secret key and the Mapbox API token.

1. **Create a `.env` File:**

   Copy the provided `.env.example` to `.env`:

   ```bash
   cp .env.example .env
   ```

2. **Edit the `.env` File:**

   Open the `.env` file in your preferred text editor and set the following variables:

   ```env
   SECRET_KEY=your_django_secret_key_here
   MAPBOX_ACCESS_TOKEN=your_mapbox_access_token_here
   DEBUG=True
   ```

   - **SECRET_KEY:** Generate a unique secret key for Django. You can use Django's `get_random_secret_key` method:

     ```python
     from django.core.management.utils import get_random_secret_key
     print(get_random_secret_key())
     ```

   - **MAPBOX_ACCESS_TOKEN:** Obtain your Mapbox access token from your [Mapbox account](https://account.mapbox.com/access-tokens/).

### 2. Ensure `.env` is Excluded from Git

The `.gitignore` file is configured to exclude the `.env` file, ensuring that sensitive information is not committed to the repository.

## Database Setup

### 1. Apply Migrations

Apply the database migrations to set up the necessary database tables:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 2. Import Initial Data

Import the initial data from the JSON file:

```bash
python manage.py loaddata tagapp/fixtures/tags.json
python manage.py loaddata users/fixtures/users.json
python manage.py loaddata mapapp/fixtures/april_events_updated.json
```

## Creating a Superuser

Create a superuser account to access the Django admin interface:

```bash
python manage.py createsuperuser
```

Follow the prompts to set up your superuser account with a username, email, and password.

## Running the Development Server

Start the Django development server with the following command:

```bash
python manage.py runserver
```

Access the application by navigating to `http://127.0.0.1:8000/` in your web browser.

---

**Note:** Ensure that all environment variables are correctly set in your `.env` file before running the application. Do not share your `.env` file or expose sensitive information in the repository.
