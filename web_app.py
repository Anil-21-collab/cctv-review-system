import streamlit as st
import tempfile, os, subprocess, cv2, numpy as np, time

# ==================================================
# CONFIGURATION
# ==================================================
# Process only every Nth frame to improve performance
PROCESS_EVERY_N_FRAMES = 5

# Threshold value to decide whether motion is significant
MOTION_THRESHOLD = 5000

# Streamlit page configuration
st.set_page_config(
    page_title="CCTV Intelligent Review System",
    layout="wide"
)

# ==================================================
# GLOBAL CSS (single-page layout)
# ==================================================
# This CSS prevents full-page scrolling and keeps the UI clean
st.markdown("""
<style>
html, body, [data-testid="stApp"] {
    height:100vh;
    overflow:hidden;
}
[data-testid="stMain"] {
    overflow:hidden;
}
.card {
    background:white;
    border:1px solid #ddd;
    border-radius:8px;
    padding:14px;
    margin-bottom:14px;
}
.timestamp-box { height:360px; overflow-y:auto; }
.history-box { height:600px; overflow-y:auto; }
button { font-size:0.8rem !important; }
</style>
""", unsafe_allow_html=True)

# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================
# These variables persist across Streamlit reruns
st.session_state.setdefault("video_history", {})     # Stores all processed videos
st.session_state.setdefault("current_video", None)  # Currently selected video
st.session_state.setdefault("phase", "upload")      # upload | processing | review
st.session_state.setdefault("video_path", None)     # Path of active video
st.session_state.setdefault("timestamps", [])       # Motion timestamps
st.session_state.setdefault("bookmarks", set())     # Bookmarked timestamps
st.session_state.setdefault("active_ts", None)      # Currently selected timestamp
st.session_state.setdefault("seek", 0)              # Video seek time
st.session_state.setdefault("paused", False)        # Pause processing flag
st.session_state.setdefault("terminate", False)     # Terminate processing flag
st.session_state.setdefault("temp_file", None)      # Temporary uploaded file
st.session_state.setdefault("meta", {})              # Video metadata

# ==================================================
# HELPER FUNCTIONS
# ==================================================
def sec_to_mmss(sec):
    """Convert seconds to mm:ss format"""
    return f"{sec//60:02}:{sec%60:02}"

def detect_motion(video_path, progress):
    """
    Reads video frame-by-frame and detects motion using frame differencing.
    Updates progress bar during processing.
    """
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    prev_frame = None
    timestamps = set()
    frame_id = 0

    while cap.isOpened():
        # Stop processing if terminate button is clicked
        if st.session_state.terminate:
            break

        ret, frame = cap.read()
        if not ret:
            break

        # Pause processing if pause button is active
        if st.session_state.paused:
            time.sleep(0.1)
            continue

        frame_id += 1

        # Skip frames for performance optimization
        if frame_id % PROCESS_EVERY_N_FRAMES:
            continue

        # Convert frame to grayscale and blur it
        gray = cv2.GaussianBlur(
            cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY),
            (21, 21),
            0
        )

        # Compare current frame with previous frame
        if prev_frame is not None:
            diff = cv2.absdiff(prev_frame, gray)
            if np.sum(diff) > MOTION_THRESHOLD:
                timestamps.add(int(frame_id / fps))

        prev_frame = gray

        # Update progress bar
        progress.progress(min(1.0, frame_id / total_frames))

    cap.release()
    return sorted(timestamps)

def load_video(name):
    """
    Loads a previously processed video from history
    and switches UI to review mode.
    """
    data = st.session_state.video_history[name]
    st.session_state.current_video = name
    st.session_state.video_path = data["path"]
    st.session_state.timestamps = data["timestamps"]
    st.session_state.bookmarks = data["bookmarks"]
    st.session_state.meta = data["meta"]
    st.session_state.seek = 0
    st.session_state.active_ts = None
    st.session_state.phase = "review"

