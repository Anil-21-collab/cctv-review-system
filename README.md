# 📹 Video Motion Review System

A **Streamlit-based intelligent video review application** designed to help users efficiently analyze CCTV footage by automatically detecting motion events and enabling timestamp-based navigation, search, and bookmarking.

This system significantly reduces manual effort by allowing users to focus only on important moments instead of watching entire surveillance videos.

---

## 🚀 Features

- Upload CCTV videos (`DAV`, `MP4`, `AVI`, `MKV`)
- Converts CCTV formats (DAV) into MP4 using FFmpeg
- Automatic motion detection using OpenCV
- Frame-based motion analysis with configurable thresholds
- Clickable motion timestamps for instant video navigation
- Search timestamps using `mm:ss` format
- Bookmark important motion events ⭐
- Active timestamp highlighting
- Video history panel for previously processed videos
- Pause / Resume / Terminate processing controls
- Single-page Streamlit UI
- Scrollable panels for video history and motion events

---

## 🧠 System Workflow

1. User uploads a CCTV video file  
2. Video frames are processed at fixed intervals  
3. Motion is detected using frame differencing  
4. Motion timestamps are generated and stored  
5. User reviews the video using clickable timestamps  
6. Important events can be bookmarked and searched  

---

## 🛠️ Technology Stack

- **Programming Language**: Python  
- **Frontend / UI**: Streamlit  
- **Video Processing**: OpenCV  
- **Numerical Computing**: NumPy  
- **Version Control**: Git & GitHub  
- **Video Conversion**: FFmpeg (for `.dav` files)

---

## 📂 Project Structure

```
cctv-review-system/
│
├── app.py              # Main Streamlit application
├── requirements.txt    # Project dependencies
├── README.md           # Project documentation
├── .gitignore          # Ignored files and folders
└── screenshots/        # Application screenshots
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/Anil-21-collab/cctv-review-system.git
cd cctv-review-system
```

### 2️⃣ Create Virtual Environment (Recommended)
```bash
python -m venv venv
venv\Scripts\activate
```

### 3️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Run the Application
```bash
streamlit run app.py
```

The application will open in your browser at:
```
http://localhost:8501
```

To stop the application, press **Ctrl + C** in the terminal.

## 📦 Dependencies

All required Python libraries are listed in `requirements.txt`.

Note:
- FFmpeg must be installed separately for `.dav` video support.


---

## 📸 Application Screenshots

### 🔹 Upload & Process Video
![Upload Screen](screenshots/upload.png)

### 🔹 Video Processing
![Processing Screen](screenshots/processing.png)

### 🔹 Video Review Dashboard
![Review Screen](screenshots/review.png)

### 🔹 Motion Events & Timestamp Search
![Timestamps Screen](screenshots/timestamps.png)

### 🔹 Video History Panel
![History Screen](screenshots/history.png)

---

## 🔍 Motion Detection Logic

- Frames are sampled at fixed intervals
- Frames are converted to grayscale and blurred
- Absolute frame difference is calculated
- Motion threshold determines significant changes
- Corresponding timestamps are recorded

This approach provides a balance between **performance and accuracy** for surveillance footage analysis.

---

## 🎯 Use Cases

- CCTV surveillance review  
- Security monitoring and analysis  
- Event-based video inspection  
- Computer vision learning project  

---

## 🚀 Future Enhancements

- AI-based object detection (person / vehicle detection)
- Export bookmarked events to CSV or PDF
- Multi-camera video support
- User authentication and role management
- Cloud deployment (Streamlit Cloud / AWS)

---

## 👨‍💻 Author

**Anil Lakka**  
Python | Data Science | Computer Vision Enthusiast  

GitHub: https://github.com/Anil-21-collab

---

## 📜 License

This project is developed for **educational and learning purposes**.  
You are free to use and modify it for academic or personal projects.
