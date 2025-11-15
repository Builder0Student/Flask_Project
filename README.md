# ArabCast - Islamic & Arabic Audio Platform

A professional Flask-based web application for streaming Islamic broadcasts, Quran recitations, and Arabic cultural content.

## Features

- **User Authentication**: Secure login and registration system with password hashing
- **Content Library**: Browse Islamic broadcasts, Quran recitations, and Arabic content
- **Personalized Experience**: User recommendations based on activity
- **Interactive Features**: Like, comment, and save favorite content
- **Dark Mode**: Toggle between light and dark themes
- **Responsive Design**: Professional UI that works on all devices
- **Search Functionality**: Find content easily with search filters

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login with password encryption
- **Frontend**: HTML, CSS, JavaScript
- **Styling**: Custom CSS with CSS variables for theming

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Flask_Project
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Open your browser and navigate to:
```
http://localhost:5000
```

## Features Breakdown

### User Features
- Register new accounts with username, email, and password
- Secure login with "remember me" functionality
- Personal profile page with activity stats
- Custom library for saved content
- Like and comment on content

### Content Types
- **Islamic Broadcasts**: Daily talks, sermons, and educational programs
- **Quran Recitations**: Complete Quran chapters with various reciters
- **Arabic Content**: Poetry, language lessons, and cultural content

### Design
- Clean, modern interface with green and white color scheme
- Dark mode support with persistent theme preference
- Smooth animations and transitions
- Professional card-based layout
- Responsive grid system

## Project Structure

```
Flask_Project/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/            # HTML templates
│   ├── base.html         # Base template with navbar and footer
│   ├── index.html        # Homepage
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   ├── search.html       # Search and browse page
│   ├── library.html      # User's saved content
│   ├── content_detail.html  # Content detail with comments
│   └── profile.html      # User profile page
├── static/               # Static files (CSS, JS, images)
└── instance/            # Instance folder (database)
```

## Database Schema

- **User**: User accounts with authentication
- **Content**: Audio content (broadcasts, Quran, Arabic content)
- **Like**: User likes on content
- **Comment**: User comments on content
- **LibraryItem**: User's saved content

## Future Enhancements

- Real audio player integration
- Advanced recommendation algorithm
- Social features (follow users, share content)
- Admin panel for content management
- Email verification
- Password reset functionality
- Content upload functionality
- Playlist creation
- Advanced search filters

## License

This project is for educational purposes.

## Author

Built with dedication for the Muslim community.