# ==================================================
# SIDEBAR – VIDEO HISTORY
# ==================================================
with st.sidebar:
    st.subheader("📂 Video History")

    # Upload button is always visible
    if st.button("➕ Upload New File", use_container_width=True):
        st.session_state.phase = "upload"
        st.session_state.video_path = None
        st.session_state.timestamps = []
        st.session_state.bookmarks = set()
        st.session_state.seek = 0
        st.session_state.active_ts = None
        st.rerun()

    # Scrollable list of processed videos
    with st.container(height=420):
        for name in st.session_state.video_history:
            if st.button(name, key=f"hist_{name}"):
                load_video(name)
                st.rerun()

# ==================================================
# UPLOAD PHASE
# ==================================================
if st.session_state.phase == "upload":

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Upload CCTV Video")

    file = st.file_uploader(
        "DAV / MP4 / AVI / MKV",
        ["dav", "mp4", "avi", "mkv"]
    )

    if file:
        # Save uploaded file to a temporary location
        tmp = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(file.name)[1]
        )
        tmp.write(file.read())

        st.session_state.temp_file = tmp.name
        st.session_state.filename = file.name

        st.success("File uploaded successfully")

        c1, c2 = st.columns(2)

        # Start processing
        with c1:
            if st.button("▶ Start Processing"):
                st.session_state.phase = "processing"
                st.session_state.paused = False
                st.session_state.terminate = False
                st.rerun()

        # Cancel upload and reset state
        with c2:
            if st.button("❌ Cancel Upload"):
                os.unlink(st.session_state.temp_file)
                st.session_state.temp_file = None
                st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# ==================================================
# PROCESSING PHASE
# ==================================================
elif st.session_state.phase == "processing":

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Processing Video")

    progress = st.progress(0)

    c1, c2 = st.columns(2)

    # Pause / Resume toggle
    with c1:
        label = "▶ Resume" if st.session_state.paused else "⏸ Stop"
        if st.button(label):
            st.session_state.paused = not st.session_state.paused

    # Terminate processing
    with c2:
        if st.button("Terminate"):
            st.session_state.terminate = True
            st.session_state.phase = "upload"
            st.rerun()

    path = st.session_state.temp_file

    # Convert DAV files to MP4 using ffmpeg
    if path.endswith(".dav"):
        out = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4").name
        subprocess.run(
            ["ffmpeg", "-y", "-i", path, out],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        path = out

    # Detect motion events
    timestamps = detect_motion(path, progress)

    # Extract video metadata
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()

    meta = {
        "filename": st.session_state.filename,
        "duration": sec_to_mmss(int(frames / fps)),
        "fps": round(fps, 2)
    }

    # Save processed video to history
    st.session_state.video_history[st.session_state.filename] = {
        "path": path,
        "timestamps": timestamps,
        "bookmarks": set(),
        "meta": meta
    }

    load_video(st.session_state.filename)
    st.rerun()

# ==================================================
# REVIEW PHASE
# ==================================================
elif st.session_state.phase == "review":

    st.success("Process completed successfully")

    center, right = st.columns([3.5, 1.5])

    # Video player section
    with center:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Video Review")
        st.video(
            st.session_state.video_path,
            start_time=st.session_state.seek
        )
        m = st.session_state.meta
        st.caption(
            f"{m['filename']} | {m['duration']} | {m['fps']} FPS"
        )
        st.markdown("</div>", unsafe_allow_html=True)

    # Motion events and bookmarks
    with right:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Motion Events")

        search = st.text_input("Search mm:ss", "")

        with st.container(height=360):
            for sec in st.session_state.timestamps:
                label = sec_to_mmss(sec)

                # Filter by search
                if search and not label.startswith(search):
                    continue

                is_active = sec == st.session_state.active_ts
                is_bookmark = sec in st.session_state.bookmarks

                btn_label = f"⭐ {label}" if is_bookmark else label

                # Jump video to selected timestamp
                if st.button(
                    btn_label,
                    key=f"ts_{sec}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True
                ):
                    st.session_state.active_ts = sec
                    st.session_state.seek = sec
                    st.rerun()

                # Bookmark toggle
                if st.session_state.active_ts == sec:
                    if st.button("Bookmark", key=f"bm_{sec}"):
                        if sec in st.session_state.bookmarks:
                            st.session_state.bookmarks.remove(sec)
                        else:
                            st.session_state.bookmarks.add(sec)

                        st.session_state.video_history[
                            st.session_state.current_video
                        ]["bookmarks"] = st.session_state.bookmarks
                        st.rerun()
